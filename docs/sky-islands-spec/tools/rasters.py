import json, numpy as np
from PIL import Image
m = json.load(open('scan/meta.json')); names = m['names']
GX0, GZ0 = -4608, -5632
X0, Z0, X1, Z1 = -4000, -5000, 7800, 4600     # crop = planet canvas
sl = (slice((Z0-GZ0)//2, (Z1-GZ0)//2), slice((X0-GX0)//2, (X1-GX0)//2))
L = {k: np.load(f'scan/{k}.npy')[sl] for k in ('H', 'S', 'B', 'US', 'T', 'F', 'USI')}
nochunk = L['T'] == -1
def enc(a, fill_sea=True):
    o = np.where(a > -900, a + 64, 0).astype(np.uint16)
    if fill_sea: o[nochunk] = -56 + 64   # unstored chunks = generated flat ocean, water surface -56
    return o
flo = L['B'] > -900
G = np.where(flo, L['US'], L['S'])
G = np.where(nochunk, -61, G)   # flat generator: sand top at y -61 (bedrock -64, sand -63..-61, water -60..-56)
out = {
 'height_top_any.png': enc(L['H']),          # highest non-air block incl. water, leaves, plants, floating islands
 'height_top_solid.png': enc(L['S']),        # highest solid (not water/air) block
 'height_ground.png': enc(G, False),         # ground under any floating island = the terrain surface
 'float_bottom.png': np.where(flo, L['B'] + 64, 0).astype(np.uint16),   # underside of floating mass (0 = none)
}
for k, a in out.items(): Image.fromarray(a).save('out/maps/' + k, optimize=True)
# material maps: index into palette (uint16), 0xffff = none
pal = names
def mat(a): return np.where(a >= 0, a.astype(np.int32), 65535).astype(np.uint16)
T = L['T'].copy(); T[nochunk] = names.index('water')
Image.fromarray(mat(T)).save('out/maps/material_top_any.png', optimize=True)
Image.fromarray(mat(L['F'])).save('out/maps/material_top_solid.png', optimize=True)
wid = [i for i, n in enumerate(names) if n in ('water', 'flowing_water', 'kelp', 'seagrass', 'bubble_column')]
W = np.isin(T, wid) | nochunk
Image.fromarray((W * 255).astype(np.uint8)).save('out/maps/water_mask.png', optimize=True)
json.dump({'crop_blocks': [X0, Z0, X1, Z1], 'pixel_size_blocks': 2, 'pixel_00_is': [X0, Z0],
  'x_axis': 'image column -> +x (east)', 'z_axis': 'image row -> +z (south)',
  'height_encoding': 'uint16 = y + 64 (so 0..383); 0 = none. One block = 1 m.',
  'sampling': 'each pixel is the block at (x0+2*col, z0+2*row), the even corner of a 2x2 cell, not an average',
  'unstored_chunks': 'about a third of the canvas was never written; the flat generator makes it ocean: bedrock y-64, sand y-63..-61, water up to y-56',
  'palette': pal}, open('out/maps/maps.json', 'w'))
print('ok', {k: a.shape for k, a in out.items()})
