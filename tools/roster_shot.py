"""Writes docs/images/roster.jpg: the schemes of docs/roster.md side by side, each on portraits we have, coloured by rule. python3 tools/roster_shot.py
Only a sketch of the colours: shapes, cloth and faces are still those of today. Also prints how far apart the schemes are."""
import itertools
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import glob

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
# name: the two colours (most of it first), the light, what the dark, the bright and the cloth of a portrait become (0 first, 1 second), the army
S = {
    'The Regard': ('#F4F6F2', '#0FA89A', '#7FFFF0', 1, 0, 1, 'mothling rover watchpod gazer hacker dew_lens'),
    'Underneath': ('#1B2B22', '#A8E815', '#E6FF9A', 0, 1, 1, 'sporeling sporecap bulb sporecaller toad spore_house'),
    'The Standing Order': ('#FFD21A', '#2E3138', '#FFFFFF', 1, 0, 0, 'snapmine autogun howitzer bomber guard_tower thunderer'),
    'The Long Hunger': ('#17131A', '#E01B24', '#FF8A5C', 0, 1, 1, 'wolf snapper quillback croc rhino pack_alpha'),
    'Vesper': ('#1F2F86', '#F7B92E', '#FFF0B0', 0, 1, 1, 'locust bat blightwing nurse mosquito moth'),
    'Nobody': ('#F2E6CC', '#FF6A13', '#FFC46B', 1, 0, 1, 'archer sapper flamer marksman thunderer'),
    'Evermay': ('#FF4F9A', '#0B5C46', '#FFD9EC', 1, 0, 0, 'thornblade glaive_fern kite_bloom snapvine elder_bloom storm_lotus'),
    'The Tithe': ('#8FDCFF', '#7A1230', '#FFFFFF', 1, 0, 1, 'buggy burstpod changeling chopper seed_gate skyhawk'),
}
GROUND = {'moor': '#5C7A3C', 'mesa': '#C79A5E', 'foundry': '#6C7686', 'the Blight': '#7A35E0'}


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255


def lab(c):
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    x = np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]]) @ c / np.array([.9505, 1, 1.089])
    f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def ramp(c, l): # a colour in light and shade
    l = l[..., None]
    return np.where(l < 0.5, c * (0.38 + 1.24 * l), c + (1 - c) * (l - 0.5) * 0.9)


def coloured(kind, s, n):
    a = np.array(Image.open('art/hud/faces/%s.webp' % kind).convert('RGBA').resize((n, n), Image.LANCZOS)) / 255
    two = [rgb(s[0]), rgb(s[1])]
    l = a[..., :3] @ [0.3, 0.59, 0.11]
    cut = 0.56 if s[3] == 0 and s[4] == 1 else 0.36 # who is dark first stays mostly dark
    k = np.clip((l - cut) / 0.10, 0, 1)[..., None]
    out = ramp(two[s[3]], np.clip(l * 1.5, 0, 1)) * (1 - k) + ramp(two[s[4]], np.clip(l * 1.15, 0, 1)) * k
    sat = a[..., :3].max(-1) - a[..., :3].min(-1)
    glow = np.clip((sat - 0.45) / 0.15, 0, 1) * np.clip((a[..., :3].max(-1) - 0.85) / 0.1, 0, 1) # what shone keeps shining
    out = out * (1 - glow[..., None]) + rgb(s[2]) * glow[..., None]
    alpha = a[..., 3]
    p = 'art/hud/faces/dye/%s.webp' % kind
    if os.path.exists(p):
        d = np.array(Image.open(p).convert('RGBA').resize((n, n), Image.LANCZOS)) / 255
        m = d[..., 3:]
        out = out * (1 - m) + ramp(two[s[5]], np.clip(d[..., :3].mean(-1) * 0.62, 0, 1)) * m
        alpha = np.maximum(alpha, m[..., 0])
    return Image.fromarray((np.dstack([np.clip(out, 0, 1), alpha]) * 255).astype('uint8'), 'RGBA')


def font(n):
    f = sorted(x for x in glob.glob('/usr/share/fonts/**/*.ttf', recursive=True) if 'Sans' in x and 'Bold' not in x)
    return ImageFont.truetype(f[0], n) if f else ImageFont.load_default(n)


n, left = 128, 290
im = Image.new('RGB', (left + 6 * n + 10, 8 * (n + 8) + 62), '#4a4a4e')
d = ImageDraw.Draw(im)
for r, (name, s) in enumerate(S.items()):
    y = 6 + r * (n + 8)
    for i, kind in enumerate(s[6].split()): # on the three grounds in turn
        g = list(GROUND.values())[i // 2]
        d.rectangle([left + i * n, y, left + (i + 1) * n, y + n], fill=tuple((rgb(g) * 255 * 0.72).astype(int)))
        p = coloured(kind, s, n - 6)
        im.paste(p, (left + i * n + 3, y + 3), p)
    d.text((10, y + 8), name, fill='white', font=font(20))
    for i, (w, c) in enumerate(((150, s[0]), (80, s[1]), (26, s[2]))):
        x = 10 + (0, 150, 230)[i]
        d.rectangle([x, y + 42, x + w, y + 96], fill=c)
    d.text((10, y + 102), '%s   %s   %s' % s[:3], fill='#dddddd', font=font(13))
y = 8 * (n + 8) + 12
d.text((10, y + 8), 'The grounds, and the foe', fill='white', font=font(16))
for i, (k, c) in enumerate(GROUND.items()):
    d.rectangle([left + i * 190, y, left + i * 190 + 180, y + 40], fill=c)
    d.text((left + i * 190 + 8, y + 10), k, fill='white', font=font(16))
im.save('docs/images/roster.jpg', quality=84)

far = lambda a, b: np.linalg.norm(lab(rgb(a)) - lab(rgb(b)))
pairs = []
for a, b in itertools.combinations(S, 2): # nine parts of two colours: two thirds and a third
    A, B = S[a], S[b]
    pairs.append((0.5 * far(A[0], B[0]) + 0.2 * far(A[1], B[1]) + 0.3 * min(far(A[0], B[1]), far(A[1], B[0])), a, b))
for p in sorted(pairs)[:6]:
    print('%5.1f  %s / %s' % p)
for a, s in S.items():
    print(a, {k: int(max(far(s[0], g), far(s[1], g))) for k, g in GROUND.items()}, 'violet', int(min(far(s[0], GROUND['the Blight']), far(s[1], GROUND['the Blight']))))
