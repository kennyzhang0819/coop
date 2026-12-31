"""All sights and regions of a map: where to take the pictures, and all of them on one sheet. Used by places.sh."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def places(m):
    d = json.load(open(f"{ROOT}/data/maps/{m}.json"))
    out = [(s["name"], *s["cell"]) for s in d["sights"]]
    have = {n.removeprefix("the ").removeprefix("old ") for n, _, _ in out}
    for r in d["scenery"]:
        if r["name"].removeprefix("the ").removeprefix("old ") not in have:
            x0, y0, x1, y1 = r["box"]
            out.append((r["name"], min(max((x0 + x1) / 2, 16), d["size"][0] - 16), min(max((y0 + y1) / 2, 10), d["size"][1] - 8)))
    return out


if __name__ == "__main__":
    mode, m, folder = sys.argv[1:4]
    all_ = places(m)
    if mode == "args":
        print(" ".join(f"{folder}/{m}-{i:02d}.png:{x},{y}" for i, (_, x, y) in enumerate(all_) if i % 2 == int(sys.argv[4])))
    else:
        w, h, cols = 640, 360, 4
        sheet = Image.new("RGB", (w * cols, h * -(-len(all_) // cols)))
        draw = ImageDraw.Draw(sheet)
        font = ImageFont.truetype(f"{ROOT}/art/fonts/barlow-condensed-600.ttf", 26)
        for i, (name, _, _) in enumerate(all_):
            x, y = i % cols * w, i // cols * h
            sheet.paste(Image.open(f"{folder}/{m}-{i:02d}.png").convert("RGB").resize((w, h), Image.LANCZOS), (x, y))
            draw.text((x + 9, y + 5), name, font=font, fill=(20, 14, 10))
            draw.text((x + 8, y + 4), name, font=font, fill=(255, 235, 190))
        sheet.save(f"{folder}/places-{m}.jpg", quality=86)
