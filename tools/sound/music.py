"""python3 tools/sound/music.py: three layers of sixteen bars, art/sound/music_<calm|fight|boss>.ogg, that fit over one another and run round without a seam.
D minor, 80 beats a minute, two bars a chord. Stereo; ffmpeg packs them."""
import os, subprocess, sys, tempfile, wave
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth
from synth import *  # noqa: F403

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "art", "sound")
BEAT = 0.75
LONG = 64 * BEAT # seconds
D, E_, F, G, A, Bb, C = 2, 4, 5, 7, 9, 10, 0
CHORDS = [(D, F, A), (D, F, A), (Bb, D, F), (G, Bb, D), (D, F, A), (F, A, C), (G, Bb, D), (A, C + 12, E_)] # roots first; minor to the end, no leading note


def hz(pc, octave):
    return 440 * 2 ** ((pc - 9) / 12 + octave - 4)


class Track:
    def __init__(self):
        self.x = np.zeros((2, n_of(LONG)))

    def put(self, at, x, gain=1.0, side=0.0):
        """`side` -1 left to 1 right. What goes over the end comes round to the beginning."""
        i = (int(at * RATE) + np.arange(len(x))) % self.x.shape[1]
        a = (side + 1) * np.pi / 4
        np.add.at(self.x[0], i, x * gain * np.cos(a) * 1.2)
        np.add.at(self.x[1], i, x * gain * np.sin(a) * 1.2)

    def room(self, rng, s, wet, high):
        """A tail that differs left and right, wrapped round as well."""
        n = self.x.shape[1]
        for c in range(2):
            tail = noise(rng, s, 120, high, -3) * np.exp(-6.9 * t_of(s) / s)
            y = np.fft.irfft(np.fft.rfft(self.x[c]) * np.fft.rfft(tail, n), n)
            self.x[c] += y * wet * np.std(self.x[c]) / (np.std(y) + 1e-9)


def strings(rng, s, f, top, soften=0.5):
    """Some players who do not quite agree."""
    n = n_of(s)
    x = sum(saw(s, f * (1 + r) * (1 + 0.003 * sine(s, 4.6 + 4 * abs(r) * 100, i)), top * 1.5) for i, r in enumerate((-0.004, 0.0025, 0.006)))
    edge = min(s * soften, 2.4)
    e = np.minimum(1, np.minimum(t_of(s) / edge, (s - t_of(s)) / edge))
    return band(x, 50, top) * np.sin(np.pi / 2 * np.clip(e, 0, 1)) ** 1.5 / 3 + noise(rng, s, 200, top, -4)[:n] * 0.03


def pluck(f, s=2.6):
    return modes(s, [(f, 1, 1), (f * 2, 0.45, 0.7), (f * 3.01, 0.16, 0.45), (f * 4.02, 0.07, 0.3)], 2.3, 0.004)


def drum(rng, f=62, s=0.9, hard=1.0):
    return soft(lay(s, (0, thump(s, f * 2.1, f, s * 0.7, 0.035), 1.4), (0, noise(rng, 0.12, 90, 1100 * hard, -3) * env(0.12, 0.001, 0.1), 0.9 * hard), (0, modes(s, [(f * 2.3, 0.4, 0.5), (f * 3.6, 0.2, 0.35)], 0.5), 0.5)), 1.3)


def calm(rng):
    t = Track()
    for i, c in enumerate(CHORDS):
        at = i * 8 * BEAT
        for k, (pc, o, g) in enumerate([(c[0], 2, 0.34), (c[0], 3, 0.17), (c[1], 3, 0.15), (c[2], 3, 0.15)]):
            t.put(at - 0.9, strings(rng, 8 * BEAT + 1.8, hz(pc, o), 700), g, [0, -0.5, 0.5, 0.15][k])
    # a few notes far apart, as if somebody tried a tune and let it be
    tune = [(2, A, 4), (5, F, 4), (11, G, 4), (12.5, A, 4), (18, D, 5), (21, C, 5), (26, Bb, 4), (29.5, G, 4), (34, A, 4), (36, F, 4), (42, C, 5), (44.5, A, 4), (50, Bb, 4), (53, G, 4), (58, E_, 4), (60, A, 3)]
    for k, (b, pc, o) in enumerate(tune):
        t.put(b * BEAT + rng.uniform(0, 0.03), pluck(hz(pc, o)), 0.10, 0.35 * (-1) ** k)
    t.room(rng, 2.6, 0.55, 2200)
    return t.x


