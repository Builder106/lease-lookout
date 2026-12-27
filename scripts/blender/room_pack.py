"""Turn room.py's renders into the home page's pictures.

    uv run --no-project --with pillow scripts/blender/room_pack.py <renders>

Writes public/room/<crop>-<theme>[-small].webp, one small picture per strip of
tape (cut from the taped render, with soft edges, so it lands on the bare
picture with its own light and shadow), public/room/strip.webp, and the
positions in src/lib/sample-room-spots.json.
"""

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

SRC = Path(sys.argv[1]).expanduser()
ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "public/room"
DEST.mkdir(parents=True, exist_ok=True)
IDS = {"scuff": "scuff", "no cover": "outlet", "stain": "stain"}
FEATHER = 8  # px


def photo(path, theme):
    """The contrast and color a phone camera adds."""
    contrast, color = (1.14, 1.3) if theme == "light" else (1.05, 1.15)
    img = Image.open(path).convert("RGB")
    return ImageEnhance.Color(ImageEnhance.Contrast(img).enhance(contrast)).enhance(color)


spots = {i: {} for i in IDS.values()}
for crop, small in (("wide", 1600), ("tall", 780)):
    marks = json.loads((SRC / f"room-{crop}.json").read_text())
    for theme in ("light", "dark"):
        bare = photo(SRC / f"room-{crop}-{theme}-bare.png", theme)
        taped = photo(SRC / f"room-{crop}-{theme}-tape.png", theme)
        w, h = bare.size
        bare.save(DEST / f"{crop}-{theme}.webp", quality=91, method=6)
        bare.resize((small, round(h * small / w)), Image.LANCZOS).save(DEST / f"{crop}-{theme}-small.webp", quality=91, method=6)
        for m in marks:
            xs, ys = zip(*m["corners"])
            pad = 0.10 * (max(xs) - min(xs)) * w
            x0, x1 = round(min(xs) * w - pad), round(max(xs) * w + pad)
            y0, y1 = round(min(ys) * h - pad), round(max(ys) * h + pad)
            patch = taped.crop((x0, y0, x1, y1))
            alpha = Image.new("L", patch.size, 0)
            ImageDraw.Draw(alpha).rectangle([FEATHER, FEATHER, patch.width - FEATHER, patch.height - FEATHER], fill=255)
            patch.putalpha(alpha.filter(ImageFilter.GaussianBlur(FEATHER / 2)))
            name = IDS[m["note"]]
            patch.save(DEST / f"{crop}-{theme}-{name}.webp", quality=92, method=6)
            (ax, ay), (bx, by) = m["corners"][:2]
            pct = lambda v: round(v * 100, 2)
            spots[name][crop] = {
                "left": pct(x0 / w), "top": pct(y0 / h), "width": pct((x1 - x0) / w), "height": pct((y1 - y0) / h),
                "inset": pct((pad + abs(by - ay) * h * 0.5) / (y1 - y0)),
                "tilt": round(math.degrees(math.atan2((by - ay) * h, (bx - ax) * w)), 1),
            }

strip = Image.open(SRC / "room-strip-light-tape.png")
strip = strip.crop(strip.getbbox())
alpha = strip.getchannel("A")
strip = photo(SRC / "room-strip-light-tape.png", "light").crop(Image.open(SRC / "room-strip-light-tape.png").getbbox())
strip.putalpha(alpha)
strip.resize((800, round(strip.height * 800 / strip.width)), Image.LANCZOS).save(DEST / "strip.webp", quality=90, method=6)
(ROOT / "src/lib/sample-room-spots.json").write_text(json.dumps(spots, indent=2) + "\n")
print(*(f"{p.name} {p.stat().st_size // 1024}K" for p in sorted(DEST.iterdir())), sep="\n")
