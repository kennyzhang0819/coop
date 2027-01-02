"""python3 tools/hud/icons.py [out dir] [name,name]: the painted icons of the HUD, art/hud/icons/<name>.webp. Names are the `icon` in data/."""
import math
import sys
import os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
import paint
from paint import Canvas, save, rgb, spline

SIZE = 128
# OURS is the cloth in the player's own colour: it goes into a picture of its own, dye/<name>.webp, and the HUD lays it on
STEEL, GOLD, WOOD, OURS, RED, LEAF, BONE, VIOLET, CYAN = '#8f97a8', '#dca338', '#9a6238', 'ours', '#cf4536', '#6aa63e', '#e6d6b0', '#8a5cc8', '#4cc4e0'


def turned(pts, deg, at=(50, 50), scale=1.0, move=(0, 0)):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(at[0] + ((x - at[0]) * c - (y - at[1]) * s) * scale + move[0], at[1] + ((x - at[0]) * s + (y - at[1]) * c) * scale + move[1]) for x, y in pts]


def star(x, y, r, n, inner, turn=-90):
    return [(x + math.cos(math.radians(turn + i * 180 / n)) * (r if i % 2 == 0 else r * inner), y + math.sin(math.radians(turn + i * 180 / n)) * (r if i % 2 == 0 else r * inner)) for i in range(n * 2)]


def arc(x, y, r, a, b, n=24):
    return [(x + math.cos(math.radians(a + (b - a) * i / n)) * r, y + math.sin(math.radians(a + (b - a) * i / n)) * r) for i in range(n + 1)]


def sword(c, deg, at=(50, 50), s=1.0, blade=STEEL, move=(0, 0)):
    t = lambda p: turned(p, deg, at, s, move)
    c.form(c.poly(t([(43, 60), (41.5, 16), (50, 3), (58.5, 16), (57, 60)]), 0.8), blade, 6, 1.25, shine=0.9)
    c.stroke(t([(50, 14), (50, 57)]), '#5d6480', 1.8 * s, a=0.7)
    c.form(c.line(t([(50, 66), (50, 88)]), 8.5 * s), '#8a4a30', 4, 1.1, grain=0.6)
    for y in (72, 79):
        c.stroke(t([(46.5, y), (53.5, y + 2)]), '#e8b262', 1.6 * s)
    c.form(c.blob(t([(28, 58), (40, 61), (50, 59), (60, 61), (72, 58), (74, 65), (60, 69), (50, 68), (40, 69), (26, 65)])), GOLD, 5, 1.1)
    c.form(c.disc(*t([(50, 91)])[0], 6.5 * s), GOLD, 5, 1.1)


def move(c): # a boot that steps out
    c.form(c.blob([(36, 8), (64, 10), (64, 30), (62, 50), (76, 58), (92, 68), (93, 80), (60, 82), (34, 80), (33, 55), (35, 30)]), '#a8683a', 12, 1.15)
    c.form(c.blob([(31, 78), (45, 76), (60, 78), (80, 76), (95, 78), (94, 88), (60, 91), (32, 90)]), '#5d3a30', 5, 1.0)
    c.form(c.blob([(31, 6), (50, 9), (69, 7), (70, 22), (50, 25), (31, 22)]), '#d9b074', 6, 1.0)
    c.form(c.line([(35, 51), (50, 57), (64, 52)], 7, True), '#6e4030', 4, 1.0, ink=1.0)
    c.form(c.box(44, 50, 12, 12, 3), GOLD, 4, 1.2, ink=1.0)
    for y, x in ((34, 6), (50, 2), (66, 8)):
        c.stroke([(x, y), (x + 20, y - 1)], '#f6e7bd', 4.6, ends=1.5)


