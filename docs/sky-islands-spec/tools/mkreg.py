import json, numpy as np
S = np.load('scan/S.npy'); H = np.load('scan/H.npy')
GX0, GZ0 = -4608, -5632
def yr(x0, z0, x1, z1, lo=None):
    s = S[(z0-GZ0)//2:(z1-GZ0)//2+1, (x0-GX0)//2:(x1-GX0)//2+1]
    h = H[(z0-GZ0)//2:(z1-GZ0)//2+1, (x0-GX0)//2:(x1-GX0)//2+1]
    s = s[s > -900]; h = h[h > -900]
    return int(max(-64, (lo if lo is not None else s.min() - 8))), int(min(319, h.max() + 2))
R = {}
def add(n, x0, z0, x1, z1, lo=None, pad=6):
    x0 -= pad; z0 -= pad; x1 += pad; z1 += pad
    y0, y1 = yr(x0, z0, x1, z1, lo); R[n] = [x0, y0, z0, x1, y1, z1]
KDX, KDZ = -2448, -1838
fp = json.load(open('/tmp/lift/spot_fp.json'))
for nm, v in fp.items():
    if nm == "Harry's Market": continue
    key = 'ok_' + nm.lower().replace("'", '').replace(' ', '_')
    if nm == 'Palace': key = 'ok_palace_and_harrys_market'
    add(key, v['x'][0]+KDX, v['z'][0]+KDZ, v['x'][1]+KDX, v['z'][1]+KDZ, lo=-20 if nm == 'Palace' else None)
add('hv_riding_centre', 3176, -2694, 3352, -2526, lo=52, pad=0)
add('hv_horseshoe_creek', 3572, -2710, 3944, -2338, lo=50, pad=0)
inv = {b['file']: b for b in json.load(open('out/builds_inv.json'))}
for f in ['tree', 'cove_skull', 'cove_lantern', 'cove_atoll', 'sf_crown', 'sf_camp', 'sf_causeway', 'sf_webwood', 'sf_drowned', 'sf_frost',
          'liv_great_temple', 'liv_small_temple', 'liv_heart', 'liv_outpost', 'liv_canopy', 'liv_deep', 'liv_horse', 'liv_karst', 'liv_mush',
          'liv_swamp', 'liv_tide', 'liv_willow', 'liv_grove', 'liv_skull', 'liv_city', 'reef', 'act_fair', 'act_horserace', 'act_coaster', 'act_splash', 'act_bounce', 'act_lake']:
    b = inv[f]; (x0, y0, z0), (x1, y1, z1) = b['min'], b['max']
    R[f] = [x0, y0, z0, x1, y1, z1]
for n in ['sf_bone', 'sf_moor', 'sf_plain', 'sf_ridge']:
    if n in inv: b = inv[n]; R[n] = b['min'][:1]+[b['min'][1]]+[b['min'][2]] + b['max']
R['tidecrown_palace'] = [260, -64, -245, 620, 156, 160]
R['lanternroot_hold'] = [-138, -60, 3960, 142, 142, 4256]
tot = 0
for n, r in R.items():
    v = (r[3]-r[0]+1)*(r[4]-r[1]+1)*(r[5]-r[2]+1); tot += v; print(n, r, v//10**6, 'M')
print('total M', tot//10**6)
json.dump(R, open('regions.json', 'w'), indent=0)
