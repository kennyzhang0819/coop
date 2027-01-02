"""What sounds are made of: numpy and nothing else. All mono, RATE samples a second, floats about 1."""
import numpy as np

RATE = 32000


def n_of(s):
    return max(1, int(round(s * RATE)))


def t_of(s):
    return np.arange(n_of(s)) / RATE


def lay(length, *parts):
    """Parts are (start in seconds, signal, gain)."""
    out = np.zeros(n_of(length))
    for at, x, g in parts:
        i = int(at * RATE)
        m = min(len(x), len(out) - i)
        if m > 0:
            out[i:i + m] += x[:m] * g
    return out


def env(s, attack=0.003, decay=0.2, hold=0.0, curve=1.0):
    """Up in `attack`, then down to a thousandth in `decay`."""
    t = t_of(s)
    up = np.clip(t / max(attack, 1e-4), 0, 1)
    down = np.exp(-6.9 * np.clip(t - attack - hold, 0, None) ** curve / decay ** curve)
    return up * up * (3 - 2 * up) * down


def swell(s, peak=0.5, power=2.0):
    """Rises to its highest at `peak` of its length and is gone at the end."""
    x = np.linspace(0, 1, n_of(s))
    return np.where(x < peak, np.sin(np.pi / 2 * np.minimum(x / peak, 1)) ** power, np.maximum(np.cos(np.pi / 2 * np.clip((x - peak) / (1 - peak), 0, 1)), 0) ** power)


def curve(s, *points):
    """A line through (share of the length, value)."""
    return np.interp(np.linspace(0, 1, n_of(s)), [p[0] for p in points], [p[1] for p in points])


def sine(s, hz, phase=0.0):
    hz = np.broadcast_to(np.asarray(hz, float), n_of(s))
    return np.sin(2 * np.pi * np.cumsum(hz) / RATE + phase)


def saw(s, hz, top=6000.0):
    """Only as many harmonics as stay below `top`."""
    hz = np.broadcast_to(np.asarray(hz, float), n_of(s))
    ph = 2 * np.pi * np.cumsum(hz) / RATE
    out = np.zeros(len(ph))
    for k in range(1, int(top / max(hz.min(), 15)) + 1):
        on = np.clip((top - hz * k) / (top * 0.2), 0, 1)
        out += np.sin(ph * k) / k * on
    return out * 0.6


def noise(rng, s, low=20, high=15000, slope=0.0):
    """Noise between two frequencies; `slope` in dB an octave, 0 is white."""
    n = n_of(s)
    f = np.fft.rfftfreq(n, 1 / RATE)
    sp = np.fft.rfft(rng.standard_normal(n))
    sp *= _band(f, low, high) * (np.maximum(f, 20) / 1000) ** (slope / 6.02)
    x = np.fft.irfft(sp, n)
    return x / (np.std(x) + 1e-9) * 0.3


def _band(f, low, high, order=3):
    f = np.maximum(f, 1e-3)
    return 1 / np.sqrt(1 + (low / f) ** (2 * order)) / np.sqrt(1 + (f / high) ** (2 * order))


def band(x, low=20, high=15000, order=3):
    n = len(x) + n_of(0.05)
    sp = np.fft.rfft(x, n)
    return np.fft.irfft(sp * _band(np.fft.rfftfreq(n, 1 / RATE), low, high, order), n)[:len(x)]


def sweep(x, lows, highs, steps=24):
    """A band that moves over the length of x: crossfaded pieces."""
    n = len(x)
    at = np.linspace(0, n - 1, steps)
    lows = np.interp(np.linspace(0, 1, steps), np.linspace(0, 1, len(lows)), lows)
    highs = np.interp(np.linspace(0, 1, steps), np.linspace(0, 1, len(highs)), highs)
    out = np.zeros(n)
    i = np.arange(n)
    for k in range(steps):
        w = np.clip(1 - np.abs(i - at[k]) / (n / (steps - 1)), 0, 1)
        out += band(x, lows[k], highs[k]) * w
    return out


