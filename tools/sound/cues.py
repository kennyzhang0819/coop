"""How each sound is made. A function a sound: (rng, v) gives samples, `v` counts its versions.
CUES: name -> (function, versions, loudness in dB of its loudest tenth of a second).
Low and short rather than bright: between 2.5 and 7 kHz the ear tires first (tools/sound/build.py holds them to it)."""
import numpy as np

from synth import *  # noqa: F403


def r(rng, a, b):
    return rng.uniform(a, b)


# --- the page and the tree ---

def ui_tick(g, v):
    return lay(0.07, (0, wood(g, 0.07, 520 * r(g, 0.97, 1.03), 0.05), 0.8), (0, noise(g, 0.012, 600, 2600) * env(0.012, 0.001, 0.01), 0.4))


def ui_take(g, v):
    return lay(0.16, (0, wood(g, 0.12, 300, 0.08), 0.7), (0.03, sine(0.13, curve(0.13, (0, 392), (1, 523))) * env(0.13, 0.02, 0.11), 0.35))


def ui_no(g, v):
    return lay(0.22, (0, wood(g, 0.1, 170, 0.09), 1), (0.085, wood(g, 0.12, 138, 0.11), 1))


def ui_buy(g, v):
    """A seed falls into place, and something opens."""
    x = lay(1.1, (0, wood(g, 0.2, 150, 0.16), 1.1), (0, thump(0.3, 120, 60, 0.2), 0.6), (0.05, glass(g, 0.9, 392, 0.8, 4), 0.35), (0.13, glass(g, 0.9, 587, 0.8, 3), 0.32), (0.21, glass(g, 0.85, 784, 0.7, 3), 0.22))
    return room(g, x, 0.7, 0.3, 2200)


def ui_ready(g, v):
    return lay(0.45, (0, glass(g, 0.45, 523, 0.38, 2), 0.5), (0.07, glass(g, 0.38, 784, 0.32, 2), 0.3))


def grew(g, v):
    x = lay(1.6, *[(i * 0.09, glass(g, 1.2, f, 1.1, 3), 0.4 - i * 0.04) for i, f in enumerate([262, 392, 523, 659])], (0, noise(g, 1.4, 200, 1800, -3) * swell(1.4, 0.3), 0.35))
    return room(g, x, 0.9, 0.35, 2400)


# --- weapons ---

def bow(g, v):
    f = r(g, 150, 185)
    x = lay(0.28, (0, modes(0.25, [(f, 1, 1), (f * 2.02, 0.5, 0.7), (f * 3.1, 0.22, 0.4)], 0.13), 0.8), (0, noise(g, 0.03, 500, 2800) * env(0.03, 0.001, 0.025), 0.9),
            (0.015, sweep(noise(g, 0.2, 400, 4000), [700, 400], [2600, 1100], 8) * env(0.2, 0.02, 0.17), 0.5))
    return x


def arrow_hit(g, v):
    return lay(0.16, (0, wood(g, 0.15, r(g, 210, 290), 0.08), 0.9), (0, noise(g, 0.04, 200, 2000) * env(0.04, 0.001, 0.035), 1.0))


def gun(g, v):
    """A heavy bolt thrown by powder: a dull crack and its body."""
    x = lay(0.3, (0, noise(g, 0.07, 150, 2600, -3) * env(0.07, 0.0008, 0.06), 2.2), (0, thump(0.2, r(g, 190, 230), 70, 0.14, 0.02), 1.0), (0.01, noise(g, 0.26, 120, 1100, -4) * env(0.26, 0.004, 0.24), 0.7))
    return room(g, soft(x, 1.6), 0.45, 0.2, 1700)


def mortar(g, v):
    x = lay(0.6, (0, thump(0.5, r(g, 130, 150), 48, 0.34, 0.045), 1.5), (0, noise(g, 0.2, 80, 900, -3) * env(0.2, 0.002, 0.17), 1.4), (0.01, modes(0.45, [(r(g, 205, 225), 0.5, 1), (372, 0.2, 0.6)], 0.3), 0.5))
    return room(g, soft(x, 1.5), 0.7, 0.25, 1400)


def _boom(g, s, low, rubble, air):
    x = lay(s, (0, thump(s * 0.8, low * 3.4, low, s * 0.55, 0.06), 1.6), (0, noise(g, s, 40, 2400, -4) * env(s, 0.002, s * 0.28), 2.0),
            (0.02, sweep(noise(g, s * 0.95, 40, 3000, -3), [150, 40], [1900, 260], 14) * env(s * 0.95, 0.01, s * 0.8), air), (0.05, grains(g, s * 0.8, rubble, 180, 1600, 0.02, 1.8), 0.7))
    return soft(x, 1.8)


def boom_s(g, v):
    return room(g, _boom(g, 0.55, 58, 14, 1.0), 0.5, 0.2, 1500)


def boom_m(g, v):
    return room(g, _boom(g, 0.95, 46, 30, 1.2), 0.8, 0.25, 1300)


def boom_l(g, v):
    return room(g, _boom(g, 1.6, 36, 60, 1.5), 1.3, 0.3, 1100)


def claw(g, v):
    x = noise(g, 0.16, 300, 4000, -3)
    return lay(0.18, *[(i * r(g, 0.012, 0.02), x[:n_of(0.1)] * env(0.1, 0.006, 0.07), 0.6) for i in range(3)], (0.03, bubbles(g, 0.13, 5, 220, 700, 0.03), 0.7))


def blade(g, v):
    return lay(0.26, (0, sweep(noise(g, 0.11, 400, 3600), [500, 900], [1600, 2400], 6) * swell(0.11, 0.55), 0.7), (0.045, metal(g, 0.2, r(g, 520, 680), 0.13, 0.65), 0.35), (0.045, noise(g, 0.05, 150, 1700) * env(0.05, 0.001, 0.045), 1.2))


def heavy(g, v):
    """The fist of something large."""
    return room(g, soft(lay(0.5, (0, sweep(noise(g, 0.14, 100, 1400), [120, 260], [500, 1100], 6) * swell(0.14, 0.75), 0.6), (0.1, thump(0.36, 130, 47, 0.26), 1.5),
                            (0.1, noise(g, 0.16, 80, 1500, -3) * env(0.16, 0.002, 0.13), 1.5), (0.12, grains(g, 0.3, 10, 200, 1300, 0.018, 2), 0.6)), 1.6), 0.4, 0.18, 1400)


