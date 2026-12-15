import json, numpy as np, sys
sys.path.insert(0, '/tmp/spec'); from plan import cols
from PIL import Image, ImageDraw, ImageFont
m = json.load(open('/tmp/spec/scan/meta.json')); names = m['names']
GX0, GZ0 = -4608, -5632; X0, Z0, X1, Z1 = -4000, -5000, 7800, 4600
sl = (slice((Z0 - GZ0) // 2, (Z1 - GZ0) // 2, 2), slice((X0 - GX0) // 2, (X1 - GX0) // 2, 2))   # 4 blocks / px
T = np.load('/tmp/spec/scan/T.npy')[sl]; H = np.load('/tmp/spec/scan/H.npy')[sl].astype(np.float32)
c = np.vstack([cols(names), [[0.13, 0.33, 0.52]]])
img = c[np.where(T >= 0, T, len(names))]
sea = T == -1; H[sea] = -56
wid = [i for i, n in enumerate(names) if n in ('water', 'flowing_water', 'kelp', 'seagrass')]
img[np.isin(T, wid)] = (0.13, 0.36, 0.55)
sh = np.clip(1 + (H - np.roll(H, 1, 1)) * 0.04 + (H - np.roll(H, 1, 0)) * 0.04, 0.55, 1.45)
img = np.clip(img * sh[:, :, None], 0, 1)
im = Image.fromarray((img * 255).astype(np.uint8))
d = ImageDraw.Draw(im)
try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22); fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
except Exception: f = fs = ImageFont.load_default()
P = lambda x, z: ((x - X0) / 4, (z - Z0) / 4)
for gx in range(-4000, 7801, 500):
    d.line([P(gx, Z0), P(gx, Z1)], fill=(255, 255, 255, 60), width=1); d.text((P(gx, Z0)[0] + 2, 2), str(gx), fill='white', font=fs)
for gz in range(-5000, 4601, 500):
    d.line([P(X0, gz), P(X1, gz)], fill=(255, 255, 255, 60), width=1); d.text((2, P(X0, gz)[1] + 2), str(gz), fill='white', font=fs)
LB = [('HOME VALE', 3260, -2630), ('OLD KINGDOM', 1300, -3300), ('STORMFALL', 5200, 900), ('CENTRAL PANDORA', 1100, -300), ('WEST PANDORA', -1600, -900),
      ('SOUTH PANDORA', -600, 2000), ('THOUSANDFALL', 0, 4100), ('SKULL COVE', -3330, -1850), ('Stormcrown', 5205, 3745), ('Frostpeak', 5911, -464),
      ('Webwood', 4886, -718), ('Bonelands', 4214, 1600), ('Drowned Harbour', 6474, 2124), ('Wild Plain', 5000, 900), ('Castaway Camp', 3966, -161),
      ('Moor', 5150, 2750), ('Ridge', 6500, 900), ('World tree', 491, -463), ('Tidecrown Palace', 440, -63), ('Horseshoe Creek', 3758, -2524),
      ('Hearthlight', 3058, -3066), ('Glasswater Atoll', 700, 1810), ('Lanternwick', -2820, -2150), ('Sunsand', -547, 1338), ('Heartwood', 1000, -700),
      ('Canopy Village', -1806, 220), ('Lagoon middle islets', -350, 700)]
for t, x, z in LB:
    p = P(x, z); big = t.isupper()
    d.text((p[0] + 1, p[1] + 1), t, fill='black', font=f if big else fs, anchor='mm'); d.text(p, t, fill='white' if big else (255, 235, 150), font=f if big else fs, anchor='mm')
im.save('/tmp/spec/out/overview_map.png', optimize=True); print(im.size)
