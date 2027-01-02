"""python3 tools/sound/hear.py <mix.wav>: what tools/sound/mix.gd recorded, in numbers and as a picture beside it. By parts: how loud (as broadcasters
measure it, LUFS), the highest peak, how much is shrill, how much is left on small loudspeakers, how far left and right stand apart."""
import json, sys, wave
import numpy as np
from PIL import Image, ImageDraw
import synth, look

path = sys.argv[1]
with wave.open(path) as w:
    rate = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2) / 32768
synth.RATE = rate


def lufs(y):
    """K-weighting by spectrum: a shelf of 4 dB above 1.7 kHz, nothing below 40 Hz."""
    sp = np.fft.rfft(y, axis=0)
    f = np.fft.rfftfreq(len(y), 1 / rate)
    k = 10 ** (4 / 20 / (1 + (1700 / np.maximum(f, 1)) ** 2)) / np.sqrt(1 + (38 / np.maximum(f, 1)) ** 4)
    return -0.69 + 10 * np.log10(np.mean(np.fft.irfft(sp * k[:, None], len(y), axis=0) ** 2) * 2 + 1e-12)


marks = json.load(open(path[:-4] + ".json")) + [[len(x) / rate, "end"]]
for (a, what), (b, _) in zip(marks, marks[1:]):
    y = x[int(a * rate):int(b * rate)]
    if len(y) < rate // 2: continue
    m = y.mean(1)
    q = synth.facts(m)
    print("%6.1f s  %-14s %6.1f LUFS  peak %5.1f  middle %5.0f Hz  sharp %3.0f%%  low %3.0f%%  small %5.1f dB  sides %4.2f" % (
        a, what, lufs(y), 20 * np.log10(np.abs(y).max() + 1e-9), q["middle"], q["sharp"] * 100, q["low"] * 100, synth.loudness(synth.band(m, 180, 15000)) - q["loud"], np.std(y[:, 0] - y[:, 1]) / (np.std(m) * 2 + 1e-9)))
sec = [lufs(x[i * rate:(i + 1) * rate]) for i in range(len(x) // rate)]
jumps = ["%d s: %+.0f" % (i + 1, b - a) for i, (a, b) in enumerate(zip(sec, sec[1:])) if b - a > 8 and b > -32]
print("louder by more than 8 LU from one second to the next:", ", ".join(jumps) or "never")
print("whole: %.1f LUFS, samples at the ceiling: %d" % (lufs(x), int(np.sum(np.abs(x) > 0.985))))
pic = look.one(x.mean(1), rate, 1700, 420)
d = ImageDraw.Draw(pic)
for a, what in marks[:-1]:
    at = int(a * rate / len(x) * 1700)
    d.line([(at, 0), (at, 420)], fill=(90, 90, 90))
    d.text((at + 3, 4 + (at // 40 % 4) * 11), what, fill=(255, 255, 255))
pic.save(path[:-4] + ".png")
