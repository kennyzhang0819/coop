"""The gate of the inner ring, four cells wide: fort_gate.py in the older stone."""
from fort_gate import OLD, make


def old_gate(textures=True):
    return make("old_gate", OLD, 4.0, textures)
