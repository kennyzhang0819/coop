"""python3 tools/hud/clips.py [p_gunships,p_barrage]: short clips of the powers, and of what each commander has of his own, for the screen
before a game: art/hud/clips/<power>.webp. Each is staged and filmed in the game by tools/stage_shot.gd (needs xvfb-run), where a scene says
who stands there and what happens when, and laid out as pictures, seven by six at twelve a second, as CLIP and PACE in view/hud/prepare.gd
have them. A new power needs a line in HOW, the second its clip begins, and a scene."""
import glob
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '../..')
W, H, COLS, ROWS, PACE = 480, 270, 7, 6, 12
N = COLS * ROWS
HOW = {
    'marshal_own': 0.0, 'p_standard': 0.0, 'p_gunships': 0.0, 'p_barrage': 0.0, 'p_daybreak': 0.0,
    'shepherd_own': 0.0, 'p_wolves': 0.0, 'p_honey': 0.0, 'p_bile_rain': 0.0, 'p_stampede': 0.0,
    'gardener_own': 0.0, 'p_field': 0.0, 'p_sunstrike': 0.0, 'p_dewfall': 0.3, 'p_sunbeam': 0.0}


def film(name):
    t0 = HOW[name]
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run(['xvfb-run', '-a', '-s', '-screen 0 %dx%dx24' % (W * 2, H * 2), 'godot', '--audio-driver', 'Dummy', '--fixed-fps', '20', '--resolution', '%dx%d' % (W * 2, H * 2),
                            '--path', '.', '-s', 'tools/stage_shot.gd', '--', 'pack=0', 'map=moor', 'out=' + d, 'clip=%g' % (t0 + N / PACE + 0.05), name], cwd=ROOT, capture_output=True, text=True, timeout=900)
        shots = sorted(glob.glob('%s/%s/*' % (d, name)))
        if not shots:
            print(name, 'nothing filmed', r.stdout[-600:], r.stderr[-600:])
            return
        sheet = Image.new('RGB', (W * COLS, H * ROWS))
        for i in range(N):
            im = Image.open(shots[min(len(shots) - 1, round((t0 + i / PACE) * 20))]).convert('RGB').resize((W, H), Image.LANCZOS)
            sheet.paste(im, (i % COLS * W, i // COLS * H))
        to = os.path.join(ROOT, 'art/hud/clips/%s.webp' % name)
        os.makedirs(os.path.dirname(to), exist_ok=True)
        sheet.save(to, 'WEBP', quality=66, method=6)
        print(name, len(shots), 'ticks,', os.path.getsize(to) // 1024, 'KB', flush=True)


if __name__ == '__main__':
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(film, sys.argv[1].split(',') if len(sys.argv) > 1 else HOW))
