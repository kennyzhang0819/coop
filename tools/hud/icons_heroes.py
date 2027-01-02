"""The icons of Last Stand: what each hero does by himself and his four skills, each hero in his own colours, and the gates and the keep. Run by icons.py."""
import math
from icons import *  # noqa: F401,F403
from icons_more import flame

# black, red and ember; ivory and teal; black green and acid
COAL, GORE, EMBER = '#3a2a34', '#c8202a', '#ff8a5c'
GORY = ('#4a0a16', '#c8202a', '#ff8a5c')
COALS = ('#140c14', '#3a2832', '#8a5a5c')
IVORY, TEAL = '#ece4cc', '#17b3a4'
TEALS = ('#0a4a4a', '#14a898', '#a8fff0')
MOULD, ACID = '#2c4a26', '#9be31a'
MOULDS = ('#14240f', '#33562a', '#8ac04a')
ACIDS = ('#3a6a10', '#96d81e', '#f2ffa0')


# --- the Long Hunger ---

def maw(c, x, y, r, teeth=14, open_=0.72):
    for i in range(teeth):
        a = i * 360 / teeth
        c.form(c.poly(turned([(x - r * .16, y - r * .84), (x + r * .16, y - r * .84), (x + r * .05, y - r * 1.34)], a, (x, y)), .6), COAL, 4, 1.1, tones=COALS, seed=i)
    c.form(c.disc(x, y, r), COAL, r * .3, 1.1, tones=COALS)
    c.form(c.disc(x, y, r * open_ + 3), GORE, 4, 1, tones=GORY, ink=1)
    c.lay(c.disc(x, y, r * open_ - 2), rgb('#2a040a'))
    for i in range(teeth):
        a = i * 360 / teeth + 9
        c.form(c.blob(turned([(x - r * .13, y - r * open_), (x + r * .15, y - r * open_), (x + r * .16, y - r * .34), (x + r * .02, y - r * .2)], a, (x, y))), GORE, 4, 1.1, tones=GORY, ink=.8, seed=i)
    c.glow(x, y, r * .5, '#ffb070', .95)


def h_maw(c):
    maw(c, 50, 50, 35)


def h_pounce(c): # it lands, and the ground bursts
    c.form(c.poly([(50, 60), (62, 72), (84, 58), (78, 76), (99, 80), (80, 88), (84, 98), (16, 98), (20, 88), (1, 80), (22, 76), (16, 58), (38, 72)], .8), EMBER, 7, 1, tones=GORY)
    c.lay(c.disc(50, 86, 24, 7), rgb('#ffe0a0'), .9)
    for x, h in ((14, 30), (28, 16), (72, 16), (86, 30)):
        c.stroke([(x, h - 14), (x, h + 12)], EMBER, 5, ends=1.5, a=.9)
    for q in (1, -1):
        for o, d in ((26, 84), (38, 72)):
            c.form(c.line([(50 + q * 14, 40), (50 + q * (o + 6), 34), (50 + q * o, d)], 8, True, 1.5), COAL, 4, 1.1, tones=COALS, seed=o + q)
    maw(c, 50, 42, 23, 11)


def h_spew(c): # a burst of it, wide at the end
    for x, y, r, k in ((92, 20, 12, 0), (94, 52, 14, 1), (88, 84, 12, 2), (72, 32, 12, 3), (74, 72, 12, 4), (66, 52, 14, 5), (48, 42, 9, 6), (48, 60, 9, 7)):
        c.form(c.wobble(c.disc(x, y, r), 1.5, 6, k), (GORE, EMBER)[k % 2], r * .7, 1.1, tones=GORY, seed=k)
        c.lay(c.disc(x - r * .3, y - r * .3, r * .22), rgb('#fff0d0'), .9)
    for x, y, r in ((62, 12, 5), (58, 90, 5), (40, 28, 3.5), (78, 52, 4)):
        c.form(c.disc(x, y, r), EMBER, 3, 1, tones=GORY, seed=x)
    maw(c, 24, 52, 19, 10)


def h_swallow(c): # one goes in
    maw(c, 50, 60, 31)
    c.form(c.line([(50, 30), (50, 52)], 15, True), BONE, 6, 1.1)
    c.form(c.disc(50, 20, 12), BONE, 7, 1.1)
    for a in ([(44, 34), (28, 22)], [(56, 34), (72, 22)]):
        c.form(c.line(a, 7, True), BONE, 3, 1.1)
    for x in (46, 54):
        c.lay(c.disc(x, 20, 2.6, 3.4), rgb('#2a0a14'))


