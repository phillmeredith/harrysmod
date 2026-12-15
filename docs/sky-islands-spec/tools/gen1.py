# Stage 1: collect every fact into /tmp/spec/out/facts.json (spec.json is built from it).
import json, pickle, collections, math, sys, numpy as np, re
sys.path.insert(0, '/tmp/spec')
P = '/tmp/sky/props/'
J = lambda f: json.load(open(f))
GX0, GZ0 = -4608, -5632
lab = np.load('/tmp/spec/out/landlab.npy')
S = np.load('/tmp/spec/scan/S.npy'); H = np.load('/tmp/spec/scan/H.npy'); B = np.load('/tmp/spec/scan/B.npy'); T = np.load('/tmp/spec/scan/T.npy')
names = J('/tmp/spec/scan/meta.json')['names']
def gi(x, z):
    i, k = int((z - GZ0) // 2), int((x - GX0) // 2)
    return (i, k) if 0 <= i < S.shape[0] and 0 <= k < S.shape[1] else None
def land_at(x, z):
    g = gi(x, z)
    if g is None: return None
    best = int(lab[g]) if lab.shape == S.shape else None
    if best and best > 0: return best
    # nearest labelled cell within 40 blocks
    i, k = g; w = lab[max(0, i - 20):i + 21, max(0, k - 20):k + 21]
    v = w[w > 0]
    return int(collections.Counter(v.tolist()).most_common(1)[0][0]) if v.size else None
F = {}
dp = J('/tmp/sky/props/out/dp.json')
F['places'] = json.loads(dp['places_json']) if isinstance(dp['places_json'], str) else dp['places_json']
for p in F['places']: p['land'] = land_at(p['at']['x'], p['at']['z'])
F['routes'] = json.loads(dp['routes_json']) if isinstance(dp['routes_json'], str) else dp['routes_json']
F['zips'] = json.loads(dp['zips_json']) if isinstance(dp['zips_json'], str) else dp['zips_json']
F['rescue_zones'] = json.loads(dp['rescue_zones_json']) if isinstance(dp['rescue_zones_json'], str) else dp['rescue_zones_json']
F['harrys_yard'] = json.loads(dp['harrys_yard']) if isinstance(dp['harrys_yard'], str) else dp['harrys_yard']
keys = collections.defaultdict(list)
for k, v in dp.items():
    m = re.match(r'([a-z_]+):(?:minecraft:)?overworld:(-?\d+),(-?\d+),(-?\d+)', k)
    if m: keys[m[1]].append([int(m[2]), int(m[3]), int(m[4])])
F['prop_points'] = keys
F['corner_posts'] = dp.get('phill:corner_posts')
F['arena_letters'] = {k: dp[k] for k in dp if k.startswith('arena_letters_saved')}
F['jumps_rebuilt'] = dp.get('jumps_rebuilt_3033')
F['feeder_registry'] = {k: dp[k] for k in dp if k.startswith('reg:')}
# signs, chests, sites
signs = []
for f, key in [('act_signs', 'signs'), ('pal_signs', 'signs'), ('rail_signs', 'signs')]:
    for s in J(P + f + '.json')[key]: s['src'] = f; signs.append(s)
for s in J(P + 'lead_signs.json'): s['src'] = 'lead_signs'; signs.append(s)
sf = J('/tmp/sky/stormfall/anchors.json')
for s in sf.get('signs', []): s['src'] = 'stormfall'; signs.append(s)
F['signs'] = signs
F['chests'] = J(P + 'act_chests.json')['chests']
sites = []
for f in ['act_sites', 'cove_sites', 'fall_sites', 'pal_sites', 'liv_sites']:
    for s in J(P + f + '.json')['sites']: s['src'] = f; sites.append(s)
F['sites'] = sites
F['act_places'] = J(P + 'act_places.json')['places']
F['anchors'] = J(P + 'act_anchors.json')
F['nl'] = J(P + 'lead_nl.json')
F['kk_falls'] = J(P + 'lead_kk_falls.json')
F['deep'] = J(P + 'liv_deep.json')
F['stormfall'] = sf
# rail
pl = pickle.load(open('/tmp/sky/rail/plan.pkl', 'rb'))
def cv(o):
    if isinstance(o, dict): return {str(k): cv(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [cv(v) for v in o]
    if isinstance(o, (np.integer,)): return int(o)
    if isinstance(o, (np.floating,)): return float(o)
    if isinstance(o, np.ndarray): return cv(o.tolist())
    return o
st = cv(pl['stations'])
lines = {}
for n, L in pl['lines'].items():
    tr = []
    for t in L['tracks']:
        c = cv(t.get('cells', []))
        tr.append({'cells': len(c), 'keys': [k for k in t.keys() if k != 'cells']})
    lines[n] = {'A': L['A'], 'B': L['B'], 'tracks': tr, 'center': cv(L.get('center'))[:0] if L.get('center') is not None else None}
F['rail_stations'] = st; F['rail_lines'] = lines
F['rail_routes'] = J(P + 'rail_routes.json')
# full rail polylines with y, for export
rl = {}
for n, L in pl['lines'].items():
    rl[n] = []
    for t in L['tracks']:
        d = {k: cv(v) for k, v in t.items()}
        rl[n].append(d)
json.dump(rl, open('/tmp/spec/out/rail_tracks.json', 'w'))
# islands
isl = np.load('/tmp/sky/islands.npy')
cols = ['cx', 'cz', 'R', 'ytop', 'C', 'D', 'p', 'kind', 'seed', 'hill', 'npk']
sys.path.insert(0, '/tmp/sky/src')
try:
    import deco
    def theme(seed):
        r = deco.rnd(int(seed), 77, 0, 520)
        return 'blossom' if r < 0.14 else 'bamboo' if r < 0.26 else 'glow' if r < 0.38 else 'jungle'
except Exception as e:
    print('deco import failed', e); theme = lambda s: None
IL = []
for r in isl:
    d = dict(zip(cols, [float(x) for x in r])); d['kind'] = int(d['kind']); d['seed'] = int(d['seed']); d['npk'] = int(d['npk'])
    g = gi(d['cx'], d['cz'])
    d['present'] = bool(g is not None and (B[g] > -900 or (H[g] > d['ytop'] - 25 and H[g] > -40)))
    d['theme'] = theme(d['seed'])
    IL.append(d)
F['islands_summary'] = {'total_rows': len(IL), 'present': sum(d['present'] for d in IL),
    'by_kind': collections.Counter(str(d['kind']) for d in IL), 'present_by_kind': collections.Counter(str(d['kind']) for d in IL if d['present']),
    'by_theme': collections.Counter(d['theme'] for d in IL if d['present'])}
json.dump({'columns': cols + ['present', 'theme'], 'islands': IL}, open('/tmp/spec/out/islands.json', 'w'))
s = np.load('/tmp/sky/strands.npy'); rg = np.load('/tmp/sky/rings.npy')
json.dump({'strands_columns': ['ax', 'ay', 'az', 'bx', 'by', 'bz', 'sag', 'type', 'seed'][:s.shape[1]], 'strands': np.round(s, 1).tolist(),
           'rings_shape': list(rg.shape), 'rings': np.round(rg, 1).tolist()}, open('/tmp/spec/out/strands_rings.json', 'w'))
F['strands'] = {'count': len(s), 'cols': s.shape[1], 'types': collections.Counter(s[:, 7].astype(int).tolist()) if s.shape[1] > 7 else None}
F['rings'] = {'count': len(rg), 'shape': list(rg.shape), 'sample': rg[:3].tolist()}
# actors
A = J('/tmp/spec/out/actors.json')
for a in A: a['land'] = land_at(a['pos'][0], a['pos'][2])
F['actor_counts'] = collections.Counter(a['id'] for a in A)
F['actor_by_land'] = {str(l): collections.Counter(a['id'] for a in A if a['land'] == l) for l in set(a['land'] for a in A)}
F['named_actors'] = [a for a in A if a['name']]
F['phill_horses'] = [a for a in A if a['id'] == 'phill:horse']
F['wild_horses'] = [a for a in A if a['id'] in ('horse', 'donkey', 'mule')]
F['npcs'] = [a for a in A if a['id'] in ('npc', 'villager_v2', 'wandering_trader')]
json.dump(A, open('/tmp/spec/out/actors_land.json', 'w'))
# global height stats
ok = S > -900
F['heights'] = {'top_any_max': int(H[H > -900].max()), 'top_solid_min': int(S[ok].min()), 'stored_fraction': float((T != -1).mean())}
F['top_blocks_world'] = [(names[i], int(c) * 4) for i, c in collections.Counter(T[T >= 0].ravel().tolist()).most_common(80)]
json.dump(F, open('/tmp/spec/out/facts.json', 'w'), default=lambda o: dict(o) if isinstance(o, collections.Counter) else str(o))
print('ok', F['islands_summary'], F['heights'], F['strands'], F['rings']['shape'])
print(len(F['places']), len(F['signs']), len(F['chests']), len(F['sites']))
