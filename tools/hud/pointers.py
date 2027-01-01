"""python3 tools/hud/pointers.py: the mouse pointers, art/hud/pointers/<state>.webp, named as in view/pointer.gd. Arrows point with (8, 6) of 100, aims with
their middle."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from paint import Canvas, save
from icons import turned, star

OUT = os.path.join(os.path.dirname(__file__), '../../art/hud/pointers')
GOLD, RED, GREEN, AMBER, VIOLET, GREY = '#f0b440', '#e04434', '#62b83c', '#46c8b4', '#a874ee', '#9a98ac'


def arrow(c, col):
    c.shadow(c.poly([(8, 6), (86, 50), (52, 58), (34, 92)], 1), .5, (3, 5), 2.5)
    c.form(c.poly([(8, 6), (86, 50), (52, 58), (34, 92)], 1.2), col, 13, 1.2, ink=4.2, shine=.9)
    c.stroke([(17, 17), (29, 66)], '#fff6d8', 4.5, a=.75, ends=2)


def blades(c, col, far, ink=3.2):
    for d in (0, 90, 180, 270):
        c.form(c.poly(turned([(40, 4 + far), (50, 1 + far), (60, 4 + far), (50, 35 + far)], d), .8), col, 7, 1.2, ink=ink, shine=.9)


def ring(c, col, r=36, w=8):
    c.form(c.disc(50, 50, r) * (1 - c.disc(50, 50, r - w)), col, 4, 1.2, ink=2.6)


def aim_red(c):
    ring(c, RED, 34, 7)
    blades(c, RED, 0)
    c.form(c.disc(50, 50, 4.5), RED, 3, 1, ink=2.4)


def aim_hit(c): # the blades have closed on somebody
    ring(c, RED, 38, 8)
    blades(c, '#ffb43e', 9)
    c.form(c.disc(50, 50, 9), '#ffe27a', 6, 1, ink=3)


def aim_green(c):
    ring(c, GREEN, 36, 8)
    for d in (45, 135, 225, 315):
        c.form(c.blob(turned([(50, 2), (59, 14), (50, 26), (41, 14)], d)), GREEN, 6, 1.1, ink=2.8)
    c.form(c.disc(50, 50, 5), GREEN, 3, 1, ink=2.4)


def aim_cast(c):
    s = c.poly(star(50, 50, 48, 4, .46), 1) * (1 - c.poly(star(50, 50, 29, 4, .50), 1))
    c.form(s, VIOLET, 6, 1.2, ink=3, shine=.9)
    c.form(c.disc(50, 50, 5.5), '#f0deff', 3, 1, ink=2.4)


def aim_dim(c): # cannot be
    ring(c, GREY, 38, 10)
    c.form(c.line([(25, 25), (75, 75)], 10), GREY, 5, 1.1, ink=2.8)


ALL = {'arrow': lambda c: arrow(c, GOLD), 'arrow_red': lambda c: arrow(c, RED), 'arrow_green': lambda c: arrow(c, GREEN), 'arrow_gold': lambda c: arrow(c, AMBER),
       'aim_red': aim_red, 'aim_hit': aim_hit, 'aim_green': aim_green, 'aim_cast': aim_cast, 'aim_dim': aim_dim}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, f in ALL.items():
        c = Canvas(128, seed=5)
        f(c)
        save(c.done(), '%s/%s.webp' % (OUT, name), 92)