def h_famine(c): # all of them, drawn in
    for i in range(7):
        a = i * 360 / 7
        c.form(c.line(turned([(50, 2), (70, 8), (72, 26)], a), 8, True, 2), GORE, 4, 1.1, tones=GORY, seed=i)
        c.form(c.poly(turned([(62, 22), (82, 24), (68, 38)], a), .6), EMBER, 4, 1.1, tones=GORY, seed=i)
    maw(c, 50, 50, 21, 10)


# --- the Regard ---

def eye(c, x, y, r, lid=1.0, iris=.56, ball=IVORY):
    c.form(c.disc(x, y, r), ball, r * .45, 1.1)
    if iris:
        c.form(c.disc(x, y, r * iris), TEAL, r * .2, 1.1, tones=TEALS, ink=1.1)
        c.lay(c.disc(x, y, r * iris * .42, r * iris * .62), rgb('#04181c'))
        c.lay(c.disc(x - r * .2, y - r * .24, r * .11), rgb('#ffffff'))


def h_gaze(c):
    for d in (-60, -36, -12, 12, 36, 60):
        c.form(c.poly(turned([(45, 22), (55, 22), (50, 0)], d, (50, 54)), .6), IVORY, 4, 1.1)
    c.form(c.blob([(2, 54), (22, 30), (50, 20), (78, 30), (98, 54), (78, 78), (50, 88), (22, 78)]), IVORY, 12, 1.1)
    c.form(c.disc(50, 54, 25), TEAL, 9, 1.1, tones=TEALS, ink=1.3)
    c.lay(c.disc(50, 54, 9, 15), rgb('#04181c'))
    c.lay(c.disc(41, 44, 5), rgb('#ffffff'))


def h_beam(c):
    t = lambda p: turned(p, -38, (24, 72))
    c.form(c.poly(t([(24, 60), (118, 52), (118, 92), (24, 84)]), .5), TEAL, 9, 1, tones=TEALS)
    c.lay(c.poly(t([(24, 67), (118, 64), (118, 80), (24, 77)]), .5), rgb('#f2fffa'), .95)
    eye(c, 25, 72, 23, iris=.62)


def h_blink(c): # gone here, there again
    for x, y, r in ((40, 62, 5), (50, 50, 4), (58, 42, 3.4)):
        c.form(c.disc(x, y, r), TEAL, 3, 1, tones=TEALS)
    c.lay(c.disc(25, 74, 21), rgb('#0e5a58'), .55)
    for i in range(8):
        c.stroke(arc(25, 74, 21, i * 45, i * 45 + 26, 6), '#7ffff0', 3.4)
    for i in range(8):
        c.form(c.poly(turned([(65, 8), (73, 8), (69, -8)], i * 45, (69, 32)), .4), '#7ffff0', 3, 1, tones=TEALS, seed=i)
    eye(c, 69, 32, 24)


def h_stare(c): # held by a look
    c.form(c.blob([(4, 30), (28, 12), (50, 8), (72, 12), (96, 30), (74, 44), (50, 48), (26, 44)]), IVORY, 9, 1.1)
    c.form(c.disc(50, 28, 16), TEAL, 7, 1.1, tones=TEALS, ink=1.2)
    c.lay(c.disc(50, 28, 3.6, 12), rgb('#04181c'))
    c.form(c.disc(50, 64, 8), COAL, 5, 1.1, tones=COALS)
    c.form(c.line([(50, 74), (50, 88)], 14, True), COAL, 6, 1.1, tones=COALS)
    for y in (70, 84):
        c.form(c.disc(50, y, 30, 10) * (1 - c.disc(50, y - 1, 24, 6)), TEAL, 3, 1.1, tones=TEALS, ink=1.1, seed=y)


def h_light(c): # a great light from above
    c.form(c.poly([(38, 20), (62, 20), (92, 84), (8, 84)], 1), TEAL, 14, .9, tones=TEALS)
    c.lay(c.poly([(45, 22), (55, 22), (72, 84), (28, 84)], 1), rgb('#eafff8'), .85)
    c.form(c.disc(50, 85, 44, 12), '#b8fff0', 6, 1, tones=TEALS)
    c.lay(c.disc(50, 84, 27, 6), rgb('#ffffff'), .95)
    eye(c, 50, 20, 19)