def fight(rng):
    t = Track()
    for bar in range(16):
        c = CHORDS[bar // 2]
        at = bar * 4 * BEAT
        for b, g in [(0, 1.0), (1.5, 0.55), (2.5, 0.7), (3, 0.5)] + ([(3.5, 0.6)] if bar % 4 == 3 else []):
            t.put(at + b * BEAT + rng.uniform(0, 0.008), drum(rng, 58), 0.62 * g, -0.1)
        for b, g in [(1, 0.5), (2, 0.35), (3, 0.55)] + ([(3.25, 0.3), (3.5, 0.4), (3.75, 0.5)] if bar % 8 == 7 else []):
            t.put(at + b * BEAT + rng.uniform(0, 0.01), drum(rng, 104, 0.4, 1.3), 0.34 * g, 0.4)
        for k in range(8): # low strings that walk on the spot
            pc = [c[0], c[0], c[2], c[0], c[0], c[1], c[0], c[2]][k]
            o = 2 if pc >= 5 or pc == c[0] else 3
            s = BEAT * 0.5
            x = band(saw(s, hz(pc, o), 2000), 60, 950) * env(s, 0.012, 0.42)
            t.put(at + k * BEAT / 2 + rng.uniform(0, 0.006), x, 0.42 * (1 if k % 4 == 0 else 0.68), -0.25 if k % 2 else 0.1)
    t.room(rng, 1.3, 0.28, 1500)
    return t.x


def boss(rng):
    t = Track()
    for i, c in enumerate(CHORDS):
        at = i * 8 * BEAT
        for pc, o, g, side in [(c[0], 1, 0.5, 0), (c[0], 2, 0.5, -0.3), (c[2], 2, 0.34, 0.3), (c[1], 3, 0.2, 0.1)]: # brass that swells to the second bar
            s = 7 * BEAT
            x = band(saw(s, hz(pc, o) * (1 + 0.002 * sine(s, 4.3)), 2200), 45, 950) * swell(s, 0.62, 1.4)
            t.put(at, x, g, side)
        for pc, o, side in [(c[0], 3, -0.6), (c[2], 3, 0.6)]: # men's voices, without words
            s = 7.6 * BEAT
            t.put(at + 0.2, throat(rng, s, hz(pc, o) * (1 + 0.004 * sine(s, 4.9)), "o", 0.06, 1.0, 0.05) * swell(s, 0.45, 1.2), 0.17, side)
        for b, g in [(0, 1.0), (3.75, 0.5), (4, 0.9), (6, 0.5), (7, 0.6), (7.5, 0.75)]:
            t.put(at + b * BEAT, drum(rng, 43, 1.4, 0.8), 0.8 * g, 0.1)
        if i % 4 == 0:
            t.put(at, bell(hz(D, 3), 6, 5.5), 0.35, 0.2)
    t.room(rng, 2.0, 0.35, 1300)
    return t.x


def main():
    for k, (name, f, db) in enumerate([("calm", calm, -30), ("fight", fight, -26), ("boss", boss, -25)]):
        x = f(np.random.default_rng(100 + k))
        x = x * 10 ** (db / 20) / np.sqrt(np.mean(np.array([heard(c) for c in x]) ** 2))
        x = np.sign(x) * np.where(np.abs(x) > 0.6, 0.6 + 0.3 * np.tanh((np.abs(x) - 0.6) / 0.3), np.abs(x))
        q = facts(x.mean(0))
        seam = np.abs(x[:, 0] - x[:, -1]).max()
        print("%-6s %6.2f s  peak %5.1f  loud %5.1f  middle %4.0f Hz  sharp %2.0f%%  low %2.0f%%  small %5.1f  seam %.4f" % (name, q["s"], 20 * np.log10(np.abs(x).max()), q["loud"], q["middle"], q["sharp"] * 100, q["low"] * 100, loudness(band(x.mean(0), 180)) - q["loud"], seam))
        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            with wave.open(tmp.name, "wb") as w:
                w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE)
                w.writeframes((np.clip(x, -1, 1).T * 32767).astype("<i2").tobytes())
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp.name, "-c:a", "libvorbis", "-q:a", "3", "-fflags", "+bitexact", "-flags:a", "+bitexact", os.path.join(OUT, "music_%s.ogg" % name)], check=True)
    print("%.1f MB" % (sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT) if f.endswith(".ogg")) / 1e6))


if __name__ == "__main__":
    main()
