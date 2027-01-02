"""The inner ring, four cells of it: fort_wall.py in the older stone."""
from fort_wall import OLD, make


def old_wall(textures=True):
    return make("old_wall", 0, OLD, textures)
