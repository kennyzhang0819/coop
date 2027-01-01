"""The large maps take the place and the names of the small ones. Run in the repo's root on a clean tree; may be run again."""
import glob, json, os, re, subprocess, sys
M = ("moor", "foundry", "mesa")
def git(*a): subprocess.run(["git", *a], check=True, stdout=subprocess.DEVNULL)
def mv(a, b):
    if os.path.exists(a): git("mv", "-f", a, b)
def rm(*ps):
    ps = [p for q in ps for p in glob.glob(q)]
    if ps: git("rm", "-q", "-f", *ps)
# the small ones out, the large ones in their place
if os.path.exists("data/maps/moor_wide.json"):
    rm("tools/hd_map/painted/plan.py", "art3d/hd/painted/ground_*.webp", "art3d/hd/painted/tufts_*.bin", "art3d/hd/painted/stones.bin", *[f"art3d/hd/painted/{n}.webp" for n in ("day", "dust", "light", "open")])
    for m in ("foundry", "mesa"):
        rm(f"art3d/hd/painted_{m}/ground_*.webp", f"art3d/hd/painted_{m}/dust.webp", f"art3d/hd/painted_{m}/open.webp")
    rm("docs/images/maps/*-plan.png", "docs/images/maps/*-beside.jpg")
for m in M:
    mv(f"data/maps/{m}_wide.json", f"data/maps/{m}.json")
    mv(f"data/land/painted/{m}_wide.json", f"data/land/painted/{m}.json")
    mv(f"tools/hd_map/painted/{m}_wide_plan.py", f"tools/hd_map/painted/{m}_plan.py")
    mv(f"docs/images/maps/{m}_wide-plan.jpg", f"docs/images/maps/{m}-plan.jpg")
mv("tools/maps_wide.py", "tools/maps_large.py")
# camps
p = "data/camps.json"; s = open(p).read()
if "moor_wide" in s:
    for m in M: s = re.sub(r'(?m)^"%s": ?\[\[.*\]\],?\n' % m, "", s)
    for m in M: s = s.replace(f'"{m}_wide"', f'"{m}"')
    s = re.sub(r",\s*\n\}", "\n}", s); json.loads(s); open(p, "w").write(s)
# the day of the small moor
p = "data/land/themes/painted.json"; s = open(p).read()
s2 = re.sub(r'(?m)^ "day": .*\n', "", s); json.loads(s2)
if s2 != s: open(p, "w").write(s2)
# names
files = subprocess.run(["git", "grep", "-lE", r"(moor|foundry|mesa)_wide|maps_wide"], capture_output=True, text=True).stdout.split()
for f in files:
    s = open(f).read()
    s2 = re.sub(r"(moor|foundry|mesa)_wide", r"\1", s).replace("maps_wide", "maps_large")
    if s2 != s: open(f, "w").write(s2)
left = subprocess.run(["git", "grep", "-nE", r"(moor|foundry|mesa)_wide|maps_wide|\"_wide\""], capture_output=True, text=True).stdout
print("left:\n" + left)