def stop(c): # an open gauntlet
    for x, y, t in ((31, 22, -10), (43, 11, -3), (56, 11, 4), (68, 20, 11)):
        c.form(c.line(turned([(x, y), (x + (50 - x) * 0.18, 52)], 0), 11.5), STEEL, 6, 1.15, ink=1.4, seed=int(x))
    c.form(c.line([(86, 45), (76, 56), (64, 68)], 12.5, True), STEEL, 6, 1.15)
    c.form(c.blob([(28, 46), (50, 41), (71, 46), (72, 64), (64, 76), (36, 76), (28, 64)]), STEEL, 12, 1.1)
    c.stroke([(36, 54), (50, 58), (64, 53)], '#5b6078', 2.2, a=0.75)
    c.form(c.blob([(31, 74), (50, 71), (69, 74), (74, 93), (50, 97), (26, 93)]), OURS, 9, 1.0)
    c.form(c.line([(29, 76), (50, 73), (71, 76)], 6, True), GOLD, 3, 1.1, ink=1.1)


def shield_(c, face=OURS, sign=True):
    out = [(50, 6), (70, 11), (88, 12), (87, 44), (76, 72), (50, 95), (24, 72), (13, 44), (12, 12), (30, 11)]
    c.form(c.blob(out), STEEL if face == OURS else GOLD, 5, 1.2) # steel, or a golden player's would be all gold
    c.form(c.blob(turned(out, 0, (50, 48), 0.80)), face, 16, 0.9, ink=1.0)
    if sign:
        c.form(c.poly([(45, 22), (55, 22), (55, 38), (70, 38), (70, 48), (55, 48), (55, 74), (50, 79), (45, 74), (45, 48), (30, 48), (30, 38), (45, 38)], 0.8), BONE, 4, 1.0, ink=1.0)


def hold(c):
    shield_(c)


def shield(c):
    shield_(c, '#4aa6dc', False)
    c.glow(50, 44, 26, '#d8fbff', 0.9)
    c.stroke([(36, 30), (30, 46), (35, 60)], '#f2ffff', 4, ends=1)


def attack(c):
    sword(c, 45, (50, 50), 1.08, '#a3abbd', (1, -1))


def patrol(c): # round and back
    for t, col in ((0, GOLD), (180, LEAF)):
        c.form(c.line(turned(arc(50, 50, 32, 188, 322), t), 12), col, 6, 1.1)
        c.form(c.poly(turned([(91, 46), (59, 37), (84, 15)], t + 4), 1.0), col, 7, 1.1)
        c.lay(c.line(turned(arc(50, 50, 32, 290, 318), t), 9), rgb(col) * 1.02, 0.9)


def rally(c):
    c.form(c.line([(27, 12), (30, 94)], 7), WOOD, 4, 1.1, grain=1, way=90)
    c.form(c.blob([(29, 15), (45, 12), (62, 20), (92, 17), (80, 35), (90, 54), (62, 57), (45, 49), (30, 54)]), OURS, 12, 0.9, rough=1.6)
    c.form(c.blob(turned([(50, 50), (60, 44), (70, 50), (60, 58)], 0, (60, 50), 1, (-3, -15))), BONE, 4, 1, ink=1)
    c.form(c.disc(27, 9, 7), GOLD, 5, 1.1)
    c.form(c.blob([(12, 92), (30, 84), (48, 92), (30, 97)]), LEAF, 5, 1)


def cancel(c):
    for a, b in (([(20, 18), (48, 46), (82, 83)]), ([(82, 17), (52, 50), (17, 82)])) and ((( (20, 18), (48, 46), (82, 83)), 0), (((82, 17), (52, 50), (17, 82)), 1)):
        c.form(c.wobble(c.line(a, 17, True, 11), 1.4, 5, b), RED, 8, 1.0, rough=1.6, seed=b)


def building(c): # a hammer over a dressed stone
    c.form(c.blob([(14, 70), (50, 66), (88, 70), (90, 92), (50, 96), (12, 92)]), '#8b8496', 8, 1)
    c.stroke([(50, 69), (49, 94)], '#57506a', 2, a=0.8)
    c.form(c.line([(74, 78), (40, 28)], 9), WOOD, 5, 1.1, grain=1, way=55)
    c.form(c.poly(turned([(26, 14), (70, 14), (74, 20), (74, 36), (26, 40), (18, 27)], -34, (48, 27), 0.98, (-8, 1)), 1.6), STEEL, 9, 1.2, shine=0.8)
    c.form(c.poly(turned([(44, 12), (55, 12), (55, 40), (44, 41)], -34, (48, 27), 0.98, (-8, 1)), 0.8), GOLD, 4, 1, ink=1)


