# Extract dense voxel boxes (with block states) from the v4 world db.
import sys, struct, glob, json, gzip, time, numpy as np
sys.path.insert(0, '/tmp/wb/tools'); import ldb
sys.path.insert(0, '/tmp/spec'); from scan import _skip_payload
from multiprocessing import Pool
DB = '/tmp/sky/world_new/db'
import os; REG = json.load(open(os.environ.get('REGF', '/tmp/spec/regions.json')))   # name -> [x0,y0,z0,x1,y1,z1] inclusive

def nbt_val(v, i, t):
    if t == 1: return v[i], i + 1
    if t == 2: return struct.unpack_from('<h', v, i)[0], i + 2
    if t == 3: return struct.unpack_from('<i', v, i)[0], i + 4
    if t == 4: return struct.unpack_from('<q', v, i)[0], i + 8
    if t == 5: return struct.unpack_from('<f', v, i)[0], i + 4
    if t == 8:
        n = struct.unpack_from('<H', v, i)[0]; return v[i + 2:i + 2 + n].decode(), i + 2 + n
    if t == 10:
        d = {}
        while True:
            tt = v[i]; i += 1
            if tt == 0: return d, i
            n = struct.unpack_from('<H', v, i)[0]; k = v[i + 2:i + 2 + n].decode(); i += 2 + n
            d[k], i = nbt_val(v, i, tt)
    return None, _skip_payload(v, i, t)

def key_of(raw):
    d, _ = nbt_val(raw, 3 + struct.unpack_from('<H', raw, 1)[0], 10)
    nm = d.get('name', '?').replace('minecraft:', '')
    st = d.get('states') or {}
    if not st: return nm
    return nm + '[' + ','.join(f'{k}={st[k]}' for k in sorted(st)) + ']'

class Dec:
    def __init__(s): s.names = []; s.nid = {}; s.cache = {}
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
            if g is None:
                k = key_of(raw)
                if k not in s.nid: s.nid[k] = len(s.names); s.names.append(k)
                g = s.cache[raw] = s.nid[k]
            ids.append(g); i = j
        ids = np.array(ids, np.int32)
        return (np.full(4096, ids[0], np.int32) if idx is None else ids[idx]), i

NEED = set()
for n, (x0, y0, z0, x1, y1, z1) in REG.items():
    for cx in range(x0 >> 4, (x1 >> 4) + 1):
        for cz in range(z0 >> 4, (z1 >> 4) + 1): NEED.add(struct.pack('<ii', cx, cz))

def grab(fn):
    out = {}
    src = ldb.read_log(fn) if fn.endswith('.log') else ldb.read_table(fn)
    for k, seq, t, v in src:
        if len(k) != 10 or k[8] != 0x2f or k[:8] not in NEED: continue
        if k not in out or out[k][0] < seq: out[k] = (seq, t, bytes(v))
    return out

if __name__ == '__main__':
    t0 = time.time()
    files = sorted(glob.glob(DB + '/*.ldb')) + glob.glob(DB + '/*.log')
    best = {}
    with Pool(4) as p:
        for o in p.imap_unordered(grab, files):
            for k, r in o.items():
                if k not in best or best[k][0] < r[0]: best[k] = r
    print('grabbed', len(best), time.time() - t0, flush=True)
    for name, (x0, y0, z0, x1, y1, z1) in REG.items():
        dec = Dec(); dec.nid['air'] = 0; dec.names.append('air')
        nx, ny, nz = x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1
        A = np.zeros((ny, nz, nx), np.uint16)
        for cx in range(x0 >> 4, (x1 >> 4) + 1):
            for cz in range(z0 >> 4, (z1 >> 4) + 1):
                p = struct.pack('<ii', cx, cz)
                for yi in range((y0 + 64) // 16 - 4, (y1 + 64) // 16 - 4 + 1):
                    r = best.get(p + b'\x2f' + struct.pack('<b', yi))
                    if r is None or r[1] != 1: continue
                    v = r[2]
                    if v[0] not in (8, 9): continue
                    i = 3 if v[0] == 9 else 2
                    a, i = dec.storage(v, i)
                    a = a.reshape(16, 16, 16)   # [x][z][y]
                    bx, bz, by = cx * 16, cz * 16, yi * 16
                    xs = slice(max(x0, bx) - bx, min(x1, bx + 15) - bx + 1)
                    zs = slice(max(z0, bz) - bz, min(z1, bz + 15) - bz + 1)
                    ys = slice(max(y0, by) - by, min(y1, by + 15) - by + 1)
                    sub = a[xs, zs, ys].transpose(2, 1, 0)   # -> y,z,x
                    A[max(y0, by) - y0:min(y1, by + 15) - y0 + 1,
                      max(z0, bz) - z0:min(z1, bz + 15) - z0 + 1,
                      max(x0, bx) - x0:min(x1, bx + 15) - x0 + 1] = sub
        cnt = np.bincount(A.ravel(), minlength=len(dec.names))
        with gzip.open(f'/tmp/spec/vox/{name}.u16.gz', 'wb', 6) as f: f.write(A.tobytes())
        json.dump({'name': name, 'origin': [x0, y0, z0], 'size': [nx, ny, nz],
                   'layout': 'uint16 little-endian, index = ((y*size_z)+z)*size_x + x, gzip',
                   'palette': dec.names, 'counts': cnt.tolist()},
                  open(f'/tmp/spec/vox/{name}.json', 'w'))
        print(name, A.shape, len(dec.names), time.time() - t0, flush=True)