def spit(g, v):
    f = r(g, 240, 330)
    return lay(0.24, (0, sine(0.12, curve(0.12, (0, f), (0.4, f * 1.9), (1, f * 0.8))) * env(0.12, 0.01, 0.1), 0.6), (0, noise(g, 0.16, 400, 2600, -3) * env(0.16, 0.012, 0.12), 0.7), (0.02, bubbles(g, 0.18, 6, 300, 1000, 0.03), 0.6))


def splat(g, v):
    return lay(0.34, (0, noise(g, 0.12, 120, 2000, -4) * env(0.12, 0.001, 0.1), 1.6), (0, thump(0.16, 150, 70, 0.11), 0.7), (0.02, bubbles(g, 0.3, 12, 200, 850, 0.045), 0.8))


def spine(g, v):
    return lay(0.2, (0, noise(g, 0.03, 700, 3200) * env(0.03, 0.001, 0.025), 0.8), (0, wood(g, 0.18, r(g, 330, 420), 0.07), 0.6), (0.01, sweep(noise(g, 0.14, 500, 3500), [900, 500], [2800, 1300], 6) * env(0.14, 0.01, 0.12), 0.5))


def slug(g, v):
    return lay(0.36, (0, thump(0.25, 170, 62, 0.18), 1.1), (0, wood(g, 0.3, r(g, 110, 130), 0.2), 0.8), (0, noise(g, 0.1, 150, 1600, -3) * env(0.1, 0.001, 0.08), 1.0))


def ray(g, v):
    """A short look of light; often repeated, so it is soft."""
    f = [330, 349, 311][v % 3]
    return lay(0.34, (0, sine(0.32, curve(0.32, (0, f * 2.01), (1, f * 1.96))) * env(0.32, 0.012, 0.25), 0.4), (0, sine(0.32, f) * env(0.32, 0.008, 0.28), 0.5), (0, noise(g, 0.2, 800, 3200, -4) * env(0.2, 0.01, 0.15), 0.25))


def flame(g, v):
    return lay(0.6, (0, sweep(noise(g, 0.58, 60, 3000, -4), [90, 140, 70], [700, 1600, 500], 10) * env(0.58, 0.05, 0.5), 1.6), (0.05, grains(g, 0.45, 18, 300, 1700, 0.01), 0.35))


def puff(g, v):
    return lay(0.22, (0, noise(g, 0.2, 200, 1500, -4) * env(0.2, 0.01, 0.16), 1.1), (0, sine(0.1, curve(0.1, (0, 180), (1, 290))) * env(0.1, 0.005, 0.08), 0.6))


def magic(g, v):
    f = [220, 247][v % 2]
    return room(g, lay(0.5, (0, sine(0.4, curve(0.4, (0, f * 1.5), (1, f))) * env(0.4, 0.01, 0.33), 0.7), (0, sine(0.4, curve(0.4, (0, f * 2.26), (1, f * 1.5))) * env(0.4, 0.01, 0.25), 0.4), (0, noise(g, 0.3, 150, 1500, -3) * env(0.3, 0.01, 0.25), 0.7)), 0.5, 0.25, 1800)


# --- the Long Hunger: wet, low, heavy ---

def _wet(g, s, much=14, low=90, high=480):
    return bubbles(g, s, much, low, high, 0.07)


def h_step(g, v):
    return lay(0.42, (0, thump(0.3, r(g, 88, 104), 40, 0.2, 0.04), 1.3), (0.01, noise(g, 0.12, 60, 700, -4) * env(0.12, 0.003, 0.1), 0.9), (0.05, _wet(g, 0.3, 5), 0.5))


def h_blow(g, v):
    """A bite: the jaws fall shut on something."""
    x = lay(0.55, (0, sweep(noise(g, 0.1, 80, 900), [100, 220], [400, 900], 5) * swell(0.1, 0.8), 0.6), (0.08, thump(0.34, 150, 44, 0.24), 1.6), (0.08, noise(g, 0.14, 100, 1700, -4) * env(0.14, 0.001, 0.12), 1.8),
            (0.085, grains(g, 0.16, 7, 260, 1100, 0.02, 1.5), 0.9), (0.1, _wet(g, 0.42, 12), 0.9))
    return room(g, soft(x, 1.7), 0.3, 0.12, 1200)


def h_pounce(g, v):
    """Breath in, and off the ground."""
    x = lay(0.75, (0, throat(g, 0.4, curve(0.4, (0, 48), (0.5, 76), (1, 55)), "o", 0.9, 1.5, 0.5) * swell(0.4, 0.45), 0.9), (0.16, thump(0.3, 120, 50, 0.2), 1.0), (0.18, sweep(noise(g, 0.5, 60, 2000, -3), [120, 300, 120], [500, 1500, 500], 10) * swell(0.5, 0.35), 0.9))
    return room(g, x, 0.4, 0.15, 1300)


def h_wind(g, v):
    """It draws breath."""
    return lay(0.34, (0, throat(g, 0.3, curve(0.3, (0, r(g, 40, 46)), (1, r(g, 56, 66))), "o", 0.9, 1.7, 0.6) * swell(0.3, 0.7), 0.9), (0, noise(g, 0.3, 80, 700, -4) * swell(0.3, 0.75), 0.7))


def r_wind(g, v):
    return lay(0.32, (0, _tone(0.3, [220, 196, 247][v % 3]) * swell(0.3, 0.75), 0.5), (0, noise(g, 0.3, 400, 1800, -4) * swell(0.3, 0.8), 0.5))


def u_wind(g, v):
    return lay(0.34, (0, _creak(g, 0.3, r(g, 50, 70)), 0.6), (0, noise(g, 0.32, 150, 900, -4) * swell(0.32, 0.7), 0.9))


def cheer(g, v):
    """Men on a wall who are still alive: a low hurrah, more breath than voice."""
    s = 1.6
    parts = [(r(g, 0, 0.25), throat(g, 1.1, curve(1.1, (0, f), (0.3, f * 1.3), (1, f * 1.05)), ["a", "o"][i % 2], 0.25, r(g, 0.95, 1.15), 0.5) * swell(1.1, 0.35), 0.28) for i, f in enumerate(g.uniform(105, 165, 11))]
    return room(g, lay(s, *parts), 0.8, 0.35, 1500)


