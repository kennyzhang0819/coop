"""python3.13 tools/models_hd/build.py <name> ... [draft] [fast] [check]: one command a unit. It looks for <name>.py with a function
<name>() in tools/models_hd/ and in every tools/models_hd_*/ beside it, bakes, compresses, writes the levels of detail and
checks the outcome.
paint: the painted look, from tools/models_painted/ to art3d/units_painted/. draft: baked at half the size with few rays, a fifth of the time. fast: keeps the pictures, only mesh and clips. to=<folder>:
somewhere else than art3d/units_hd/ (look at it with `tools/unit_shot.gd ... from=<folder>`)."""
import glob
import importlib.util
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import model


def find(name):
    for d in [HERE] + sorted(glob.glob(os.path.join(os.path.dirname(HERE), "models_hd_*"))):
        path = os.path.join(d, name + ".py")
        if os.path.exists(path):
            if d not in sys.path:
                sys.path.append(d)
            spec = importlib.util.spec_from_file_location(name, path)
            mod = importlib.util.module_from_spec(spec)
            sys.modules[name] = mod
            spec.loader.exec_module(mod)
            return getattr(mod, name)
    sys.exit(f"no {name}.py in tools/models_hd*/")


def main(args):
    words = {"fast", "draft", "paint"}
    if "paint" in args:          # the painted look: tools/models_painted/<name>.py
        sys.path.extend(sorted(glob.glob(os.path.join(os.path.dirname(HERE), "models_hd_*"))))
        sys.path.append(os.path.join(os.path.dirname(HERE), "models_painted"))      # last: a name means the HD script
        model.OUT = os.path.join(model.ROOT, "art3d", "units_painted")
        import brush
        brush.on()
    model.DRAFT = "draft" in args
    names = [a for a in args if a not in words and "=" not in a]
    for a in args:
        if a.startswith("to="):
            model.OUT = os.path.abspath(a[3:])
    if not names:
        sys.exit(__doc__)
    for name in names:
        (brush.find(name) if "paint" in args else find(name))(textures="fast" not in args)
    godot = os.environ.get("GODOT", "godot")
    r = subprocess.run([godot, "--headless", "--path", model.ROOT, "-s", "tools/models_hd/pack.gd", "--", model.OUT, *names], capture_output=True, text=True, timeout=300)
    said = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith(("  ", "FAIL", "SCRIPT")) and "at:" not in l]
    print("\n".join(said))
    if r.returncode or not said:
        sys.exit("pack.gd failed:\n" + r.stderr[-1500:])


if __name__ == "__main__":
    main(sys.argv[1:])
