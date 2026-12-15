import sys, json, gzip, numpy as np
sys.path.insert(0, '/tmp/sky/src'); import atlas
from PIL import Image
_cc = {}
def cols(names):
    base = [n.split('[')[0].replace('phill:', '') for n in names]
    todo = [b for b in set(base) if b not in _cc]
    if todo:
        tex, mode, emit, tint, avg, extra = atlas.build([(n, {}) for n in todo])
        for i, n in enumerate(todo):
            t = tex[i, 0]; a = t[:, :, 3:4]
            _cc[n] = (t[:, :, :3] * a).sum((0, 1)) / max(a.sum(), 1) * tint[i, 0]
    return np.array([_cc[b] for b in base], np.float32)
def load(name):
    m = json.load(open(f'/tmp/spec/vox/{name}.json'))
    nx, ny, nz = m['size']
    A = np.frombuffer(gzip.open(f'/tmp/spec/vox/{name}.u16.gz').read(), np.uint16).reshape(ny, nz, nx)
    return m, A
def top(name, scale=2, ymax=None):
    m, A = load(name)
    if ymax is not None: A = A[:ymax - m['origin'][1]]
    names = m['palette']; c = cols(names)
    air = np.array([n.startswith(('air', 'light_block', 'structure_void', 'barrier')) for n in names])
    solid = ~air[A]
    ny = A.shape[0]
    any_ = solid.any(0); yi = ny - 1 - np.argmax(solid[::-1], 0)
    ids = np.take_along_axis(A, yi[None], 0)[0]
    img = c[ids]
    h = yi.astype(np.float32); sh = np.clip(1 + (h - np.roll(h, 1, 1)) * 0.06 + (h - np.roll(h, 1, 0)) * 0.06, 0.6, 1.4)
    img = np.clip(img * sh[:, :, None], 0, 1); img[~any_] = (0.1, 0.2, 0.4)
    im = Image.fromarray((img * 255).astype(np.uint8)).resize((A.shape[2] * scale, A.shape[1] * scale), Image.NEAREST)
    return m, im
if __name__ == '__main__':
    from PIL import ImageDraw
    for name, sc in [('hv_riding_centre', 3), ('hv_horseshoe_creek', 2), ('ok_palace_and_harrys_market', 1), ('tidecrown_palace', 2), ('sf_crown', 2), ('tree', 3)]:
        m, im = top(name, sc)
        d = ImageDraw.Draw(im); x0, y0, z0 = m['origin']
        step = 50 if sc >= 2 else 100
        for gx in range((x0 // step + 1) * step, x0 + m['size'][0], step):
            X = (gx - x0) * sc; d.line([(X, 0), (X, 8)], fill='white'); d.text((X + 2, 0), str(gx), fill='white')
        for gz in range((z0 // step + 1) * step, z0 + m['size'][2], step):
            Z = (gz - z0) * sc; d.line([(0, Z), (8, Z)], fill='white'); d.text((10, Z - 5), str(gz), fill='white')
        im.save(f'/tmp/spec/out/plans/{name}_top.png'); print(name, im.size)
