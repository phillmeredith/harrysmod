import sys, glob, json, struct, collections
sys.path.insert(0, '/tmp/wb/tools'); import ldb
sys.path.insert(0, '/tmp/spec'); from vox import nbt_val
from multiprocessing import Pool
DB = '/tmp/sky/world_new/db'
def nbt_list(v, i):
    et = v[i]; n = struct.unpack_from('<i', v, i + 1)[0]; i += 5; out = []
    for _ in range(n):
        x, i = val(v, i, et); out.append(x)
    return out, i
def val(v, i, t):
    if t == 9: return nbt_list(v, i)
    if t == 10:
        d = {}
        while True:
            tt = v[i]; i += 1
            if tt == 0: return d, i
            n = struct.unpack_from('<H', v, i)[0]; k = v[i + 2:i + 2 + n].decode('utf8', 'replace'); i += 2 + n
            d[k], i = val(v, i, tt)
    if t == 7: n = struct.unpack_from('<i', v, i)[0]; return None, i + 4 + n
    if t == 11: n = struct.unpack_from('<i', v, i)[0]; return None, i + 4 + 4 * n
    if t == 12: n = struct.unpack_from('<i', v, i)[0]; return None, i + 4 + 8 * n
    return nbt_val(v, i, t)
def grab(fn):
    out = {}
    src = ldb.read_log(fn) if fn.endswith('.log') else ldb.read_table(fn)
    for k, seq, t, v in src:
        if not k.startswith(b'actorprefix'): continue
        if k not in out or out[k][0] < seq: out[k] = (seq, t, bytes(v))
    return out
if __name__ == '__main__':
    best = {}
    with Pool(4) as p:
        for o in p.imap_unordered(grab, sorted(glob.glob(DB + '/*.ldb')) + glob.glob(DB + '/*.log')):
            for k, r in o.items():
                if k not in best or best[k][0] < r[0]: best[k] = r
    A = []
    for k, (s, t, v) in best.items():
        if t != 1: continue
        try:
            d, _ = val(v, 3 + struct.unpack_from('<H', v, 1)[0], 10)
        except Exception as e: continue
        pos = d.get('Pos') or [0, 0, 0]
        A.append({'id': d.get('identifier', '?').replace('minecraft:', ''), 'pos': [round(x, 1) for x in pos], 'name': d.get('CustomName') or '',
                  'tags': d.get('Tags') or [], 'variant': d.get('Variant'), 'mark': d.get('MarkVariant')})
    json.dump(A, open('/tmp/spec/out/actors.json', 'w'))
    c = collections.Counter(a['id'] for a in A); print(len(A), c.most_common(40))
    for a in A:
        if a['name']: print(a['id'], a['name'], a['pos'])