def h_land(g, v):
    x = lay(1.1, (0, thump(0.8, 140, 34, 0.5, 0.06), 2.0), (0, noise(g, 0.35, 50, 1500, -4) * env(0.35, 0.001, 0.28), 2.0), (0.02, grains(g, 0.8, 30, 160, 1200, 0.025, 2), 0.9), (0.05, _wet(g, 0.7, 20), 0.9))
    return room(g, soft(x, 1.8), 0.9, 0.25, 1100)


def h_spew(g, v):
    """A throat that empties itself over a crowd."""
    s = 1.35
    x = lay(s, (0, thump(0.6, 120, 42, 0.45), 1.5), (0, throat(g, 1.0, curve(1.0, (0, 62), (0.2, 88), (1, 46)), "a", 1.0, 1.6, 0.6) * swell(1.0, 0.25), 0.9), (0.08, sweep(noise(g, 1.15, 100, 2600, -3), [160, 260, 130], [900, 2000, 700], 14) * swell(1.15, 0.25, 1.5), 1.5), (0.1, _wet(g, 1.2, 46, 110, 700), 1.2))
    return room(g, soft(x, 1.3), 0.4, 0.12, 1500)


def h_swallow(g, v):
    """The jaws, a gulp, and it goes down."""
    x = lay(1.15, (0, h_blow(g, v)[:n_of(0.5)], 0.9), (0.3, sine(0.32, curve(0.32, (0, 210), (0.5, 120), (1, 62))) * env(0.32, 0.03, 0.28), 1.3), (0.34, noise(g, 0.3, 90, 700, -4) * swell(0.3, 0.3), 1.0), (0.62, sine(0.3, curve(0.3, (0, 120), (1, 52))) * env(0.3, 0.03, 0.26), 0.9), (0.3, _wet(g, 0.8, 16, 80, 330), 0.9))
    return room(g, x, 0.35, 0.12, 1000)


def h_famine(g, v):
    """A hunger that opens under everything: a roar that draws breath instead of giving it."""
    s = 3.0
    x = lay(s, (0, throat(g, 2.7, curve(2.7, (0, 34), (0.45, 58), (1, 30)), "o", 1.0, 1.9, 0.5) * swell(2.7, 0.45, 1.3), 1.3), (0, sine(2.9, curve(2.9, (0, 52), (0.5, 38), (1, 31))) * swell(2.9, 0.4), 1.1),
            (0, sweep(noise(g, 2.6, 50, 2000, -3), [60, 240, 70], [260, 1400, 300], 18) * swell(2.6, 0.55), 1.1), (0.9, thump(1.0, 110, 33, 0.8), 1.6), (0.9, _wet(g, 1.6, 36), 0.7))
    return room(g, soft(x, 1.4), 1.5, 0.3, 900)


def h_fed(g, v):
    return lay(0.4, (0, sine(0.2, curve(0.2, (0, 150), (1, 72))) * env(0.2, 0.02, 0.17), 1.0), (0, _wet(g, 0.35, 9, 110, 420), 1.0))


def h_fall(g, v):
    x = lay(2.4, (0, throat(g, 1.9, curve(1.9, (0, 82), (0.25, 66), (1, 24)), "o", 1.0, 1.7, 0.6) * swell(1.9, 0.12, 1.2), 1.1), (0.85, thump(1.0, 105, 32, 0.75), 1.9), (0.85, noise(g, 0.6, 50, 900, -4) * env(0.6, 0.003, 0.5), 1.6), (1.0, _wet(g, 1.3, 22, 70, 300), 0.8))
    return room(g, soft(x, 1.3), 1.0, 0.25, 1000)


def h_rise(g, v):
    x = lay(1.9, (0, grains(g, 1.5, 70, 120, 900, 0.03, 0.8), 1.1), (0, noise(g, 1.7, 40, 500, -4) * swell(1.7, 0.6), 1.2), (0.7, throat(g, 1.1, curve(1.1, (0, 38), (0.5, 74), (1, 50)), "a", 0.9, 1.6, 0.5) * swell(1.1, 0.4), 1.1))
    return room(g, soft(x, 1.3), 0.9, 0.22, 1100)


# --- the Regard: glass, air, one pure tone ---

def _tone(s, hz, a=0.06, wob=0.002):
    return sine(s, hz * (1 + wob * sine(s, 5.2))) + 0.25 * sine(s, hz * 2.0) + 0.5 * sine(s, hz * 1.5) * 0.3


def r_shot(g, v):
    f = [392, 440, 349][v % 3]
    return room(g, lay(0.45, (0, glass(g, 0.42, f, 0.32, 3), 0.7), (0, sine(0.18, curve(0.18, (0, f * 1.6), (1, f))) * env(0.18, 0.004, 0.15), 0.35), (0, noise(g, 0.12, 500, 2600, -4) * env(0.12, 0.003, 0.1), 0.4)), 0.4, 0.2, 2200)


def r_beam(g, v):
    """It opens, and a line of light goes through all of them."""
    s = 1.3
    x = lay(s, (0, _tone(1.15, 294) * env(1.15, 0.05, 1.05, 0.15), 0.55), (0, _tone(1.15, 440) * env(1.15, 0.03, 0.8, 0.1), 0.3), (0.03, sweep(noise(g, 1.0, 200, 3200, -3), [300, 700, 300], [1400, 2800, 1100], 12) * env(1.0, 0.02, 0.85), 0.9), (0.03, thump(0.5, 160, 62, 0.35), 0.9), (0.08, glass(g, 1.1, 587, 0.9, 4), 0.25))
    return room(g, x, 0.9, 0.3, 2400)


def r_blink(g, v):
    """Air falls into where it was."""
    x = lay(0.75, (0, sweep(noise(g, 0.24, 200, 3600), [300, 1100], [900, 3000], 8) * swell(0.24, 0.92, 3), 0.8), (0.23, thump(0.28, 190, 74, 0.2), 0.8), (0.23, thump(0.5, 130, 44, 0.35), 1.1), (0.24, glass(g, 0.5, 523, 0.42, 4), 0.5), (0.24, noise(g, 0.3, 200, 2000, -3) * env(0.3, 0.002, 0.25), 0.7))
    return room(g, x, 0.6, 0.3, 2400)


def r_stare(g, v):
    """One tone that does not let go."""
    s = 1.7
    x = lay(s, (0, _tone(1.6, 220) * swell(1.6, 0.25, 1.2), 0.6), (0, sine(1.6, 220 * 1.007) * swell(1.6, 0.3), 0.4), (0.1, _tone(1.4, 330) * swell(1.4, 0.4), 0.25), (0, noise(g, 1.6, 300, 1500, -4) * swell(1.6, 0.3), 0.4), (0, thump(0.8, 120, 42, 0.6), 1.6))
    return room(g, x, 0.9, 0.3, 1900)


