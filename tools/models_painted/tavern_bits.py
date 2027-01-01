"""Things that stand about in the blighted village."""
from blight_houses import *


def barrel(r):
    """Stands at the origin."""
    h = r * 2.5
    stave = lambda c: plain(c, mix(tile(c, "#6b5340"), tile(c, "#4a3a30"), step(0.10, 0.03, np.abs((c.q[:, 1] / (r * 0.42)) % 1 - 0.5) * -1 + 0.5)) * (0.9 + 0.25 * c.noise(0.2, 2, 3))[:, None], 0.9, edge="#a98d6c", edgy=0.7)
    out = [lathe([(0, 0), (0, r * 0.80), (h * 0.25, r * 0.97), (h * 0.5, r * 1.02), (h * 0.75, r * 0.97), (h, r * 0.80), (h - 0.02, r * 0.72), (h - 0.02, 0)], 11, 44, stave, 0.008, "z").set(name="barrel", dens=0.8)]
    for z in (0.22, 0.78):
        out.append(lathe([(h * z - 0.022, r * 0.95), (h * z - 0.022, r * 1.04), (h * z + 0.022, r * 1.04), (h * z + 0.022, r * 0.95)], 11, 40, iron(rusty=0.5), 0.005, "z").set(name="hoop", dens=0.5))
    return out