def building_late(c): # the hammer over a great cog: what needs another house first
    cog = c.disc(55, 55, 29)
    for i in range(8):
        cog = np.maximum(cog, c.poly(turned([(47, 15), (63, 15), (66, 31), (44, 31)], i * 45, (55, 55)), 1))
    c.form(cog * (1 - c.disc(55, 55, 11)), GOLD, 9, 1.1)
    c.form(c.line([(80, 88), (38, 28)], 9), WOOD, 5, 1.2, grain=1, way=55)
    c.form(c.poly(turned([(26, 14), (70, 14), (74, 20), (74, 36), (26, 40), (18, 27)], -34, (48, 27), 0.98, (-10, 1)), 1.6), STEEL, 9, 1.25, shine=0.8)
    c.form(c.poly(turned([(44, 12), (55, 12), (55, 40), (44, 41)], -34, (48, 27), 0.98, (-10, 1)), 0.8), '#7a4a34', 4, 1, ink=1)


def pump_runs(c): # oil that comes by itself: a drop before a cog
    cog = c.disc(55, 55, 29)
    for i in range(8):
        cog = np.maximum(cog, c.poly(turned([(47, 15), (63, 15), (66, 31), (44, 31)], i * 45, (55, 55)), 1))
    c.form(cog, STEEL, 9, 1.1)
    c.form(c.blob([(44, 10), (57, 34), (68, 58), (62, 82), (44, 91), (26, 82), (20, 58), (31, 34)]), '#3fae78', 12, 1.25)
    c.stroke([(32, 58), (34, 73)], '#ffffff', 5, a=0.8)


def two_at_once(c): # two arrows side by side
    for x, s in ((30, 1), (70, 2)):
        c.form(c.line([(x, 92), (x, 24)], 7), WOOD, 3, 1.1, seed=s, grain=1, way=90)
        c.form(c.poly([(x, 3), (x + 15, 30), (x, 24), (x - 15, 30)], 1), STEEL, 6, 1.2, seed=s, shine=0.8)
        for d in (-1, 1):
            c.form(c.poly([(x + 2 * d, 68), (x + 15 * d, 78), (x + 15 * d, 97), (x + 2 * d, 88)], 1), GOLD, 5, 1.1, seed=s)


def rampart(c):
    c.form(c.box(24, 34, 52, 60, 3), '#8b8496', 14, 0.9)
    c.form(c.poly([(16, 12), (30, 12), (30, 21), (42, 21), (42, 12), (58, 12), (58, 21), (70, 21), (70, 12), (84, 12), (80, 42), (20, 42)], 1), '#9f98a6', 7, 1.1)
    for x, y, w in ((30, 52, 13), (55, 50, 14), (28, 72, 12), (62, 74, 11)):
        c.stroke([(x, y), (x + w, y)], '#5d5670', 2.4, a=0.7)
    c.form(c.blob([(41, 95), (41, 72), (50, 62), (59, 72), (59, 95)]), '#6a3e2c', 5, 1, grain=1, way=90)


def scrap(c): # a wrench
    c.form(c.line([(31, 31), (74, 75)], 15), STEEL, 7, 1.15)
    m = c.disc(25, 25, 21) * (1 - c.poly(turned([(18, -12), (32, -12), (32, 24), (18, 24)], -45, (25, 25))))
    c.form(m, STEEL, 9, 1.2, shine=0.9)
    m = c.disc(78, 79, 15) * (1 - c.disc(78, 79, 6.5))
    c.form(m, GOLD, 6, 1.1)


