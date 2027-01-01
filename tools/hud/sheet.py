"""python3 tools/hud/sheet.py <dir of pictures>: docs/images/hud/ideas-*.jpg, out of <hud>_<scene>.png made by tools/hud_ideas_shot.gd."""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), '../..')
OUT = ROOT + '/docs/images/hud/'
src = sys.argv[1]
for h in 'abc':
    for s in ('idle', 'one', 'army', 'house'):
        Image.open('%s/%s_%s.png' % (src, h, s)).convert('RGB').save(OUT + 'ideas-%s-%s.jpg' % (h, s), quality=80, optimize=True)
font = ImageFont.truetype(ROOT + '/art/fonts/barlow-condensed-600.ttf', 34)
W, H, T = 1200, 675, 46
im = Image.new('RGB', (W * 2 + 12, (H + T) * 2 + 12), '#1d1730')
d = ImageDraw.Draw(im)
names = {'today': "Today's", 'a': 'A   One Stroke', 'b': 'B   The Cairn', 'c': 'C   A Hand of Cards'}
for i, (h, n) in enumerate(names.items()):
    x, y = i % 2 * (W + 12), i // 2 * (H + T + 12)
    d.text((x + 14, y + 2), n, font=font, fill='#fbf0d6')
    im.paste(Image.open('%s/%s_army.png' % (src, h)).convert('RGB').resize((W, H), Image.LANCZOS), (x, y + T))
im.save(OUT + 'ideas-side-by-side.jpg', quality=82, optimize=True)
