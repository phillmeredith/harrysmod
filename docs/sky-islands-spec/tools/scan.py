# Scan the whole world db: per 2x2 column sample -> top block, height, water, floating-mass layers.
import sys, struct, glob, time, numpy as np, os
sys.path.insert(0, '/tmp/wb/tools'); import ldb
from multiprocessing import Pool
DB = '/tmp/sky/world_new/db'
GX0, GZ0, GX1, GZ1 = -4608, -5632, 8192, 5120   # grid bounds (blocks); step 2
ST = 2
NX, NZ = (GX1 - GX0) // ST, (GZ1 - GZ0) // ST
AIR = {'air', 'cave_air', 'structure_void', 'barrier', 'light_block'}
WAT = {'water', 'flowing_water', 'kelp', 'seagrass', 'bubble_column', 'tall_seagrass'}

def _skip_payload(v, i, t):
    if t == 1: return i + 1
    if t == 2: return i + 2
    if t in (3, 5): return i + 4
    if t in (4, 6): return i + 8
    if t == 7: n = struct.unpack_from('<i', v, i)[0]; return i + 4 + n
    if t == 8: n = struct.unpack_from('<H', v, i)[0]; return i + 2 + n
    if t == 9:
        et = v[i]; n = struct.unpack_from('<i', v, i + 1)[0]; i += 5
        for _ in range(n): i = _skip_payload(v, i, et)
        return i
    if t == 10:
        while True:
            tt = v[i]; i += 1
            if tt == 0: return i
            n = struct.unpack_from('<H', v, i)[0]; i += 2 + n
            i = _skip_payload(v, i, tt)
    if t == 11: n = struct.unpack_from('<i', v, i)[0]; return i + 4 + 4 * n
    if t == 12: n = struct.unpack_from('<i', v, i)[0]; return i + 4 + 8 * n
    raise ValueError(t)

class Dec:
    def __init__(s): s.names = []; s.nid = {}; s.cache = {}
    def name_id(s, raw):
        j = raw.find(b'\x08\x04\x00name')
        L = struct.unpack_from('<H', raw, j + 7)[0]
        nm = raw[j + 9:j + 9 + L].decode().replace('minecraft:', '')
        if nm.startswith('light_block'): nm = 'light_block'
        if nm not in s.nid: s.nid[nm] = len(s.names); s.names.append(nm)
        return s.nid[nm]
    def storage(s, v, i):
        h = v[i]; i += 1; bits = h >> 1
        if bits == 0: idx = None
        else:
            per = 32 // bits; nw = -(-4096 // per)
            w = np.frombuffer(v, '<u4', nw, i).astype(np.uint32); i += 4 * nw
            idx = ((w[:, None] >> (np.arange(per, dtype=np.uint32) * bits)) & ((1 << bits) - 1)).reshape(-1)[:4096]
        if bits == 0 and v[i] == 0x0a: n = 1
        else: n = struct.unpack_from('<i', v, i)[0]; i += 4
        ids = []
        for _ in range(n):
            j = _skip_payload(v, i + 3 + struct.unpack_from('<H', v, i + 1)[0], 10)
            raw = bytes(v[i:j]); g = s.cache.get(raw)
            if g is None: g = s.cache[raw] = s.name_id(raw)
            ids.append(g); i = j
        ids = np.array(ids, np.int32)
        return (np.full(4096, ids[0], np.int32) if idx is None else ids[idx]), i