# --- Underneath ---

def shroom(c, x, y, s, lean=0, cap=ACID, face=False, seed=0):
    t = lambda p: turned([(x + (a - 50) * s, y + (b - 90) * s) for a, b in p], lean, (x, y))
    c.form(c.blob(t([(38, 50), (62, 50), (62, 70), (68, 90), (50, 95), (32, 90), (38, 70)])), '#d8d6a8', 9 * s, 1.1, seed=seed)
    c.form(c.blob(t([(4, 50), (12, 24), (34, 7), (50, 4), (66, 7), (88, 24), (96, 50), (74, 60), (50, 62), (26, 60)])), cap, 17 * s, 1.15, tones=ACIDS if cap == ACID else MOULDS, seed=seed)
    for a, b, r in ((32, 28, 7), (58, 18, 6), (72, 38, 8), (48, 42, 5)):
        q = t([(a, b)])[0]
        c.lay(c.disc(q[0], q[1], r * s, r * s * .85), rgb('#f8ffd0' if cap == ACID else ACID), .95)
    if face:
        for a in (43, 57):
            q = t([(a, 72)])[0]
            c.lay(c.disc(q[0], q[1], 3.4 * s, 5 * s), rgb('#14240f'))


def h_puff(c):
    shroom(c, 52, 96, .86, 0, face=True)
    for x, y, r in ((10, 26, 6), (22, 8, 4.5), (92, 18, 5.5), (6, 56, 4)):
        c.form(c.disc(x, y, r), ACID, 4, 1, tones=ACIDS, seed=x)


def h_cap(c): # thrown
    for a in ((2, 92, 24, 68), (16, 98, 36, 78), (0, 74, 16, 56)):
        c.stroke([(a[0], a[1]), (a[2], a[3])], ACID, 5, ends=1.5)
    t = lambda p: turned(p, 40, (58, 44))
    c.form(c.blob(t([(46, 58), (70, 58), (68, 80), (58, 84), (48, 80)])), '#d8d6a8', 7, 1.1)
    c.form(c.blob(t([(16, 54), (24, 26), (44, 10), (58, 7), (72, 10), (92, 26), (100, 54), (80, 64), (58, 66), (36, 64)])), ACID, 16, 1.15, tones=ACIDS)
    for a, b, r in ((40, 32, 7), (64, 20, 6), (80, 42, 8), (56, 46, 5)):
        q = t([(a, b)])[0]
        c.lay(c.disc(q[0], q[1], r), rgb('#f8ffd0'), .95)


def h_roots(c): # up out of the ground, round whoever stands there
    c.form(c.disc(50, 84, 46, 13), '#3a2c20', 6, .9)
    for i, p in enumerate(([(14, 88), (4, 56), (18, 30), (40, 24)], [(86, 88), (97, 56), (82, 28), (58, 20)], [(34, 92), (28, 66), (40, 48), (60, 46)], [(68, 92), (74, 70), (62, 60), (44, 64)])):
        c.form(c.line(p, 13, True, 3), MOULD, 6, 1.2, tones=MOULDS, seed=i)
        c.form(c.disc(*p[-1], 5.5), ACID, 3, 1, tones=ACIDS, seed=i)
    for x, y, d in ((6, 50, -60), (93, 48, 60), (82, 76, 70), (20, 70, -70)):
        c.form(c.poly(turned([(x - 4, y), (x + 4, y), (x, y - 13)], d, (x, y)), .4), ACID, 3, 1, tones=ACIDS, seed=x)


def h_ring(c): # a ring of them, and it heals who stands inside
    c.lay(c.disc(50, 60, 34, 21), rgb('#3f7a1c'), .8)
    c.glow(50, 58, 30, '#e4ff7a', .9)
    for i in (5, 6, 7, 4, 0, 3, 1, 2):
        a = math.radians(i * 45 + 22)
        shroom(c, 50 + math.cos(a) * 39, 68 + math.sin(a) * 25, .30, 0, ACID if i % 2 else MOULD, seed=i)
    c.form(c.poly([(44, 42), (56, 42), (56, 52), (66, 52), (66, 64), (56, 64), (56, 74), (44, 74), (44, 64), (34, 64), (34, 52), (44, 52)], 1), '#f8ffd0', 4, 1.1, tones=ACIDS)