def modes(s, tones, decay=0.3, attack=0.001):
    """Something struck: (hz, gain, how long against `decay`)."""
    out = np.zeros(n_of(s))
    t = t_of(s)
    for hz, g, d in tones:
        out += np.sin(2 * np.pi * hz * t) * g * np.exp(-6.9 * t / (decay * d))
    return out * np.clip(t / attack, 0, 1)


def wood(rng, s=0.25, hz=180, decay=0.16):
    return modes(s, [(hz * r * rng.uniform(0.97, 1.03), g, d) for r, g, d in
                     [(1, 1, 1), (2.57, 0.55, 0.6), (4.1, 0.3, 0.4), (5.9, 0.16, 0.3)]], decay)


def metal(rng, s=0.6, hz=700, decay=0.5, dull=0.5):
    return modes(s, [(hz * r * rng.uniform(0.985, 1.015), g * (1 - dull) ** (i * 0.5), d) for i, (r, g, d) in enumerate(
        [(1, 1, 1), (1.47, 0.7, 0.8), (2.09, 0.6, 0.7), (2.56, 0.45, 0.5), (3.43, 0.35, 0.4), (4.7, 0.2, 0.3)])], decay)


def bell(hz, s=4.0, decay=4.0):
    """Hum, prime, tierce, quint, nominal: a church bell."""
    return modes(s, [(hz * 0.5, 0.9, 1.3), (hz, 0.8, 1.0), (hz * 1.003, 0.4, 1.0), (hz * 1.19, 0.6, 0.7), (hz * 1.5, 0.35, 0.5),
                     (hz * 2.0, 0.55, 0.4), (hz * 2.66, 0.18, 0.2), (hz * 3.01, 0.14, 0.15)], decay, 0.002)


def glass(rng, s=1.0, hz=900, decay=0.9, n=5):
    return modes(s, [(hz * r * rng.uniform(0.995, 1.005), g, d) for r, g, d in
                     [(1, 1, 1), (2.32, 0.4, 0.6), (4.25, 0.16, 0.35), (1.004, 0.5, 0.9), (2.9, 0.08, 0.3)][:n]], decay, 0.004)


def thump(s=0.35, high=140, low=42, decay=0.25, drop=0.05):
    """A body that hits the ground."""
    t = t_of(s)
    return sine(s, low + (high - low) * np.exp(-t / drop)) * env(s, 0.002, decay)


def bubbles(rng, s, count, low=180, high=900, size=0.05, spread=None):
    """Wet: short tones that rise, each a bubble that breaks."""
    out = np.zeros(n_of(s))
    for _ in range(count):
        at = rng.uniform(0, max(0.001, s - size * 2)) if spread is None else spread(rng) * max(0.001, s - size * 2)
        d = size * rng.uniform(0.4, 1.5)
        f = np.exp(rng.uniform(np.log(low), np.log(high)))
        x = sine(d, np.linspace(f, f * rng.uniform(1.2, 2.2), n_of(d))) * env(d, d * 0.15, d * 0.9)
        i = int(at * RATE)
        m = min(len(x), len(out) - i)
        out[i:i + m] += x[:m] * rng.uniform(0.3, 1)
    return out


def grains(rng, s, count, low, high, size=0.012, shape=1.0):
    """Crackle: rubble, splinters, gravel. `shape` above 1 puts more of it early."""
    out = np.zeros(n_of(s))
    for _ in range(count):
        d = size * rng.uniform(0.4, 2.0)
        f = np.exp(rng.uniform(np.log(low), np.log(high)))
        x = (sine(d, f, rng.uniform(0, 6)) * 0.7 + rng.standard_normal(n_of(d)) * 0.25) * env(d, 0.0006, d)
        i = int(rng.uniform(0, 1) ** shape * max(0.0, s - d) * RATE)
        m = min(len(x), len(out) - i)
        out[i:i + m] += x[:m] * rng.uniform(0.15, 1) ** 2
    return band(out, 60, high * 1.3)