def dig(c): # a pick
    c.form(c.line([(28, 28), (78, 90)], 10), WOOD, 5, 1.1, grain=1, way=50)
    c.form(c.blob([(4, 56), (10, 32), (26, 16), (44, 10), (74, 10), (94, 18), (70, 24), (52, 27), (38, 38), (26, 48), (14, 58)]), STEEL, 8, 1.2, shine=0.9)
    c.form(c.poly(turned([(24, 20), (42, 20), (42, 38), (24, 38)], 48, (33, 29)), 1), GOLD, 5, 1.1, ink=1.1)


def crystal(c, pts, col, seed=0):
    c.form(c.poly(pts, 0.6), col, 9, 0.9, rough=0.5, seed=seed, tones=('#1e4a86', '#2f86ba', '#b6f4fb'))
    top = pts[0]
    low = ((pts[2][0] + pts[3][0]) / 2, (pts[2][1] + pts[3][1]) / 2)
    c.lay(c.poly([top, pts[1], pts[2], low], 0.4), rgb('#1f5f9c'), 0.45)
    c.stroke([top, low], '#e4ffff', 1.8, a=0.75, smooth=False)


def ore(c):
    crystal(c, [(24, 32), (38, 44), (42, 90), (18, 90), (10, 46)], CYAN, 1)
    crystal(c, [(80, 40), (92, 52), (84, 92), (62, 90), (66, 50)], CYAN, 2)
    crystal(c, [(52, 4), (68, 24), (68, 94), (38, 94), (34, 24)], '#5fd2e8', 3)


def oil(c):
    c.form(c.blob([(50, 4), (58, 22), (78, 48), (82, 68), (70, 90), (50, 96), (30, 90), (18, 68), (22, 48), (42, 22)]), '#3cb878', 17, 1.0, tones=('#123f4c', '#1f7a62', '#9df2b0'))
    c.stroke([(33, 50), (29, 66), (36, 78)], '#e2ffe6', 6, ends=2.5)


def copper(c): # a sack with something blue in it
    crystal(c, [(40, 8), (52, 18), (52, 46), (34, 46), (30, 20)], CYAN, 1)
    crystal(c, [(62, 4), (72, 16), (68, 46), (50, 46), (52, 18)], CYAN, 2)
    c.form(c.blob([(32, 38), (50, 34), (70, 38), (78, 54), (90, 76), (80, 94), (50, 97), (20, 94), (11, 76), (23, 54)]), '#b98d54', 18, 1.0, rough=1.5)
    c.form(c.blob([(28, 34), (50, 30), (74, 34), (72, 44), (50, 46), (28, 44)]), '#d6b077', 6, 1.0)
    c.form(c.line([(27, 46), (50, 50), (74, 46)], 5, True), '#8a4a30', 3, 1, ink=1)


def supply(c): # a house one can live in
    c.form(c.box(22, 44, 56, 50, 3), '#dcc08c', 10, 0.9)
    c.form(c.poly([(50, 5), (95, 48), (88, 57), (12, 57), (5, 48)], 1.6), OURS, 12, 1.1)
    for y, a, b in ((34, 30, 70), (45, 18, 82)):
        c.stroke([(a, y), (50, y + 2), (b, y)], '#1d3c8c', 2.2, a=0.6)
    c.form(c.blob([(40, 95), (40, 72), (50, 64), (60, 72), (60, 95)]), '#6a3e2c', 6, 1)


def time(c): # an hourglass
    c.form(c.blob([(28, 16), (72, 16), (68, 36), (55, 50), (68, 64), (72, 84), (28, 84), (32, 64), (45, 50), (32, 36)]), '#b9d4e2', 9, 1)
    c.lay(c.blob([(35, 30), (65, 30), (52, 47), (48, 47)]), rgb('#e0a23c'), 1)
    c.lay(c.blob([(50, 62), (67, 82), (33, 82)]), rgb('#e0a23c'), 1)
    c.stroke([(50, 46), (50, 66)], '#e0a23c', 2.5)
    for y in (12, 88):
        c.form(c.line([(24, y), (76, y)], 11), WOOD, 5, 1.1, grain=1)


