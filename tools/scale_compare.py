#!/usr/bin/env python3
"""Holds the frames of tools/scale_shot.gd against those of one of them: python3 tools/scale_compare.py <folder> <reference>
For each: how far it is from the reference (PSNR, higher is nearer), how much of the fine detail it has (1 is as much), how
wrong that detail is, and how much the error itself changes from frame to frame, which the eye sees as shimmer."""
import glob, os, sys
import numpy as np
from PIL import Image


def load(folder, name):
    fs = sorted(f for f in glob.glob(f"{folder}/{name}_[0-9][0-9].png"))
    return np.stack([np.asarray(Image.open(f).convert("L"), np.float32) for f in fs])


def fine(a):
    """What is smaller than about two pixels."""
    b = a.copy()
    for ax in (1, 2):
        b = (np.roll(b, 1, ax) + 2 * b + np.roll(b, -1, ax)) / 4
    return (a - b)[:, 4:-4, 4:-4]


folder, ref = sys.argv[1:3]
R = load(folder, ref)
FR = fine(R)
names = sorted({os.path.basename(f)[:-7] for f in glob.glob(f"{folder}/*_[0-9][0-9].png")})
rows = []
for n in names:
    A = load(folder, n)
    k = min(len(A), len(R))
    e = (A[:k] - R[:k])[:, 4:-4, 4:-4]
    f = fine(A[:k])
    rows.append((n, 10 * np.log10(255 ** 2 / max(1e-9, (e ** 2).mean())), f.std() / FR[:k].std(), (f - FR[:k]).std() / FR[:k].std(), np.abs(np.diff(e, axis=0)).mean()))
print(f"{'':16}{'PSNR':>8}{'detail':>8}{'wrong':>8}{'shimmer':>9}")
for r in sorted(rows, key=lambda r: -r[1]):
    print(f"{r[0]:16}{r[1]:8.1f}{r[2]:8.2f}{r[3]:8.2f}{r[4]:9.2f}")