def r_attention(g, v):
    """A great light from above."""
    s = 3.4
    x = lay(s, *[(d, _tone(3.0, f) * swell(3.0, 0.3, 1.1), a) for d, f, a in [(0, 110, 0.6), (0.06, 165, 0.5), (0.14, 220, 0.4), (0.25, 330, 0.28), (0.4, 440, 0.2), (0.55, 554, 0.12)]],
            (0, sweep(noise(g, 3.2, 60, 3200, -3), [80, 300, 90], [500, 2300, 600], 20) * swell(3.2, 0.3), 1.2), (0.45, thump(1.3, 120, 38, 0.95, 0.08), 1.6), (0.5, glass(g, 2.4, 659, 2.0, 3), 0.22))
    return room(g, soft(x, 1.2), 1.6, 0.35, 2000)


def r_fall(g, v):
    x = lay(2.2, (0, sine(1.5, curve(1.5, (0, 440), (0.3, 392), (1, 110))) * swell(1.5, 0.1), 0.6), (0, sine(1.5, curve(1.5, (0, 660), (1, 148))) * swell(1.5, 0.08), 0.3), (0.75, grains(g, 0.9, 34, 500, 2200, 0.02, 1.8), 0.7), (0.75, thump(0.7, 120, 42, 0.5), 1.3), *[(0.78 + i * 0.07, glass(g, 1.1, f, 0.8, 3), 0.25) for i, f in enumerate([494, 415, 370, 277])])
    return room(g, x, 1.0, 0.3, 2000)


def r_rise(g, v):
    x = lay(2.0, *[(i * 0.16, _tone(1.6, f) * swell(1.6 , 0.45), 0.35) for i, f in enumerate([147, 220, 294, 440])], (0.1, noise(g, 1.7, 250, 2000, -4) * swell(1.7, 0.6), 0.6), (0.95, glass(g, 1.0, 587, 0.9, 3), 0.3))
    return room(g, x, 1.0, 0.3, 2200)


# --- Underneath: pops, breath, wood ---

def _pop(f, s=0.09):
    return sine(s, curve(s, (0, f * 0.7), (0.25, f * 1.25), (1, f * 1.5))) * env(s, 0.004, s * 0.85)


def u_pop(g, v):
    f = r(g, 230, 420)
    return lay(0.16, (0, _pop(f), 1), (0.004, noise(g, 0.06, 300, 1900, -3) * env(0.06, 0.002, 0.05), 0.5), (0.02, _pop(f * 0.62, 0.12), 0.5))


def u_step(g, v):
    return lay(0.2, (0, wood(g, 0.16, r(g, 120, 160), 0.1), 0.6), (0, puff(g, v)[:n_of(0.16)], 0.7), (0.02, _pop(r(g, 140, 190), 0.1), 0.4))


def u_cap(g, v):
    """A cap comes down and gives out everything it held."""
    x = lay(0.95, (0, thump(0.35, 150, 58, 0.25), 1.2), (0, _pop(170, 0.16), 1.0), (0.02, sweep(noise(g, 0.85, 120, 2000, -3), [180, 120], [1500, 420], 10) * env(0.85, 0.012, 0.7), 1.5), *[(0.05 + 0.5 * g.random() ** 2, _pop(r(g, 240, 560)), 0.4) for _ in range(7)])
    return room(g, x, 0.45, 0.18, 1600)


def u_throw(g, v):
    return lay(0.4, (0, _pop(r(g, 130, 160), 0.14), 1), (0.01, sweep(noise(g, 0.36, 200, 2000, -3), [500, 250], [1500, 700], 6) * swell(0.36, 0.25), 0.9))


def u_burst(g, v):
    """A Puff goes, one of many."""
    return lay(0.36, (0, _pop(r(g, 150, 210), 0.14), 1.0), (0, thump(0.2, 140, 66, 0.14), 0.7), (0.01, noise(g, 0.32, 150, 1700, -3) * env(0.32, 0.006, 0.26), 1.1), *[(0.03 + 0.2 * g.random(), _pop(r(g, 300, 600)), 0.3) for _ in range(3)])


def u_roots(g, v):
    """Wood that bends under the earth and closes."""
    s = 1.5
    x = lay(s, (0, noise(g, 1.3, 40, 420, -4) * swell(1.3, 0.25), 1.2), (0, grains(g, 1.0, 40, 130, 800, 0.03, 1.1), 0.8), *[(at, _creak(g, d, f), 0.7) for at, d, f in [(0.03, 0.6, 62), (0.25, 0.75, 84), (0.6, 0.6, 54)]], (0.45, wood(g, 0.35, 105, 0.24), 0.8), (0.8, wood(g, 0.3, 86, 0.22), 0.7))
    return room(g, x, 0.5, 0.18, 1300)


def _creak(g, s, f):
    """Stick and slip: knocks that quicken, in a wooden body."""
    out = np.zeros(n_of(s))
    at = 0.0
    while at < s - 0.03:
        k = at / s
        x = modes(0.03, [(f * 3.1, 1, 1), (f * 7.3, 0.5, 0.6), (f * 12.5, 0.25, 0.4)], 0.025)
        i = int(at * RATE)
        m = min(len(x), len(out) - i)
        out[i:i + m] += x[:m] * np.sin(np.pi * k) * g.uniform(0.7, 1)
        at += 1 / (f * (0.5 + 1.1 * np.sin(np.pi * k))) * g.uniform(0.85, 1.2)
    return out


def u_ring(g, v):
    """Caps one after the other in a ring, and a breath out."""
    x = lay(1.35, *[(i * 0.065, _pop(196 * 2 ** ([0, 2, 4, 7, 9, 12, 14, 16][i] / 12), 0.15), 0.6) for i in range(8)], *[(i * 0.065, wood(g, 0.12, 196 * 2 ** ([0, 2, 4, 7, 9, 12, 14, 16][i] / 12), 0.08), 0.25) for i in range(8)], (0, thump(0.7, 120, 44, 0.5), 1.4), (0.3, noise(g, 1.0, 200, 1500, -4) * swell(1.0, 0.3), 1.0))
    return room(g, x, 0.7, 0.25, 1900)