def energy(c):
    c.form(c.poly(star(50, 50, 47, 4, 0.36), 1.2), '#a874ee', 13, 1.1, tones=('#4a2a8c', '#7748c8', '#ecd2ff'))
    c.glow(50, 50, 22, '#ffffff', 0.9)


def stim(c): # a small red bottle
    c.form(c.blob([(41, 22), (59, 22), (59, 40), (80, 60), (83, 80), (70, 95), (30, 95), (17, 80), (20, 60), (41, 40)]), '#c8dcd8', 12, 1)
    c.form(c.blob([(24, 62), (40, 58), (60, 63), (77, 60), (79, 79), (67, 91), (33, 91), (21, 79)]), '#d8362e', 13, 1, ink=0, tones=('#5c1434', '#98203a', '#ff8a5c'))
    for x, y, r in ((40, 74, 4), (56, 80, 3), (60, 70, 2.4)):
        c.lay(c.disc(x, y, r), rgb('#ffb894'), 0.85)
    c.stroke([(28, 62), (25, 76), (31, 86)], '#ffffff', 4, a=0.85, ends=2)
    c.form(c.line([(37, 23), (63, 23)], 7), GOLD, 4, 1.1)
    c.form(c.box(42, 4, 16, 17, 4), WOOD, 5, 1.1, grain=1)


def siege(c): # spades driven into the ground
    c.form(c.blob([(6, 76), (30, 68), (50, 72), (72, 67), (95, 76), (90, 92), (50, 97), (10, 92)]), '#8a6a44', 9, 1)
    c.form(c.line([(50, 18), (50, 60)], 13), STEEL, 6, 1.2)
    for s in (-1, 1):
        c.form(c.line([(50, 30), (50 + s * 26, 44), (50 + s * 31, 76)], 10, True), STEEL, 6, 1.1)
        c.form(c.poly([(50 + s * 20, 66), (50 + s * 42, 66), (50 + s * 31, 90)], 1), GOLD, 6, 1.1)
    c.form(c.poly([(37, 56), (63, 56), (50, 90)], 1), GOLD, 7, 1.1)
    c.form(c.box(33, 8, 34, 21, 5), OURS, 8, 1.1)


def mend(c): # a heart, bandaged
    c.form(c.blob([(50, 25), (62, 11), (82, 11), (95, 30), (88, 54), (70, 76), (50, 95), (30, 76), (12, 54), (5, 30), (18, 11), (38, 11)]), '#d8403c', 18, 1.05)
    for d in (38, -38):
        c.form(c.line(turned([(27, 48), (73, 48)], d, (50, 48)), 13), BONE, 5, 0.9, ink=1.2)
    c.stroke([(45, 48), (55, 48)], '#a08860', 2, a=0.8)


def deadeye(c):
    c.form(c.disc(50, 50, 36) * (1 - c.disc(50, 50, 26)), GOLD, 5, 1.2)
    c.form(c.blob([(22, 50), (36, 36), (50, 31), (64, 36), (78, 50), (64, 64), (50, 69), (36, 64)]), '#f2e6c8', 9, 0.8, ink=1.2)
    c.form(c.disc(50, 50, 13), RED, 9, 1, ink=1.2)
    c.lay(c.disc(50, 50, 5.5), rgb('#2a1420'), 1)
    c.lay(c.disc(45.5, 45, 3.2), rgb('#ffffff'), 1)
    for d in (0, 90, 180, 270):
        c.form(c.poly(turned([(46, 2), (54, 2), (51.5, 25), (48.5, 25)], d), 0.5), STEEL, 4, 1.1, ink=1.2)


def bolt(c, pts, col='#ffe27a', ink=1.6):
    c.form(c.poly(pts, 0.5), col, 7, 0.9, ink=ink, tones=('#b06a1c', '#e0a030', '#fffbe0'))


