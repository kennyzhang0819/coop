"""A tower of the inner ring, three cells, without a gun: fort_tower.py in the older stone."""
from fort_tower import OLD, make


def old_tower(textures=True):
    return make("old_tower", OLD, 1.27, 3.2, False, textures, 512)
