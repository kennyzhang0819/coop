"""python3 tools/hud/repaint.py: the pixel icons nobody has painted yet, art/icons/ -> art/hud/icons/old_<name>.webp, redrawn with smooth edges and
a little paint, so that none of them shows its squares. Each goes as soon as tools/hud/icons.py has a picture of that name."""
import glob
import os
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(__file__))
from paint import save, noise
import icons

ROOT = os.path.join(os.path.dirname(__file__), '../..')


def one(path):
    name = os.path.basename(path)[:-4]
    im = Image.open(path).convert('RGBA')
    im = im.crop(im.getbbox())
    n = max(im.size) + 2
    a = np.zeros((n, n, 4), 'uint8')
    a[(n - im.height) // 2:(n - im.height) // 2 + im.height, (n - im.width) // 2:(n - im.width) // 2 + im.width] = np.array(im)
    solid = a[..., 3] > 100
    a[~solid] = 0
    a[solid, 3] = 255
    flat = a.reshape(-1, 4)
    cols, idx = np.unique(flat, axis=0, return_inverse=True)
    idx = idx.reshape(n, n)
    k = max(4, 256 // n)
    best, which = None, None
    for i in range(len(cols)): # every colour keeps the ground where it is the strongest, which rounds the steps off
        m = np.kron((idx == i).astype('float32'), np.ones((k, k), 'float32'))
        m = nd.gaussian_filter(m, k * 0.62)
        if best is None:
            best, which = m, np.zeros(m.shape, int)
        else:
            w = m > best
            best = np.where(w, m, best)
            which[w] = i
    c = cols[which].astype(float) / 255
    al = c[..., 3]
    rgb_ = c[..., :3] * (1 + 0.05 * noise(al.shape, k * 0.5, 3, (3, 0.7), 28))[..., None]
    rgb_ = nd.gaussian_filter(rgb_ * al[..., None], (k * 0.16, k * 0.16, 0)) / np.maximum(nd.gaussian_filter(al, k * 0.16), 1e-3)[..., None]
    out = Image.fromarray((np.dstack([rgb_.clip(0, 1), al]) * 255).astype('uint8'), 'RGBA').resize((96, 96), Image.LANCZOS)
    save(out, os.path.join(ROOT, 'art/hud/icons/old_%s.webp' % name), 84)


if __name__ == '__main__':
    done = {f.__name__ for f in icons.ALL}
    for f in glob.glob(os.path.join(ROOT, 'art/hud/icons/old_*.webp')):
        os.remove(f)
    todo = [p for p in sorted(glob.glob(os.path.join(ROOT, 'art/icons/*.png'))) if os.path.basename(p)[:-4] not in done]
    todo += [os.path.join(ROOT, 'art/kinds/face_%s.png' % n) for n in ('marshal', 'shepherd', 'gardener')]
    with ProcessPoolExecutor() as p:
        list(p.map(one, todo))
