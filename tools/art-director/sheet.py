#!/usr/bin/env python3
"""Contact sheets of the game's art, for reviewing it side by side.

    python3 tools/art-director/sheet.py list              # the asset groups and their counts
    python3 tools/art-director/sheet.py kit               # one group -> design/art/sheets/kit.png
    python3 tools/art-director/sheet.py all               # every group
    python3 tools/art-director/sheet.py levels:4          # chapter 4's level pictures
    python3 tools/art-director/sheet.py "Client/Assets/UI/Sprites/Kit/icon_*.png" --name icons

Each image is drawn on a checkerboard (so transparency and stray halos show) with its file
name and pixel size. Fonts get a specimen. Needs Google Chrome (CHROME=/path to override).
"""
import argparse
import glob
import html
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(ROOT, "Client", "Assets")
OUT = os.path.join(ROOT, "design", "art", "sheets")
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def chapters():
    maps = json.load(open(os.path.join(ASSETS, "Resources", "Config", "maps.json")))
    return maps if isinstance(maps, list) else maps.get("maps", [])


def group_files(name):
    """The files of a named group, or of a glob relative to the repo."""
    a = lambda *p: os.path.join(ASSETS, *p)
    if name.startswith("levels:"):
        m = next(m for m in chapters() if str(m["id"]) == name.split(":")[1])
        return [a("Resources", "Levels", f"level{i}", f"level{i}.png") for i in range(m["startLevel"], m["endLevel"] + 1)]
    groups = {
        "kit": lambda: sorted(glob.glob(a("UI", "Sprites", "Kit", "*.png"))),
        "icons": lambda: sorted(glob.glob(a("UI", "Sprites", "Kit", "icon_*.png")) + glob.glob(a("UI", "Sprites", "Kit", "coin*.png"))),
        "effects": lambda: sorted(glob.glob(a("Resources", "Images", "Effects", "*.png")) + glob.glob(a("Resources", "Images", "chains*.png"))),
        "logos": lambda: sorted(glob.glob(a("Resources", "Images", "*logo*.png"))),
        "maps": lambda: sorted(glob.glob(a("Resources", "Images", "Maps", "*.png")),
                               key=lambda p: int(os.path.basename(p)[4:-4]) if os.path.basename(p)[4:-4].isdigit() else 0),
        "fonts": lambda: sorted(glob.glob(a("UI", "Fonts", "*.ttf")) + glob.glob(a("UI", "Fonts", "*.otf"))),
        "screens": lambda: sorted(glob.glob(os.path.join(ROOT, "design", "art", "screens", "*.png"))),
    }
    if name in groups:
        return groups[name]()
    return sorted(glob.glob(os.path.join(ROOT, name)))


def all_groups():
    return ["kit", "effects", "logos", "maps", "fonts", "screens"] + [f"levels:{m['id']}" for m in chapters()]


def size_of(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path], capture_output=True, text=True).stdout
    vals = [int(l.split(":")[1]) for l in out.splitlines() if "pixel" in l]
    return tuple(vals) if len(vals) == 2 else (0, 0)


def render(files, out_png, title, cell, cols):
    rel = lambda p: os.path.relpath(p, ROOT)
    cards = []
    for i, f in enumerate(files):
        label = html.escape(os.path.basename(f))
        if f.endswith((".ttf", ".otf")):
            cards.append(f"""<div class="card font"><style>@font-face{{font-family:f{i};src:url('file://{f}')}}</style>
              <div style="font-family:f{i}" class="spec"><b>Puzzle Planet</b><br>AaBbCc 0123456789<br>
              <span class="small">The quick brown fox jumps over the lazy dog</span></div>
              <div class="label">{label}</div></div>""")
            continue
        w, h = size_of(f)
        cards.append(f"""<div class="card"><div class="img"><img src="file://{f}"></div>
            <div class="label">{label}<br><span>{w}×{h}</span></div></div>""")
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>
      body {{ margin:0; padding:14px; background:#1d1f24; color:#eee; font:12px -apple-system,sans-serif; }}
      h1 {{ font-size:15px; margin:0 0 10px; font-weight:600 }}
      .grid {{ display:grid; grid-template-columns:repeat({cols}, {cell}px); gap:10px; }}
      .card {{ background:#2a2d33; border-radius:6px; padding:6px; }}
      .img {{ height:{cell - 12}px; display:flex; align-items:center; justify-content:center; border-radius:4px;
              background: conic-gradient(#bbb 25%, #888 0 50%, #bbb 0 75%, #888 0) 0 0/16px 16px; }}
      .img img {{ max-width:100%; max-height:100%; image-rendering:auto; }}
      .label {{ margin-top:5px; line-height:1.3; word-break:break-all }} .label span {{ color:#9aa }}
      .font {{ grid-column: span 2 }} .spec {{ background:#fff; color:#17325C; padding:10px; border-radius:4px;
              font-size:28px; line-height:1.2 }} .spec .small {{ font-size:15px }}
    </style></head><body><h1>{html.escape(title)} · {len(files)} files</h1><div class="grid">{''.join(cards)}</div></body></html>"""
    rows = -(-sum(2 if f.endswith((".ttf", ".otf")) else 1 for f in files) // cols)
    width = 28 + cols * cell + (cols - 1) * 10
    height = 60 + rows * (cell + 50)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as t:
        t.write(page)
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                    "--virtual-time-budget=10000", f"--window-size={width},{height}", f"--screenshot={out_png}",
                    f"file://{t.name}"], capture_output=True)
    os.unlink(t.name)
    print(f"{rel(out_png)}  ({len(files)} files)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", nargs="+", help="list, all, a group name, levels:N, or a glob")
    ap.add_argument("--name", help="output name for a glob")
    ap.add_argument("--cell", type=int, help="cell width in px (default: 150, 220 for pictures)")
    ap.add_argument("--cols", type=int, default=0)
    args = ap.parse_args()

    if args.what == ["list"]:
        for g in all_groups():
            print(f"  {g:<10} {len(group_files(g)):>3} files")
        print("  (screens = in-game screenshots you put in design/art/screens/)")
        return
    os.makedirs(OUT, exist_ok=True)
    for what in (all_groups() if args.what == ["all"] else args.what):
        files = group_files(what)
        if not files:
            print(f"{what}: no files", file=sys.stderr)
            continue
        pictures = what.startswith("levels") or what in ("maps", "screens")
        cell = args.cell or (220 if pictures else 150)
        cols = args.cols or (6 if pictures else 8)
        name = args.name or what.replace(":", "_")
        render(files, os.path.join(OUT, f"{name}.png"), what, cell, cols)


if __name__ == "__main__":
    main()