def u_fruit(g, v):
    """The ground lets go of thirty at once."""
    s = 2.7
    x = lay(s, (0, noise(g, 1.2, 40, 500, -4) * swell(1.2, 0.7), 1.3), (0, _creak(g, 1.0, 58), 0.8), (0.55, thump(1.0, 130, 36, 0.75), 1.8), (0.55, sweep(noise(g, 1.9, 80, 2200, -3), [160, 100], [1700, 380], 14) * env(1.9, 0.02, 1.6), 1.5), *[(0.5 + 1.5 * g.random() ** 1.6, _pop(r(g, 150, 520), 0.11), r(g, 0.3, 0.7)) for _ in range(34)])
    return room(g, soft(x, 1.3), 1.0, 0.25, 1500)


def u_fall(g, v):
    x = lay(1.9, (0, _creak(g, 0.9, 46), 1.0), (0.1, noise(g, 1.3, 120, 1300, -4) * swell(1.3, 0.2), 1.2), (0.7, thump(0.6, 110, 42, 0.45), 1.5), (0.72, grains(g, 0.7, 20, 180, 900, 0.03, 1.5), 0.8), *[(0.8 + 0.7 * g.random(), _pop(r(g, 120, 260), 0.12), 0.35) for _ in range(8)])
    return room(g, x, 0.7, 0.2, 1300)


def u_rise(g, v):
    x = lay(1.7, (0, _creak(g, 1.0, 64), 0.8), (0, noise(g, 1.4, 80, 900, -4) * swell(1.4, 0.7), 1.1), *[(0.3 + i * 0.13, _pop(147 * 2 ** ([0, 3, 7, 10, 12, 15][i] / 12), 0.17), 0.7) for i in range(6)])
    return room(g, x, 0.7, 0.22, 1700)


# --- deaths ---

def die_small(g, v):
    """One of hundreds: bone and wet cloth, over at once."""
    return lay(0.34, (0, noise(g, 0.09, 120, 1400, -4) * env(0.09, 0.002, 0.08), 2.2), (0, thump(0.15, 140, 72, 0.1), 0.9), (0.01, grains(g, 0.1, 5, 280, 1100, 0.016, 1.6), 0.7), (0.02, bubbles(g, 0.24, 6, 140, 520, 0.05), 0.5))


def die_big(g, v):
    x = lay(1.3, (0, throat(g, 0.9, curve(0.9, (0, r(g, 78, 92)), (1, 34)), ["o", "a", "u"][v % 3], 1.0, 1.5, 0.6) * swell(0.9, 0.12, 1.2), 1.1), (0.5, thump(0.6, 110, 38, 0.45), 1.6), (0.5, noise(g, 0.35, 60, 1000, -4) * env(0.35, 0.002, 0.3), 1.5), (0.55, grains(g, 0.5, 16, 160, 900, 0.025, 2), 0.7))
    return room(g, soft(x, 1.3), 0.6, 0.2, 1200)


def die_ally(g, v):
    """Gear and cloth on the ground; nobody cries, there would be too many."""
    return room(g, lay(0.55, (0, thump(0.25, 130, 62, 0.17), 1.1), (0, noise(g, 0.2, 100, 1300, -4) * env(0.2, 0.004, 0.17), 1.3), (0.05, metal(g, 0.4, r(g, 330, 420), 0.24, 0.7), 0.28), (0.13, metal(g, 0.3, r(g, 410, 520), 0.16, 0.75), 0.18)), 0.35, 0.18, 1500)


def die_boss(g, v):
    s = 3.6
    x = lay(s, (0, throat(g, 2.4, curve(2.4, (0, 64), (0.15, 82), (1, 22)), "a", 1.0, 1.9, 0.6) * swell(2.4, 0.15, 1.1), 1.2), (1.5, boom_l(g, v)[:n_of(2.0)], 1.0), (1.5, grains(g, 1.7, 60, 120, 900, 0.035, 1.6), 0.8))
    return room(g, soft(x, 1.3), 1.6, 0.3, 1000)


# --- walls and gates ---

def wall_hit(g, v):
    return lay(0.38, (0, modes(0.3, [(r(g, 145, 170), 1, 1), (292, 0.6, 0.7), (433, 0.35, 0.5)], 0.14), 1.0), (0, noise(g, 0.07, 120, 1700, -3) * env(0.07, 0.001, 0.06), 1.2), (0.02, grains(g, 0.33, 12, 250, 1400, 0.014, 1.8), 0.6))


def gate_hit(g, v):
    return lay(0.5, (0, wood(g, 0.45, r(g, 82, 96), 0.3), 1.3), (0, thump(0.3, 125, 52, 0.2), 1.0), (0.01, metal(g, 0.4, 290, 0.25, 0.75), 0.22), (0, noise(g, 0.08, 100, 1300, -3) * env(0.08, 0.001, 0.07), 1.0))


def crack(g, v):
    """Stone gives: a split, then what runs down."""
    x = lay(1.5, (0, noise(g, 0.05, 250, 3000) * env(0.05, 0.0006, 0.04), 1.7), (0, modes(0.4, [(118, 1, 1), (205, 0.6, 0.6)], 0.22), 1.2), (0.06, noise(g, 0.03, 300, 2600) * env(0.03, 0.0006, 0.025), 1.0), (0.05, grains(g, 1.35, 60, 180, 1500, 0.02, 1.7), 1.1), (0, noise(g, 1.2, 40, 400, -4) * env(1.2, 0.01, 1.0), 0.8))
    return room(g, soft(x, 1.3), 0.8, 0.22, 1300)


def gate_burst(g, v):
    """The bar breaks, the leaves fall in."""
    s = 2.8
    x = lay(s, (0, _creak(g, 0.5, 44), 1.2), (0.38, thump(1.0, 150, 36, 0.7, 0.06), 2.2), (0.38, noise(g, 0.5, 60, 2200, -3) * env(0.5, 0.001, 0.4), 2.2), *[(0.38 + d, wood(g, 0.45, f, 0.3), a) for d, f, a in [(0, 74, 1.4), (0.05, 131, 0.9), (0.14, 97, 0.8), (0.55, 68, 1.2), (0.72, 112, 0.6)]],
            (0.4, grains(g, 1.9, 90, 170, 1600, 0.025, 2.0), 1.1), (0.92, thump(0.7, 100, 38, 0.5), 1.5), (0.95, metal(g, 1.2, 176, 0.9, 0.7), 0.35))
    return room(g, soft(x, 1.6), 1.3, 0.28, 1300)


