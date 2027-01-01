"""A small painter for the HUD: shapes become swollen forms, lit from the upper left in a few soft-edged tones, with brush marks,
warm light and violet shade, and an ink line round them. Everything is in units of a picture 100 wide. docs/hud-ideas.md"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

INK = (0.17, 0.11, 0.20)
LIGHT = np.array([-0.52, -0.62, 0.59])


OWN = ['#c8323c'] # what 'ours' stands for while it is painted


def rgb(h):
    if h == 'ours':
        h = OWN[0]
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def noise(shape, size, seed, stretch=(1, 1), turn=0.0):
    """Soft noise, about 0, spread 1."""
    r = np.random.default_rng(seed)
    h, w = shape
    n = nd.gaussian_filter(r.standard_normal((h, w)), (size * stretch[1], size * stretch[0]), mode='wrap')
    if turn:
        n = nd.rotate(n, turn, reshape=False, mode='wrap', order=1)
    return (n - n.mean()) / (n.std() + 1e-9)


def spline(pts, closed=True, steps=14):
    """A smooth line through points."""
    p = np.array(pts, float)
    n = len(p)
    out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = (p[(i - 1) % n], p[i], p[(i + 1) % n], p[(i + 2) % n]) if closed else (p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, n - 1)])
        for t in np.linspace(0, 1, steps, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-1])
    return [tuple(q) for q in out]


class Canvas:
    def __init__(self, w, h=None, unit=None, over=3, seed=1):
        """w, h: pixels of the outcome; unit: pixels that 1 stands for (100 units go across by default)."""
        self.w, self.h, self.over = w, h or w, over
        self.k = (unit or w / 100.0) * over
        self.W, self.H = self.w * over, self.h * over
        self.col = np.zeros((self.H, self.W, 3))
        self.a = np.zeros((self.H, self.W))
        self.seed = seed

    # --- masks ---
    def _im(self):
        im = Image.new('L', (self.W, self.H), 0)
        return im, ImageDraw.Draw(im)

    def _p(self, pts):
        return [(x * self.k, y * self.k) for x, y in pts]

    def poly(self, pts, soft=0.0):
        im, d = self._im()
        d.polygon(self._p(pts), fill=255)
        return self.round(np.array(im) / 255.0, soft)

    def blob(self, pts, soft=0.0):
        return self.poly(spline(pts), soft)

    def disc(self, x, y, r, ry=None):
        im, d = self._im()
        ry = ry or r
        d.ellipse([(x - r) * self.k, (y - ry) * self.k, (x + r) * self.k, (y + ry) * self.k], fill=255)
        return np.array(im) / 255.0

    def box(self, x, y, w, h, r=0.0):
        im, d = self._im()
        d.rounded_rectangle([x * self.k, y * self.k, (x + w) * self.k, (y + h) * self.k], r * self.k, fill=255)
        return np.array(im) / 255.0

    def line(self, pts, width, smooth=False, ends=None):
        """ends: the width at the end, for one that tapers."""
        im, d = self._im()
        p = spline(pts, False, 20) if smooth else [tuple(q) for q in np.concatenate([np.linspace(a, b, 30) for a, b in zip(pts[:-1], pts[1:])])]
        n = len(p)
        last = None
        for i, (x, y) in enumerate(p):
            r = (width if ends is None else width + (ends - width) * i / max(1, n - 1)) / 2
            d.ellipse([(x - r) * self.k, (y - r) * self.k, (x + r) * self.k, (y + r) * self.k], fill=255)
            if last:
                d.line([last[0] * self.k, last[1] * self.k, x * self.k, y * self.k], fill=255, width=max(1, int(r * 2 * self.k)))
            last = (x, y)
        return np.array(im) / 255.0

    def round(self, m, r):
        """Rounds corners, both ways."""
        if r <= 0:
            return m
        return np.clip((nd.gaussian_filter(m, r * self.k * 0.55) - 0.5) * 6 / max(1, 1) + 0.5, 0, 1)

    def wobble(self, m, much=0.5, size=6.0, seed=0):
        """Edges as of a hand."""
        s = size * self.k
        dx = noise(m.shape, s, self.seed + seed) * much * self.k
        dy = noise(m.shape, s, self.seed + seed + 50) * much * self.k
        y, x = np.mgrid[0:self.H, 0:self.W]
        return nd.map_coordinates(m, [y + dy, x + dx], order=1, mode='nearest')

    # --- paint ---
    def lay(self, m, col, a=1.0):
        """Flat paint over what is there. col: a colour or a picture."""
        m = np.clip(m, 0, 1) * a
        col = np.asarray(col)
        out = m + self.a * (1 - m)
        self.col = (col * m[..., None] + self.col * (self.a * (1 - m))[..., None]) / np.maximum(out, 1e-6)[..., None]
        self.a = out

    def form(self, m, col, swell=8.0, high=1.0, ink=1.6, tones=None, rough=1.0, shine=0.5, grain=0.0, way=None, flat=0.0, seed=0, shadow=0.0):
        """A swollen form of one colour. swell: how far in from the edge it goes on rising; high: how steep; ink: width of the line.
        grain: streaks along `way` degrees, for wood and cloth."""
        m = np.clip(m, 0, 1)
        col = rgb(col) if isinstance(col, str) else np.asarray(col)
        inside = m > 0.5
        if not inside.any():
            return
        s = swell * self.k
        d = np.minimum(nd.distance_transform_edt(inside), s) / s
        h = np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)) * s * 0.62 * high
        h = nd.gaussian_filter(h, 0.55 * self.k)
        mark = noise(m.shape, 2.6 * self.k, self.seed + seed + 7, (1.9, 0.75), 28 if way is None else way)
        big = noise(m.shape, 7.0 * self.k, self.seed + seed + 9)
        h = h + mark * 0.30 * self.k * rough + big * 0.5 * self.k * rough
        if grain:
            h = h + noise(m.shape, 1.1 * self.k, self.seed + seed + 11, (9, 0.8), 0 if way is None else way) * 0.35 * self.k * grain
        gy, gx = np.gradient(h)
        n = np.dstack([-gx, -gy, np.ones_like(h)])
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        lit = (n @ LIGHT) + flat * 0.2
        y = np.mgrid[0:self.H, 0:self.W][0]
        ys = np.where(inside.any(1))[0]
        fall = (y - ys[0]) / max(1, ys[-1] - ys[0])
        lit = lit - 0.14 * (fall - 0.4) + mark * 0.035 * rough
        # deep, shade, body, light: soft borders, three strokes wide
        grey = float(col @ [0.3, 0.6, 0.1])
        shade = col * np.array([0.52, 0.46, 0.68]) + np.array([0.035, 0.02, 0.085])
        deep = col * np.array([0.30, 0.25, 0.46]) + np.array([0.035, 0.018, 0.08])
        light = np.clip(col * np.array([1.30, 1.22, 1.02]) + np.array([0.09, 0.075, 0.02]), 0, 1)
        if tones:
            deep, shade, light = [rgb(t) if isinstance(t, str) else np.asarray(t) for t in tones]

        def step(a, w=0.07):
            t = np.clip((lit - a + w) / (2 * w), 0, 1)
            return (t * t * (3 - 2 * t))[..., None]
        c = deep + (shade - deep) * step(0.10)
        c = c + (col - c) * step(0.40)
        c = c + (light - c) * step(0.76)
        if shine:
            c = c + (np.clip(light * 1.12 + 0.16, 0, 1) - c) * step(0.93, 0.03) * shine
        c = c * (1 + big[..., None] * 0.035 * rough)
        c = np.clip(c, 0, 1)
        if shadow:
            self.shadow(m, shadow)
        if ink:
            out = np.clip((nd.gaussian_filter(m, 0.3 * self.k) - 0.5) * 4 + 0.5, 0, 1)
            r = ink * self.k
            far = nd.distance_transform_edt(m < 0.5)
            width = r * (1.0 + 0.22 * big)
            line = np.clip(width - far + 0.5, 0, 1) * (far > 0) + out
            dark = np.array(INK) * 0.75 + deep * 0.35
            self.lay(np.clip(line, 0, 1), dark)
        self.lay(m, c)

    def shadow(self, m, much=0.5, off=(1.6, 2.6), blur=1.8, col=INK):
        s = nd.shift(np.clip(m, 0, 1), (off[1] * self.k, off[0] * self.k), order=1)
        self.lay(nd.gaussian_filter(s, blur * self.k), np.asarray(col) * 0.6, much)

    def stroke(self, pts, col, width, ink=0.0, a=1.0, smooth=True, ends=None):
        """A single dab of the brush on what is there."""
        m = self.line(pts, width, smooth, ends)
        self.lay(np.clip(m, 0, 1), rgb(col) if isinstance(col, str) else col, a)

    def cut(self, m):
        self.a = self.a * (1 - np.clip(m, 0, 1))

    def glow(self, x, y, r, col, a=0.8):
        yy, xx = np.mgrid[0:self.H, 0:self.W] / self.k
        d = np.hypot(xx - x, yy - y) / r
        self.lay(np.clip(1 - d, 0, 1) ** 1.6, rgb(col), a)

    def done(self):
        c = np.dstack([self.col * self.a[..., None], self.a])
        o = self.over
        c = c.reshape(self.h, o, self.w, o, 4).mean((1, 3))
        a = c[..., 3:4]
        out = np.dstack([c[..., :3] / np.maximum(a, 1e-6), a])
        # a last touch: edges between tones a little crisper
        soft = nd.gaussian_filter(out[..., :3], (1.0, 1.0, 0))
        out[..., :3] = np.clip(out[..., :3] + (out[..., :3] - soft) * 0.45, 0, 1)
        return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype('uint8'), 'RGBA')


def save(im, path, q=90):
    im.save(path, 'WEBP', quality=q, method=6, alpha_quality=92, exact=False)