def proc_chunk(dec, cx, cz, subs, catof):
    # subs: {yi: value}; build columns (only even x,z) 8x8 columns x 384 y
    ids = np.full((8, 8, 384), -1, np.int32); wl = np.zeros((8, 8, 384), bool)
    for yi, v in subs.items():
        if v[0] not in (8, 9): continue
        nl = v[1]; i = 3 if v[0] == 9 else 2
        a, i = dec.storage(v, i)
        a = a.reshape(16, 16, 16)[::2, ::2]
        y0 = (yi + 4) * 16
        ids[:, :, y0:y0 + 16] = a
        if nl > 1:
            b, i = dec.storage(v, i)
            b = b.reshape(16, 16, 16)[::2, ::2]
            wl[:, :, y0:y0 + 16] = np.isin(b, [dec.nid.get('water', -9), dec.nid.get('flowing_water', -9)])
    # categories
    while len(catof) < len(dec.names):
        n = dec.names[len(catof)]; catof.append(0 if n in AIR else 1 if n in WAT else 2)
    co = np.array(catof + [0], np.int8)
    cat = co[ids]   # -1 -> last -> 0
    cat = np.where((cat == 0) & wl, 1, cat)
    yy = np.arange(384)
    def last(mask):
        any_ = mask.any(2); r = 383 - np.argmax(mask[:, :, ::-1], 2); return np.where(any_, r, -1)
    H = last(cat > 0)
    S = last(cat == 2)
    air = cat == 0
    lastz = np.maximum.accumulate(np.where(air, -1, yy[None, None, :]), axis=2)
    run = np.where(air & (yy < S[:, :, None]), yy - lastz, 0)
    B = np.where(run.max(2) >= 10, np.argmax(run, 2), -1)          # top of the tallest air gap below the top solid
    U = last((cat > 0) & (yy < B[:, :, None]))           # top non-air below that air
    US = last((cat == 2) & (yy < B[:, :, None]))         # top solid below that air
    def at(Y):
        return np.where(Y >= 0, np.take_along_axis(ids, np.clip(Y, 0, 383)[:, :, None], 2)[:, :, 0], -1)
    return H, at(H), S, at(S), B, U, at(U), US, at(US)

def work(fn):
    dec = Dec(); catof = []
    out = {}
    cur = None; subs = {}; border = []
    first_key = None
    def flush():
        if cur is None: return
        cx, cz = struct.unpack('<ii', cur)
        out[(cx, cz)] = proc_chunk(dec, cx, cz, subs, catof)
    keys = []
    for k, seq, t, v in ldb.read_table(fn):
        if len(k) != 10 or k[8] != 0x2f or t != 1: continue
        p = k[:8]
        if p != cur:
            if cur is not None: keys.append((cur, subs))
            cur = p; subs = {}
        subs[struct.unpack('<b', k[9:10])[0]] = v
    if cur is not None: keys.append((cur, subs))
    # first and last chunks may continue in another table: hand raw values back
    edge = {}
    for n, (p, sb) in enumerate(keys):
        if n == 0 or n == len(keys) - 1: edge[p] = sb; continue
        cx, cz = struct.unpack('<ii', p)
        out[(cx, cz)] = proc_chunk(dec, cx, cz, sb, catof)
    return out, dec.names, edge

if __name__ == '__main__':
    os.nice(10)
    files = sorted(glob.glob(DB + '/*.ldb'))
    t0 = time.time()
    names = []; nid = {}
    L = {k: np.full((NZ, NX), -1, np.int16) for k in ('H', 'S', 'B', 'U', 'US')}
    I = {k: np.full((NZ, NX), -1, np.int16) for k in ('T', 'F', 'UI', 'USI')}
    edges = {}
    def put(cx, cz, r, lnames):
        remap = np.array([nid.setdefault(n, len(nid)) for n in lnames] + [-1], np.int32)
        H, T, S, F, B, U, UI, US, USI = r
        gx = (cx * 16 - GX0) // ST; gz = (cz * 16 - GZ0) // ST
        if gx < 0 or gz < 0 or gx + 8 > NX or gz + 8 > NZ: return
        sl = (slice(gz, gz + 8), slice(gx, gx + 8))
        def yv(a): return np.where(a >= 0, a - 64, -999).T
        L['H'][sl] = yv(H); L['S'][sl] = yv(S); L['B'][sl] = yv(B); L['U'][sl] = yv(U); L['US'][sl] = yv(US)
        I['T'][sl] = remap[T].T; I['F'][sl] = remap[F].T; I['UI'][sl] = remap[UI].T; I['USI'][sl] = remap[USI].T
    with Pool(3) as pool:
        for n, (out, lnames, edge) in enumerate(pool.imap_unordered(work, files)):
            for (cx, cz), r in out.items(): put(cx, cz, r, lnames)
            for p, sb in edge.items(): edges.setdefault(p, {}).update(sb)
            if n % 20 == 0: print(n, len(files), time.time() - t0, flush=True)
    dec = Dec(); catof = []
    for p, sb in edges.items():
        cx, cz = struct.unpack('<ii', p); put(cx, cz, proc_chunk(dec, cx, cz, sb, catof), dec.names)
    for k, a in {**L, **I}.items(): np.save(f'/tmp/spec/scan/{k}.npy', a)
    import json; json.dump({'names': sorted(nid, key=nid.get), 'grid': [GX0, GZ0, GX1, GZ1, ST]}, open('/tmp/spec/scan/meta.json', 'w'))
    print('done', time.time() - t0)