def house_fall(g, v):
    """A tower or a house comes down."""
    s = 2.3
    x = lay(s, (0, _creak(g, 0.6, 52), 0.7), (0.2, grains(g, 1.9, 120, 110, 1100, 0.035, 1.2), 1.4), (0.2, noise(g, 1.9, 40, 900, -4) * swell(1.9, 0.3), 1.7), *[(0.25 + 1.0 * k ** 1.2, thump(0.5, 110, 40, 0.35), 1.2 - 0.5 * k) for k in [0, 0.35, 0.6, 1.0]])
    return room(g, soft(x, 1.5), 1.1, 0.28, 1100)


def mend(g, v):
    """A hammer on wood and iron."""
    return lay(0.3, (0, wood(g, 0.25, r(g, 205, 250), 0.11), 0.9), (0, metal(g, 0.25, r(g, 560, 640), 0.12, 0.7), 0.3), (0, noise(g, 0.03, 200, 2200) * env(0.03, 0.001, 0.025), 0.7))


def built(g, v):
    return room(g, lay(0.9, (0, wood(g, 0.3, 130, 0.22), 1.0), (0.16, wood(g, 0.3, 98, 0.25), 1.1), (0.16, thump(0.4, 110, 50, 0.3), 1.0), (0.2, glass(g, 0.6, 392, 0.5, 2), 0.2)), 0.5, 0.2, 1600)


# --- bosses and what is told ---

def horn(g, v):
    """Far off, over the hills: they come."""
    s = 3.2
    def blow(d, f):
        h = f * (1 + 0.004 * sine(d, 4.6)) * curve(d, (0, 0.965), (0.08, 1), (1, 0.99))
        return band(saw(d, h, 1500), 60, 850) * curve(d, (0, 0), (0.12, 1), (0.75, 0.9), (1, 0))
    x = lay(s, (0, blow(1.1, 98), 0.9), (0, blow(1.1, 98.7), 0.5), (1.0, blow(2.1, 73.4), 1.1), (1.0, blow(2.1, 110.1), 0.5), (1.0, blow(2.1, 73.9), 0.5))
    return room(g, x, 2.2, 0.6, 1100)


def roar(g, v):
    s = [2.2, 1.7][v % 2]
    f = [(0, 52), (0.2, 84), (0.6, 70), (1, 36)] if v % 2 == 0 else [(0, 70), (0.3, 104), (1, 44)]
    x = lay(s, (0, throat(g, s, curve(s, *f), "a", 1.0, 1.8, 0.5) * swell(s, 0.22, 1.1), 1.2), (0, throat(g, s, curve(s, *[(a, b * 0.51) for a, b in f]), "o", 1.0, 2.2, 0.4) * swell(s, 0.25), 0.8), (0, noise(g, s, 80, 1500, -4) * swell(s, 0.25), 0.7))
    return room(g, soft(x, 1.5), 1.6, 0.35, 1100)


def warn(g, v):
    """It lifts its arm: something gathers, low, for as long as one has to step aside."""
    s = 1.3
    return lay(s, (0, sine(s, curve(s, (0, 44), (1, 92))) * curve(s, (0, 0), (0.85, 1), (1, 0)), 0.9), (0, band(saw(s, curve(s, (0, 44), (1, 92)), 900), 60, 420) * curve(s, (0, 0), (0.9, 1), (1, 0)), 0.5), (0, sweep(noise(g, s, 60, 1600, -3), [70, 200], [250, 1200], 10) * curve(s, (0, 0), (0.92, 1), (1, 0)) ** 2, 0.8))


def slam(g, v):
    x = lay(1.5, (0, thump(1.1, 135, 31, 0.8, 0.07), 2.2), (0, noise(g, 0.5, 40, 1400, -4) * env(0.5, 0.001, 0.4), 2.1), (0.03, grains(g, 1.3, 50, 120, 1100, 0.03, 2), 1.0))
    return room(g, soft(x, 1.8), 1.1, 0.25, 1000)


def elite(g, v):
    """A drum and a low horn: somebody of theirs who counts."""
    return room(g, lay(1.3, (0, thump(0.5, 120, 54, 0.35), 1.3), (0.2, thump(0.5, 120, 54, 0.35), 1.4), (0.2, band(saw(1.0, 82.4, 1200), 60, 600) * swell(1.0, 0.2), 0.7), (0.2, band(saw(1.0, 87.3, 1200), 60, 600) * swell(1.0, 0.25), 0.35)), 1.1, 0.35, 1100)


def wave(g, v):
    return room(g, lay(1.6, *[(at, thump(0.45, 118, 56, 0.32), a) for at, a in [(0, 0.9), (0.26, 0.7), (0.52, 1.1), (0.9, 1.2)]], *[(at, noise(g, 0.1, 100, 900, -3) * env(0.1, 0.002, 0.08), 0.6 * a) for at, a in [(0, 0.9), (0.26, 0.7), (0.52, 1.1), (0.9, 1.2)]]), 1.3, 0.4, 1000)


def bell_lost(g, v):
    """A ring is lost: the bell, twice, and slowly."""
    x = lay(6.0, (0, bell(196, 5.5, 5.0), 0.9), (1.9, bell(196, 4.0, 4.5), 0.75), (0, thump(0.3, 200, 90, 0.2), 0.5), (1.9, thump(0.3, 200, 90, 0.2), 0.4))
    return echo_out(room(g, x, 1.8, 0.3, 1500), 1.5)


def bell_one(g, v):
    return echo_out(room(g, bell(262, 3.4, 3.2) * 0.9, 1.2, 0.25, 1700), 1.0)


def _brass(s, f, a=0.1):
    return band(saw(s, f * (1 + 0.003 * sine(s, 5)), 2600), 70, 1300) * curve(s, (0, 0), (a, 1), (0.7, 0.85), (1, 0))


def won(g, v):
    """A day breaks over what still stands."""
    s = 7.0
    parts = []
    for at, d, notes in [(0, 1.1, [147, 220, 294]), (1.0, 1.1, [196, 247, 392]), (2.0, 4.6, [147, 220, 294, 370, 440])]:
        for i, f in enumerate(notes):
            parts += [(at, _brass(d, f), 0.34 / (1 + i * 0.25)), (at, _brass(d, f * 1.004), 0.2 / (1 + i * 0.25))]
    parts += [(2.0, bell(294, 4.5, 4.0), 0.45), (0, thump(0.6, 110, 49, 0.45), 0.8), (1.0, thump(0.6, 110, 49, 0.45), 0.8), (2.0, thump(1.0, 110, 37, 0.8), 1.3), (2.0, noise(g, 3.0, 100, 2200, -4) * swell(3.0, 0.15), 0.4)]
    return echo_out(room(g, lay(s, *parts), 1.8, 0.35, 2000), 1.6)


