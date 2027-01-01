"""python3 tools/hud/clips.py [p_gunships,p_barrage]: short clips of the powers for the screen before a game, art/hud/clips/<power>.webp.
Each is filmed in the game by tools/spell_shot.gd (needs xvfb-run) and laid out as thirty pictures, six by five, as CLIP in view/hud/prepare.gd
has them. A new power needs a line in HOW: seconds from and to, which thirty pictures are taken out of, and how wide one sees."""
import glob
import os
import subprocess
import sys
import tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '../..')
W, H, COLS, ROWS = 400, 225, 6, 5
HOW = {
    'p_standard': (0.0, 4.0, 1.25), 'p_gunships': (0.0, 5.0, 1.45), 'p_barrage': (0.2, 4.6, 1.5), 'p_daybreak': (0.0, 5.0, 1.7),
    'p_wolves': (0.0, 3.6, 1.15), 'p_honey': (0.0, 4.0, 1.25), 'p_bile_rain': (0.2, 5.0, 1.6), 'p_stampede': (0.0, 4.0, 1.25),
    'p_field': (0.0, 3.0, 1.15), 'p_sunstrike': (0.0, 3.0, 1.15), 'p_dewfall': (0.0, 3.0, 1.1), 'p_sunbeam': (0.0, 5.0, 1.8),
    'roar': (0.0, 1.7, 1.35)}


def film(name):
    t0, t1, wide = HOW[name]
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run(['xvfb-run', '-a', '-s', '-screen 0 %dx%dx24' % (W * 2, H * 2), 'godot', '--resolution', '%dx%d' % (W * 2, H * 2), '--path', '.', '-s', 'tools/spell_shot.gd', '--',
                            'pack=0', 'map=moor', 'out=' + d, 'clip=%g' % t1, 'wide=%g' % wide, name], cwd=ROOT, capture_output=True, text=True, timeout=900)
        shots = sorted(glob.glob('%s/%s/*' % (d, name)))
        if not shots:
            print(name, 'nothing filmed', r.stdout[-600:], r.stderr[-600:])
            return
        shots = shots[int(t0 * 20):]
        n = COLS * ROWS
        sheet = Image.new('RGB', (W * COLS, H * ROWS))
        for i in range(n):
            im = Image.open(shots[min(len(shots) - 1, round(i * (len(shots) - 1) / (n - 1)))]).convert('RGB').resize((W, H), Image.LANCZOS)
            sheet.paste(im, (i % COLS * W, i // COLS * H))
        to = os.path.join(ROOT, 'art/hud/clips/%s.webp' % name)
        os.makedirs(os.path.dirname(to), exist_ok=True)
        sheet.save(to, 'WEBP', quality=62, method=6)
        print(name, len(shots), 'pictures,', os.path.getsize(to) // 1024, 'KB')


if __name__ == '__main__':
    for n in sys.argv[1].split(',') if len(sys.argv) > 1 else HOW:
        film(n)
