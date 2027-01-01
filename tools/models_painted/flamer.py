"""The Flamer, painted: the driver of the Buggy, wearing it. See buggy.py."""
import importlib.util
import os

spec = importlib.util.spec_from_file_location("the_machine", os.path.join(os.path.dirname(os.path.abspath(__file__)), "buggy.py"))
the_machine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(the_machine)


def flamer(textures=True):
    return the_machine.machine("flamer", textures)