def blackout(c):
    c.form(c.disc(50, 50, 44), '#6b46b0', 26, 1.0, tones=('#241650', '#45308c', '#a888ee'))
    c.stroke(arc(50, 50, 35, 195, 260), '#d8c4ff', 5, ends=1.5)
    bolt(c, [(58, 10), (26, 54), (46, 54), (36, 92), (74, 42), (54, 43)])


def nuke(c): # a fat bomb, nose down
    t = lambda p: turned(p, 28, (50, 50), 0.9, (0, 3))
    for s in (-1, 1):
        c.form(c.poly(t([(50 + s * 6, 34), (50 + s * 30, 20), (50 + s * 28, 2), (50 + s * 4, 14)]), 1), RED, 6, 1.1)
    c.form(c.blob(t([(50, 97), (68, 86), (77, 64), (70, 40), (58, 26), (42, 26), (30, 40), (23, 64), (32, 86)])), '#5c6074', 20, 1.1, shine=0.9)
    c.form(c.poly(t([(28, 48), (72, 48), (76, 60), (24, 60)]), 0.5), '#e8b030', 9, 0.9, ink=1.0)
    for x in (32, 46, 60):
        c.lay(c.poly(t([(x, 48), (x + 7, 48), (x + 13, 60), (x + 5, 60)])), rgb('#3a2638'), 0.95)
    c.form(c.line(t([(50, 4), (50, 32)]), 11), STEEL, 5, 1.1)


def cloak(c):
    c.form(c.blob([(50, 4), (70, 14), (80, 36), (78, 54), (92, 92), (68, 96), (50, 93), (32, 96), (8, 92), (22, 54), (20, 36), (30, 14)]), '#5a4a94', 18, 1.1, rough=1.5)
    c.form(c.blob([(50, 20), (63, 29), (67, 46), (60, 62), (50, 67), (40, 62), (33, 46), (37, 29)]), '#241a3a', 8, 0.4, ink=1.0)
    for x in (43, 57):
        c.lay(c.disc(x, 45, 3.6, 2.4), rgb('#9ff2ff'), 1)
    c.form(c.disc(50, 71, 7), GOLD, 5, 1.1)


def army(c): # a helm with a plume
    c.form(c.blob([(34, 20), (20, 8), (38, 2), (66, 3), (88, 16), (96, 40), (90, 62), (80, 48), (72, 28), (54, 18)]), OURS, 9, 1.0, rough=1.8)
    c.form(c.blob([(20, 50), (26, 28), (46, 17), (66, 23), (78, 42), (80, 70), (74, 90), (54, 88), (50, 95), (28, 90), (20, 72)]), STEEL, 18, 1.15, shine=0.9)
    c.lay(c.wobble(c.poly([(19, 50), (54, 54), (53, 63), (20, 59)], 0.6), 0.4), rgb('#2a1a34'), 1)
    c.form(c.line([(50, 20), (55, 50), (51, 90)], 7, True), GOLD, 4, 1.1, ink=1.2)
    c.form(c.line([(20, 46), (38, 48), (55, 49)], 5, True), GOLD, 3, 1.1, ink=1.0)
    for y in (70, 79):
        c.stroke([(27, y), (40, y + 1)], '#4a4a62', 2.4, a=0.85)


def arrow(c, deg, at, s, flame=False):
    t = lambda p: turned(p, deg, (50, 50), s, at)
    c.form(c.line(t([(50, 10), (50, 76)]), 5.5 * s), WOOD, 3, 1.1, ink=1.3)
    for q in (-1, 1):
        c.form(c.poly(t([(50, 30), (50 + q * 13, 16), (50 + q * 13, 2), (50, 12)]), 0.5), OURS, 4, 1, ink=1.2)
    c.form(c.poly(t([(36, 68), (50, 98), (64, 68), (50, 74)]), 0.5), '#b8c0d0', 6, 1.2, ink=1.4)


def volley(c):
    arrow(c, 24, (16, -14), 0.82)
    arrow(c, 24, (-20, -4), 0.82)
    arrow(c, 24, (6, 15), 0.82)