def h_fruit(c): # everywhere at once
    for x, y, s, l, k in ((18, 56, .42, -14, MOULD), (82, 56, .42, 14, MOULD), (50, 50, .50, 0, MOULD), (30, 78, .50, -8, ACID), (72, 78, .50, 8, ACID), (50, 99, .60, 0, ACID), (12, 98, .36, -10, ACID), (89, 98, .36, 10, ACID)):
        shroom(c, x, y, s, l, k, seed=x)


# --- the fortress ---

STONE, DARKER = '#a49cae', '#6e6680'


def gate_(c, broken):
    for x in (4, 72):
        c.form(c.box(x, 18 if not broken or x == 4 else 40, 24, 78 if not broken or x == 4 else 56, 2), STONE, 9, 1.1, seed=x)
        if not broken or x == 4:
            for i in range(3):
                c.form(c.box(x - 1 + i * 9.5, 8, 7, 13, 1), STONE, 3, 1.1, ink=1.2, seed=i)
    if not broken:
        c.form(c.poly(arc(50, 50, 24, 180, 360) + [(74, 96), (26, 96)], 1), WOOD, 8, 1.1)
        for x in (38, 50, 62):
            c.stroke([(x, 34), (x, 94)], '#5a3422', 2.6)
        for y in (52, 76):
            c.form(c.line([(28, y), (72, y)], 6), STEEL, 3, 1.1, ink=1.1)
        return
    c.lay(c.poly([(28, 44), (72, 52), (72, 94), (28, 94)], 2), rgb('#2a1a1c'), .9)
    c.form(c.poly([(28, 40), (46, 52), (40, 66), (48, 80), (38, 96), (28, 96)], .6), WOOD, 5, 1.1)
    c.form(c.poly(turned([(46, 70), (84, 74), (80, 86), (56, 84), (46, 92)], 16, (64, 80)), .6), WOOD, 5, 1.1)
    for x, y, r in ((50, 93, 9), (66, 95, 7), (84, 34, 6), (92, 92, 8)):
        c.form(c.wobble(c.disc(x, y, r), 1.3, 5, x), DARKER, 4, 1.1, seed=x)


def gate(c):
    gate_(c, False)


def gate_broken(c):
    gate_(c, True)


def tower_(c, x, y, w, h, roof):
    c.form(c.box(x - w / 2, y, w, h, 1.5), STONE, w * .35, 1.1, seed=int(x))
    c.form(c.poly([(x - w * .68, y + 2), (x, y - roof), (x + w * .68, y + 2)], .8), RED, 7, 1.1, seed=int(x))
    c.lay(c.box(x - w * .12, y + h * .2, w * .24, h * .22, 1), rgb('#ffe08a'))


def keep(c):
    tower_(c, 50, 36, 34, 58, 32)
    tower_(c, 19, 56, 24, 38, 22)
    tower_(c, 81, 56, 24, 38, 22)
    c.form(c.poly(arc(50, 80, 10, 180, 360) + [(60, 96), (40, 96)], 1), WOOD, 5, 1.1)
    c.form(c.box(4, 90, 30, 8, 1), DARKER, 4, 1)
    c.form(c.box(66, 90, 30, 8, 1), DARKER, 4, 1)


def keep_broken(c):
    c.form(c.poly([(33, 94), (33, 50), (40, 56), (46, 44), (54, 58), (60, 50), (67, 62), (67, 94)], .6), STONE, 9, 1.1)
    c.form(c.poly([(6, 94), (6, 70), (14, 76), (22, 66), (31, 78), (31, 94)], .6), STONE, 7, 1.1, seed=3)
    c.form(c.poly([(69, 94), (70, 80), (80, 84), (92, 74), (94, 94)], .6), STONE, 7, 1.1, seed=4)
    flame(c, .50, (-2, -24))
    flame(c, .28, (-30, 2))
    for x, y, r in ((42, 94, 8), (60, 95, 7), (20, 95, 6), (84, 95, 7)):
        c.form(c.wobble(c.disc(x, y, r), 1.3, 5, x), DARKER, 4, 1.1, seed=x)


HEROES = [h_maw, h_pounce, h_spew, h_swallow, h_famine, h_gaze, h_beam, h_blink, h_stare, h_light, h_puff, h_cap, h_roots, h_ring, h_fruit, gate, gate_broken, keep, keep_broken]
