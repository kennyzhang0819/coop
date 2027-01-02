"""python3 tools/sound/build.py [word ...]: makes art/sound/<cue>_<n>.qoa, all of them or those whose name has one of the words.
--look <dir>: pictures of their spectrum besides, since nobody who works on this can hear. Needs numpy and godot (tools/sound/pack.gd).
Every sound is brought to its loudness and held to limits: nothing shrill, nothing that clicks, no length without need."""
import json, os, shutil, subprocess, sys, tempfile, wave, zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cues
from synth import RATE, band, facts, loudness

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "art", "sound")
SMALL = -9.0 # dB it may lose where nothing below 180 Hz is heard, as on a laptop
SHARP = 0.30 # at most so much of what the ear gets may lie between 2.5 and 7 kHz


def present(x, air):
    """Overtones for the low end, so that small loudspeakers tell of it too, and `air` dB more above 1 kHz."""
    low = band(x, 30, 170)
    top = np.max(np.abs(low)) + 1e-9
    x = x + band(np.tanh(low / top * 3.5) * top, 170, 850) * 0.6
    n = len(x) + RATE // 10 # room, or the end comes round to the beginning
    sp = np.fft.rfft(x, n)
    f = np.fft.rfftfreq(n, 1 / RATE)
    return np.fft.irfft(sp * 10 ** (air / 20 / (1 + (1000 / np.maximum(f, 1)) ** 2)), n)[:len(x)]


def make(name, v):
    f, _, loud = cues.CUES[name]
    x = f(np.random.default_rng(zlib.crc32(("%s_%d" % (name, v)).encode())), v)
    bed = name.startswith("bed_")
    if cues.CUES[name][1] >= 4: # what is heard often: each version also shorter or longer, lower or higher than the last
        g = np.random.default_rng(v * 7 + len(name))
        speed = 2 ** ((((v * 0.618) % 1) - 0.5) * 0.32)
        x = np.interp(np.arange(0, len(x) - 1, speed), np.arange(len(x)), x)
        x = x * np.exp(-np.arange(len(x)) / RATE * g.uniform(0, 5))
    if not bed:
        x = present(x, cues.AIR.get(name, cues.AIR.get(name.split("_")[0] + "_", 3)))
        x = band(x, 30, 9500, 2)
        end = np.nonzero(np.abs(x) > np.max(np.abs(x)) * 0.0025)[0][-1] + 1
        x = x[:end]
        m = min(len(x), int(0.006 * RATE))
        x[-m:] *= np.linspace(1, 0, m)
        x[:24] *= np.linspace(0, 1, 24)
    x = x * 10 ** ((loud - loudness(x)) / 20)
    top = np.max(np.abs(x))
    if top > 0.89: # the highest peaks are bent, not cut
        over = np.abs(x) > 0.6
        x = np.where(over, np.sign(x) * (0.6 + 0.29 * np.tanh((np.abs(x) - 0.6) / 0.29)), x)
    return name, v, x


def save(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def main():
    args = sys.argv[1:]
    look = None
    if "--look" in args:
        i = args.index("--look"); look = args[i + 1]; del args[i:i + 2]
    todo = [(n, v) for n, c in cues.CUES.items() if not args or any(a in n for a in args) for v in range(c[1])]
    tmp = tempfile.mkdtemp()
    os.makedirs(OUT, exist_ok=True)
    table = {}
    bad = []
    with ProcessPoolExecutor() as pool:
        for name, v, x in pool.map(make, *zip(*todo)):
            save(os.path.join(tmp, "%s_%d.wav" % (name, v)), x)
            q = facts(x)
            q["small"] = loudness(band(x, 180, 15000)) - q["loud"]
            table["%s_%d" % (name, v)] = {k: round(float(z), 3) for k, z in q.items()}
            print("%-14s %5.2f s  peak %6.1f  loud %6.1f  middle %5.0f Hz  sharp %4.0f%%  low %4.0f%%  small %5.1f  onset %5.3f" % ("%s_%d" % (name, v), q["s"], q["peak"], q["loud"], q["middle"], q["sharp"] * 100, q["low"] * 100, q["small"], q["onset"]))
            if q["sharp"] > SHARP: bad.append("%s_%d is shrill: %.0f%%" % (name, v, q["sharp"] * 100))
            if q["small"] < SMALL: bad.append("%s_%d is lost on small loudspeakers: %.1f dB" % (name, v, q["small"]))
            if abs(q["loud"] - cues.CUES[name][2]) > 2.5: bad.append("%s_%d is at %.1f dB, not %d" % (name, v, q["loud"], cues.CUES[name][2]))
            if not np.isfinite(x).all(): bad.append(name + " is broken")
    subprocess.run([os.environ.get("GODOT", "godot"), "--headless", "--path", ROOT, "-s", "tools/sound/pack.gd", "--", tmp, OUT], check=True, stdout=subprocess.DEVNULL)
    if not args: # what is not made any more goes
        for f in os.listdir(OUT):
            if f.endswith(".qoa") and f[:-4] not in table: os.remove(os.path.join(OUT, f))
    path = os.path.join(OUT, "sounds.json")
    old = json.load(open(path)) if args and os.path.exists(path) else {}
    old.update(table)
    json.dump(dict(sorted(old.items())), open(path, "w"), indent=0)
    if look:
        import look as pictures
        pictures.sheet(tmp, sorted(table), look)
    shutil.rmtree(tmp)
    size = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
    print("%d sounds, %.1f MB" % (len(old), size / 1e6))
    for b in bad: print("BAD ", b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
