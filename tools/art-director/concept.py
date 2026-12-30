#!/usr/bin/env python3
"""Concept images with Codex, to show what a style direction would look like.

    python3 tools/art-director/concept.py concepts.json [--only menu,win] [--jobs 3]

concepts.json is a list of concepts:

    [{"name": "menu_3d",
      "size": "portrait",                       # portrait 1024x1536, square 1024x1024, landscape 1536x1024
      "refs": ["design/art/screens/menu.png"],  # optional reference images (paths from the repo root)
      "prompt": "Restyle this mobile game screen ... keep the layout and text ..."}]

Each image goes to design/art/concepts/<name>.png with a .log next to it (not in git). With a
reference screenshot, Codex edits that image, so the layout stays recognisable: say in the
prompt what to keep (layout, text, colours) and what to change. Concepts are mood pictures,
not assets: the real UI comes from kit.mjs.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "design", "art", "concepts")
DEFAULT_CODEX = "/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex"
SIZES = {"portrait": "portrait 1024x1536", "square": "square 1024x1024", "landscape": "landscape 1536x1024"}


def generate(codex, concept):
    name = concept["name"]
    out_png, log_path = os.path.join(OUT, f"{name}.png"), os.path.join(OUT, f"{name}.log")
    refs = [os.path.join(ROOT, r) for r in concept.get("refs", [])]
    for r in refs:
        if not os.path.exists(r):
            return name, f"missing reference {r}"
    work = tempfile.mkdtemp(prefix="artdirector-")
    attach = ("Use the attached image(s) as the reference: edit them, keeping what the prompt says to keep. "
              if refs else "")
    instruction = (
        f"Generate exactly one image with your built-in image generation tool, {SIZES[concept.get('size', 'portrait')]}. "
        + attach +
        "Then copy the generated PNG into the current folder as concept.png and reply with only its path. "
        "Don't write any code or change anything else.\n\nImage: " + concept["prompt"]
    )
    cmd = [codex, "exec", "--skip-git-repo-check", "-s", "workspace-write", "-C", work]
    for r in refs:
        cmd += ["-i", r]
    cmd += ["--", instruction]                 # -i takes several files: end it before the prompt
    with open(log_path, "w") as log:
        result = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, timeout=900)
    produced = os.path.join(work, "concept.png")
    if result.returncode != 0 or not os.path.exists(produced):
        return name, f"no image (see {os.path.relpath(log_path, ROOT)})"
    shutil.move(produced, out_png)
    shutil.rmtree(work, ignore_errors=True)
    return name, os.path.relpath(out_png, ROOT)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("file", help="JSON list of concepts")
    ap.add_argument("--only", default="", help="comma-separated concept names")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--codex", default=os.environ.get("CODEX_BIN", DEFAULT_CODEX))
    args = ap.parse_args()

    concepts = json.load(open(args.file))
    only = {n for n in args.only.split(",") if n}
    concepts = [c for c in concepts if not only or c["name"] in only]
    os.makedirs(OUT, exist_ok=True)
    failed = 0
    with ThreadPoolExecutor(args.jobs) as pool:
        for name, result in pool.map(lambda c: generate(args.codex, c), concepts):
            print(f"  {name:<24} {result}", flush=True)
            failed += not result.endswith(".png")
    sys.exit(2 if failed else 0)


if __name__ == "__main__":
    main()