VOWELS = {"o": [(430, 1), (800, 0.6), (2400, 0.12)], "u": [(310, 1), (640, 0.4), (2100, 0.06)], "a": [(680, 1), (1120, 0.7), (2500, 0.2)], "e": [(460, 1), (1700, 0.35), (2450, 0.2)]}


def throat(rng, s, hz, vowel="o", rough=0.5, size=1.0, breath=0.2):
    """A throat: a rough pulse through a mouth. `size` above 1: a larger animal."""
    n = n_of(s)
    hz = np.broadcast_to(np.asarray(hz, float), n)
    wob = np.interp(np.arange(n), np.linspace(0, n, max(4, int(s * 38))), rng.standard_normal(max(4, int(s * 38))))
    x = saw(s, np.maximum(18, hz * (1 + wob * 0.10 * rough)), 4500)
    half = 0.5 + 0.5 * sine(s, hz * 0.5 * (1 + wob * 0.05))
    x = x * (1 - rough * 0.75 * half) + noise(rng, s, 120, 3500, -4) * breath
    sp = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / RATE)
    shape = np.zeros(len(f)) + 0.05 / (1 + (f / 900) ** 2)
    for c, g in VOWELS[vowel]:
        c = c / size
        shape += g * np.exp(-((f - c) / (c * 0.28)) ** 2)
    x = np.fft.irfft(sp * shape, n)
    return soft(x / (np.std(x) + 1e-9) * 0.35, 1.6)


def soft(x, drive=1.5):
    return np.tanh(x * drive) / np.tanh(drive)


def room(rng, x, s=0.5, wet=0.2, high=3000, low=120):
    """The place it is in: a tail of noise that darkens."""
    tail = noise(rng, s, low, high, -3) * np.exp(-6.9 * t_of(s) / s)
    n = len(x) + len(tail)
    y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(tail, n), n)
    y *= np.sqrt(np.sum(x * x) / (np.sum(y * y) + 1e-12))
    dry = np.concatenate([x, np.zeros(len(tail))])
    return dry + y * wet


def echo_out(x, s):
    """Fades the last `s` seconds."""
    m = min(len(x), n_of(s))
    x = x.copy()
    x[-m:] *= np.cos(np.linspace(0, np.pi / 2, m)) ** 2
    return x


def loop(x, cross):
    """Ends where it begins: the last `cross` seconds are laid over the first."""
    m = n_of(cross)
    w = np.sqrt(np.linspace(0, 1, m))
    y = x[:-m].copy()
    y[:m] = y[:m] * w + x[-m:] * w[::-1]
    return y


# --- measuring, as an ear would ---

def _ear(f):
    """A-weighting, as a factor."""
    f2 = np.maximum(f, 1) ** 2
    return 1.2589 * (12194 ** 2 * f2 ** 2) / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2))


def heard(x):
    """x as the ear weighs it, with half of the low end given back: small loudspeakers and strong blows both count."""
    sp = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    return np.fft.irfft(sp * np.sqrt(_ear(f)), len(x))


def loudness(x, window=0.1):
    """dB of the loudest `window` seconds."""
    y = heard(x) ** 2
    m = min(len(y), n_of(window))
    c = np.cumsum(np.concatenate([[0], y]))
    most = np.max(c[m:] - c[:-m]) / n_of(window)
    return 10 * np.log10(most + 1e-12)


def facts(x):
    sp = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    all_ = sp.sum() + 1e-12
    eared = sp * _ear(f) ** 2
    peak = np.max(np.abs(x))
    onset = np.argmax(np.abs(x) > peak * 0.3) / RATE
    return {"s": len(x) / RATE, "peak": 20 * np.log10(peak + 1e-9), "loud": loudness(x), "middle": float((f * sp).sum() / all_),
            "sharp": float(eared[(f > 2500) & (f < 7000)].sum() / (eared.sum() + 1e-12)), "low": float(sp[f < 150].sum() / all_), "onset": onset}