def lost(g, v):
    """What stood is still."""
    s = 7.5
    parts = []
    for at, d, notes in [(0, 1.9, [147, 175, 220]), (1.7, 1.9, [131, 156, 196]), (3.4, 3.9, [110, 147, 175])]:
        for i, f in enumerate(notes):
            parts += [(at, _brass(d, f, 0.25), 0.3 / (1 + i * 0.2)), (at, _brass(d, f * 0.996, 0.3), 0.2)]
    parts += [(3.4, bell(147, 4.0, 4.0), 0.6), (3.4, thump(1.2, 90, 33, 0.9), 1.2)]
    return echo_out(room(g, lay(s, *parts), 2.2, 0.4, 1300), 2.0)


def low_health(g, v):
    """His heart, when there is little left of him."""
    return lay(0.75, (0, thump(0.3, 76, 46, 0.2, 0.05), 1.2), (0.24, thump(0.3, 70, 42, 0.22, 0.05), 0.9), (0, noise(g, 0.1, 60, 420, -4) * env(0.1, 0.004, 0.08), 0.5))


# --- the rest of what units do ---

def blink(g, v):
    return room(g, lay(0.5, (0, sweep(noise(g, 0.16, 200, 3000), [300, 900], [900, 2500], 6) * swell(0.16, 0.9, 2), 0.7), (0.15, thump(0.2, 170, 80, 0.14), 0.7), (0.15, noise(g, 0.25, 150, 1600, -3) * env(0.25, 0.002, 0.2), 0.8)), 0.35, 0.2, 2000)


def heal(g, v):
    return room(g, lay(0.9, (0, _tone(0.8, 330) * swell(0.8, 0.3), 0.3), (0.08, _tone(0.75, 495) * swell(0.75, 0.35), 0.18), (0, noise(g, 0.8, 300, 1800, -4) * swell(0.8, 0.35), 0.5)), 0.6, 0.3, 2200)


def ring(g, v):
    return room(g, lay(1.0, (0, thump(0.5, 120, 52, 0.38), 1.1), (0, sweep(noise(g, 0.9, 80, 1800, -3), [90, 260], [500, 1500], 8) * env(0.9, 0.03, 0.75), 1.1)), 0.6, 0.25, 1500)


def grow(g, v):
    return room(g, lay(0.8, (0, _creak(g, 0.55, 72), 0.6), (0, noise(g, 0.7, 120, 1100, -4) * swell(0.7, 0.4), 0.8), (0.4, _pop(196, 0.15), 0.6)), 0.4, 0.2, 1700)


def drop(g, v):
    return boom_m(g, v + 7)


# --- beds: loops that grow with what is there ---

def bed_swarm1(g, v):
    """A few dozen: single feet, a mutter here and there."""
    s = 8.0
    parts = [(r(g, 0, s - 0.5), noise(g, 0.1, 90, 800, -4) * env(0.1, 0.004, 0.08), r(g, 0.3, 1)) for _ in range(95)]
    parts += [(r(g, 0, s - 1.2), throat(g, 0.8, curve(0.8, (0, f), (0.5, f * 1.15), (1, f * 0.8)), "u", 0.9, 1.3, 0.7) * swell(0.8, 0.4), r(g, 0.15, 0.4)) for f in g.uniform(62, 120, 12)]
    return loop(room(g, lay(s, *parts), 0.5, 0.25, 900)[:n_of(s)], 1.0)


def bed_swarm2(g, v):
    """A hundred: feet run together, throats over them."""
    s = 9.0
    x = noise(g, s, 70, 700, -4)
    pulse = np.interp(np.arange(n_of(s)), np.linspace(0, n_of(s), int(s * 9)), g.uniform(0.35, 1, int(s * 9)))
    parts = [(0, x * pulse, 1.0)]
    parts += [(r(g, 0, s - 1.6), throat(g, 1.3, curve(1.3, (0, f), (0.4, f * 1.25), (1, f * 0.75)), ["u", "o"][i % 2], 1.0, r(g, 1.2, 1.7), 0.8) * swell(1.3, 0.4), r(g, 0.1, 0.32)) for i, f in enumerate(g.uniform(52, 110, 34))]
    parts += [(r(g, 0, s - 0.5), noise(g, 0.1, 90, 900, -4) * env(0.1, 0.004, 0.08), r(g, 0.2, 0.7)) for _ in range(120)]
    return loop(room(g, lay(s, *parts), 0.8, 0.3, 850)[:n_of(s)], 1.2)


def bed_swarm3(g, v):
    """The flood: the ground itself."""
    s = 10.0
    slow = np.interp(np.arange(n_of(s)), np.linspace(0, n_of(s), 26), g.uniform(0.6, 1, 26))
    parts = [(0, noise(g, s, 32, 180, -3) * slow, 1.6), (0, noise(g, s, 120, 900, -5) * slow, 0.8)]
    parts += [(r(g, 0, s - 2.2), throat(g, 2.0, curve(2.0, (0, f), (0.5, f * 1.2), (1, f * 0.8)), ["o", "u", "a"][i % 3], 1.0, r(g, 1.5, 2.1), 0.8) * swell(2.0, 0.45), r(g, 0.08, 0.22)) for i, f in enumerate(g.uniform(36, 84, 46))]
    return loop(room(g, lay(s, *parts), 1.2, 0.35, 700)[:n_of(s)], 1.5)


def bed_clash(g, v):
    """Many blades and claws at once, none of them near."""
    s = 7.0
    parts = []
    for _ in range(85):
        k = g.integers(0, 4)
        parts.append((r(g, 0, s - 0.7), [blade, claw, arrow_hit, die_small][k](g, 0), r(g, 0.12, 0.5)))
    return loop(band(room(g, lay(s, *parts), 0.6, 0.45, 1100), 90, 1700)[:n_of(s)], 1.0)


def bed_fire(g, v):
    s = 8.0
    slow = np.interp(np.arange(n_of(s)), np.linspace(0, n_of(s), 40), g.uniform(0.5, 1, 40))
    return loop(lay(s, (0, noise(g, s, 60, 700, -4) * slow, 1.0), (0, grains(g, s, 130, 300, 1700, 0.009), 0.45)), 1.0)