def barrage(c): # a shell and its fire
    f = lambda k, m: turned([(64, 52), (40, 22), (14, 2), (24, 24), (4, 22), (20, 42), (4, 52), (34, 66), (52, 76)], 0, (52, 54), k, m)
    c.form(c.blob(f(1, (0, 0))), '#f08a2c', 12, 0.9, tones=('#8c2430', '#cc4426', '#ffd24e'), rough=1.6)
    c.lay(c.wobble(c.blob(f(0.62, (4, 4))), 1), rgb('#ffe07a'), 0.95)
    c.form(c.blob([(50, 44), (64, 42), (82, 60), (96, 92), (66, 82), (48, 66)]), '#6a7088', 11, 1.15, shine=0.9)
    c.form(c.line([(45, 64), (53, 52), (65, 42)], 8, True), GOLD, 4, 1.1, ink=1.2)


def reveal(c):
    for i in range(7):
        a = 180 + i * 30
        c.form(c.line([(50 + math.cos(math.radians(a)) * 36, 56 + math.sin(math.radians(a)) * 36), (50 + math.cos(math.radians(a)) * 48, 56 + math.sin(math.radians(a)) * 48)], 7, False, 4), '#f2c04a', 3, 1, ink=1.2)
    c.form(c.blob([(4, 60), (24, 42), (50, 33), (76, 42), (96, 60), (76, 78), (50, 86), (24, 78)]), '#f2e6c8', 11, 0.9)
    c.form(c.disc(50, 59, 19), '#3a8ec8', 13, 1, ink=1.3)
    c.lay(c.disc(50, 59, 9), rgb('#201430'), 1)
    c.lay(c.disc(43, 52, 5), rgb('#ffffff'), 1)


def hire(c): # coins
    for x, y in ((28, 84), (30, 70), (27, 56), (68, 86), (70, 73)):
        c.form(c.disc(x, y, 23, 12), GOLD, 7, 1.1)
    c.form(c.disc(58, 34, 28), '#eab43e', 9, 1.1, shine=0.9)
    c.lay(c.disc(58, 34, 19), rgb('#c98a2a'), 0.55)
    c.form(c.poly(star(58, 34, 15, 4, 0.42), 0.8), '#ffe08a', 5, 1, ink=0.8)


def bell(c):
    c.form(c.disc(50, 90, 8), '#8a5226', 6, 1.1)
    c.form(c.blob([(50, 12), (66, 20), (73, 44), (78, 66), (92, 80), (50, 87), (8, 80), (22, 66), (27, 44), (34, 20)]), GOLD, 17, 1.15, shine=0.9)
    c.stroke([(21, 70), (50, 76), (79, 70)], '#8a5226', 3, a=0.7)
    c.form(c.disc(50, 10, 8) * (1 - c.disc(50, 10, 3.4)), GOLD, 4, 1.1)


def lays(c): # an egg in a nest
    c.form(c.blob([(50, 6), (68, 22), (78, 48), (72, 74), (50, 84), (28, 74), (22, 48), (32, 22)]), '#e8d4a4', 20, 1.05)
    for x, y, r in ((40, 32, 5), (60, 44, 6.5), (42, 56, 4), (56, 22, 3.4)):
        c.lay(c.wobble(c.disc(x, y, r), 0.8, 3), rgb('#a8603e'), 0.85)
    for i, (y, a) in enumerate(((76, 8), (84, 4), (92, 12))):
        c.form(c.line([(a + 4, y - 8), (50, y + 1), (96 - a, y - 8)], 9, True), WOOD, 5, 1, grain=1, seed=i)


def sun(c):
    c.form(c.poly(star(50, 50, 48, 9, 0.62), 1), '#f0a02c', 8, 1.0)
    c.form(c.disc(50, 50, 25), '#ffd65a', 17, 1)