def bed_maw(g, v):
    """Famine goes on: it breathes in and does not stop."""
    s = 7.5
    pull = 0.65 + 0.35 * np.sin(2 * np.pi * np.arange(n_of(s)) / n_of(1.5))
    x = lay(s, (0, noise(g, s, 50, 900, -4) * pull, 1.2), (0, throat(g, s, 41 + 5 * np.sin(2 * np.pi * np.arange(n_of(s)) / n_of(1.5)), "o", 0.9, 2.0, 0.3) * pull, 0.8), (0, _wet(g, s, 70, 80, 300), 0.4))
    return loop(x, 1.5)


def bed_light(g, v):
    """The Whole Attention rests on the ground."""
    s = 7.0
    hold = 0.8 + 0.2 * np.sin(2 * np.pi * np.arange(n_of(s)) / n_of(2.0))
    return loop(lay(s, *[(0, sine(s, f * (1 + 0.0015 * sine(s, 0.5 + 0.13 * i))) * hold, a) for i, (f, a) in enumerate([(110, 0.5), (165, 0.4), (220, 0.3), (330.5, 0.18), (441, 0.1)])], (0, noise(g, s, 120, 1600, -4) * hold, 0.9)), 1.0)


def bed_wind(g, v):
    """What one hears when nothing happens."""
    s = 14.0
    x = noise(g, s, 90, 1100, -5)
    slow = np.interp(np.arange(n_of(s)), np.linspace(0, n_of(s), 12), g.uniform(0.35, 1, 12))
    return loop(sweep(x, [90, 150, 90, 120, 90], [420, 800, 380, 650, 420], 22) * slow, 2.0)


# dB more above 1 kHz: what must be told apart in a crowd gets more; 3 for the rest
AIR = {"bow": 8, "arrow_hit": 9, "blade": 4, "claw": 5, "gun": 9, "mortar": 8, "boom_": 8, "heavy": 8, "wall_hit": 8, "gate_hit": 8, "gate_burst": 8, "crack": 7, "house_fall": 7, "slam": 7, "splat": 6, "slug": 8,
       "ui_": 6, "mend": 7, "die_small": 7, "die_ally": 7, "die_big": 5, "h_": 6, "u_": 6, "r_": 3, "built": 8, "wave": 8, "elite": 6, "warn": 5, "horn": 4, "bed_": 0, "low_health": 2, "drop": 7}

CUES = {
    "ui_tick": (ui_tick, 3, -26), "ui_take": (ui_take, 1, -25), "ui_no": (ui_no, 1, -23), "ui_buy": (ui_buy, 1, -19), "ui_ready": (ui_ready, 1, -25), "grew": (grew, 1, -19),
    "bow": (bow, 8, -22), "arrow_hit": (arrow_hit, 8, -24), "gun": (gun, 7, -18), "mortar": (mortar, 6, -16), "boom_s": (boom_s, 6, -17), "boom_m": (boom_m, 5, -14), "boom_l": (boom_l, 2, -12),
    "claw": (claw, 8, -23), "blade": (blade, 7, -22), "heavy": (heavy, 7, -16), "spit": (spit, 7, -23), "splat": (splat, 7, -21), "spine": (spine, 6, -23), "slug": (slug, 5, -18), "ray": (ray, 6, -25),
    "flame": (flame, 5, -19), "puff": (puff, 5, -24), "magic": (magic, 4, -20),
    "h_step": (h_step, 8, -22), "h_blow": (h_blow, 8, -15), "h_pounce": (h_pounce, 2, -16), "h_land": (h_land, 3, -13), "h_spew": (h_spew, 3, -15), "h_swallow": (h_swallow, 3, -15), "h_famine": (h_famine, 1, -12),
    "h_wind": (h_wind, 3, -23), "r_wind": (r_wind, 3, -24), "u_wind": (u_wind, 3, -24), "cheer": (cheer, 3, -21), "h_fed": (h_fed, 5, -21), "h_fall": (h_fall, 1, -13), "h_rise": (h_rise, 1, -15),
    "r_shot": (r_shot, 7, -20), "r_beam": (r_beam, 4, -15), "r_blink": (r_blink, 3, -17), "r_stare": (r_stare, 2, -16), "r_attention": (r_attention, 1, -12), "r_fall": (r_fall, 1, -14), "r_rise": (r_rise, 1, -16),
    "u_step": (u_step, 7, -25), "u_pop": (u_pop, 9, -21), "u_cap": (u_cap, 4, -15), "u_roots": (u_roots, 3, -15), "u_throw": (u_throw, 4, -20), "u_burst": (u_burst, 7, -19), "u_ring": (u_ring, 2, -16), "u_fruit": (u_fruit, 1, -12), "u_fall": (u_fall, 1, -14), "u_rise": (u_rise, 1, -16),
    "die_small": (die_small, 11, -22), "die_big": (die_big, 5, -15), "die_ally": (die_ally, 7, -20), "die_boss": (die_boss, 1, -11),
    "wall_hit": (wall_hit, 7, -20), "gate_hit": (gate_hit, 7, -18), "crack": (crack, 3, -14), "gate_burst": (gate_burst, 1, -11), "house_fall": (house_fall, 2, -13), "mend": (mend, 6, -24), "built": (built, 1, -19),
    "horn": (horn, 1, -15), "roar": (roar, 2, -13), "warn": (warn, 1, -18), "slam": (slam, 2, -12), "elite": (elite, 1, -17), "wave": (wave, 1, -18), "bell_lost": (bell_lost, 1, -15), "bell_one": (bell_one, 1, -19),
    "won": (won, 1, -14), "lost": (lost, 1, -15), "low_health": (low_health, 1, -19),
    "blink": (blink, 2, -19), "heal": (heal, 2, -23), "ring": (ring, 2, -17), "grow": (grow, 2, -20), "drop": (drop, 1, -15),
    "bed_swarm1": (bed_swarm1, 1, -24), "bed_swarm2": (bed_swarm2, 1, -22), "bed_swarm3": (bed_swarm3, 1, -19), "bed_clash": (bed_clash, 1, -24), "bed_fire": (bed_fire, 1, -25), "bed_maw": (bed_maw, 1, -18), "bed_light": (bed_light, 1, -19), "bed_wind": (bed_wind, 1, -32),
}