def grove(c):
    for d, s in ((-50, 1), (50, 2), (0, 3)):
        c.form(c.blob(turned([(50, 4), (64, 26), (66, 52), (50, 78), (34, 52), (36, 26)], d, (50, 82), 0.82 if d else 1.0)), LEAF, 11, 1.1, seed=s)
        c.stroke(turned([(50, 16), (50, 74)], d, (50, 82), 0.82 if d else 1.0), '#3c6a34', 2.4, a=0.8)
    c.form(c.blob([(28, 88), (50, 80), (72, 88), (50, 97)]), WOOD, 6, 1)


def load(c, up=False):
    c.form(c.blob([(8, 58), (28, 62), (50, 63), (72, 62), (92, 58), (86, 86), (50, 95), (14, 86)]), WOOD, 12, 1.1, grain=1.2)
    c.form(c.line([(8, 60), (50, 66), (92, 60)], 8, True), GOLD, 4, 1.1)
    p = [(50, 62), (24, 34), (40, 34), (40, 6), (60, 6), (60, 34), (76, 34)]
    c.form(c.poly([(x, 64 - y) for x, y in p] if up else p, 1), LEAF if not up else '#e8a83c', 8, 1.1)


def unload(c):
    load(c, True)


def helm_marshal(c): # the one who commands
    army(c)


def menu(c): # a bound book
    c.form(c.poly([(14, 14), (84, 10), (90, 84), (18, 92)], 2), '#8a3c34', 9, 1)
    c.form(c.poly([(24, 84), (88, 78), (89, 88), (22, 95)], 1), BONE, 4, 0.8, ink=1.2)
    c.form(c.poly([(14, 14), (28, 13), (33, 88), (18, 92)], 1), '#6a2c30', 5, 1, ink=1.2)
    c.form(c.poly(star(58, 46, 18, 4, 0.42), 1), GOLD, 6, 1.1, ink=1.2)


ALL = [move, stop, hold, shield, attack, patrol, rally, cancel, building, building_late, pump_runs, two_at_once, rampart, scrap, dig, ore, oil, copper, supply, time, energy, stim, siege, mend,
       deadeye, blackout, nuke, cloak, army, volley, barrage, reveal, hire, bell, lays, sun, grove, load, unload, menu]


def one(job):
    f, out = job
    small = {'watch': 0.9, 'yamato': 0.9, 'fuel': 0.95, 'barbs': 0.95}.get(f.__name__, 1.0) # those that reach over the right or lower edge
    two = []
    for own in ('#000000', '#9e9e9e'):
        paint.OWN[0] = own
        c = Canvas(SIZE, unit=SIZE / 100 * small, seed=sum(map(ord, f.__name__)))
        f(c)
        two.append(c.done())
    base, cloth = apart(*two)
    save(base, '%s/%s.webp' % (out, f.__name__))
    if cloth:
        save(cloth, '%s/dye/%s.webp' % (out, f.__name__))


def apart(black, grey):
    """As apart() in faces.gd: the picture without the cloth, and the cloth in white."""
    b, g = np.array(black) / 255, np.array(grey) / 255
    p = np.clip((g - b)[..., :3] / (0x9e / 255), 0, None)
    a = np.clip(p.max(2), 0, 1) * (b[..., 3] > 0.02)
    a[a < 0.03] = 0
    if (a > 0).sum() < 20:
        return black, None
    a = a[..., None]
    rest = np.dstack([np.clip(b[..., :3] / np.maximum(0.02, 1 - a), 0, 1), b[..., 3:]])
    cloth = np.dstack([np.where(a > 0, p / np.maximum(a, 1e-6), 1), a * b[..., 3:]])
    return [Image.fromarray((np.clip(q, 0, 1) * 255 + 0.5).astype('uint8'), 'RGBA') for q in (rest, cloth)]


if __name__ == '__main__':
    sys.modules['icons'] = sys.modules['__main__']
    from icons_more import MORE
    ALL += MORE
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '../../art/hud/icons')
    os.makedirs(out + '/dye', exist_ok=True)
    only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
    with ProcessPoolExecutor() as p:
        list(p.map(one, [(f, out) for f in ALL if not only or f.__name__ in only]))
