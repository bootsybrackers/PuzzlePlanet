#!/usr/bin/env python3
"""
Builds one chapter of Puzzle Planet from a spec: checks the level design against the game's
rules, generates each city's picture with Codex, writes the level folders, makes the chapter's
blurred map art and registers the map in maps.json.

    python3 tools/level-designer/build_chapter.py design/levels/specs/chapter_04.json [--check] [--only 3,7] [--redo 3]

--check   validate the spec and print the levels; generate and write nothing
--only    build just these levels (1-12, position in the chapter)
--redo    regenerate these levels' pictures even if they exist
--jobs N  pictures generated at once (default 4)

Pictures are cached in design/levels/generated/chapter_NN/ so a rerun only fills the gaps.
See tools/level-designer/README.md for the spec format and the design rules.
"""
import argparse
import concurrent.futures as futures
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LEVELS = os.path.join(ROOT, "Client/Assets/Resources/Levels")
MAPS_ART = os.path.join(ROOT, "Client/Assets/Resources/Images/Maps")
MAPS_JSON = os.path.join(ROOT, "Client/Assets/Resources/Config/maps.json")
CACHE = os.path.join(ROOT, "design/levels/generated")
HERE = os.path.dirname(os.path.abspath(__file__))
CODEX_DEFAULT = "/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex"

LEVELS_PER_CHAPTER = 12

# A level's mood: time of day, weather and (where the place has them) season. Each becomes
# words in the picture prompt; validate() makes sure a chapter mixes them.
# How the postcard is made: (opening of the prompt, how it is finished). Photos and painted
# or drawn postcards mix in every chapter.
MEDIUMS = {
    "photo": ("A photorealistic travel photograph",
              "Rich but natural colours, crisp detail from the foreground to the horizon so every part of the frame has distinct texture, sharp throughout."),
    "retro_photo": ("A vintage 1970s colour postcard photograph",
                    "Warm, slightly faded film colours with fine grain, still detailed from the foreground to the horizon."),
    "watercolour": ("A hand-painted watercolour illustration",
                    "Loose, luminous washes with fine ink linework picking out the buildings, richly detailed across the whole picture."),
    "gouache": ("A rich gouache painting in a storybook illustration style",
                "Bold, saturated colours and many small painted details, so every part of the picture is distinct."),
    "ink_wash": ("A pen-and-ink drawing with soft colour washes, like a page from a travel sketchbook",
                 "Lively hand-drawn lines, lots of architectural detail and gentle colour across the whole page."),
    "vintage_poster": ("A vintage mid-century travel poster illustration",
                       "Flat screen-printed colours and bold simplified shapes with plenty of detail and subtle paper grain."),
    "oil": ("An impressionist oil painting",
            "Visible, textured brushstrokes and glowing colour, detailed across the whole canvas."),
}
PHOTO_MEDIUMS = {"photo", "retro_photo"}

VIEWS = {
    "drone": "Low aerial drone view, the landmark in the upper-middle of the frame with the city around it",
    "helicopter": "High aerial view from a helicopter, the landmark in the upper-middle of the frame and the city spreading out to the horizon",
    "street": "Eye-level street view, as seen by a traveller standing on the ground, the landmark rising in the upper half of the frame with the street, buildings and life of the city filling the foreground",
}
TIMES = {
    "sunrise": "at sunrise, the low sun just above the horizon casting long soft shadows",
    "morning": "in fresh, clear mid-morning light",
    "midday": "at midday under a high, bright sun with crisp colours",
    "afternoon": "in warm afternoon light",
    "golden_hour": "at golden hour, warm low sunlight",
    "dusk": "at dusk in the blue hour, a deep blue sky with the city's lights just coming on",
    "night": "at night, the city glowing with lights under a dark blue sky",
}
WEATHER = {
    "clear": "a clear sky",
    "few_clouds": "a few fluffy white clouds",
    "dramatic_clouds": "dramatic towering clouds",
    "overcast": "a soft overcast sky with gentle, even light",
    "after_rain": "just after rain, wet glistening streets and clouds breaking up",
    "showers": "passing rain showers in the distance and a rainbow",
    "mist": "soft mist drifting through the scene",
    "haze": "a light warm haze in the air",
    "wind": "a windy day with fast-moving clouds",
    "light_snow": "light snow falling, rooftops dusted white",
}
SEASONS = {
    "spring": "in spring, trees in fresh blossom",
    "summer": "in summer, everything lush and green",
    "autumn": "in autumn, trees in red, orange and gold",
    "winter": "in winter, bare trees and crisp cold air",
    "wet_season": "in the tropical wet season, everything vivid green",
    "dry_season": "in the dry season, golden grass and dusty light",
}
SIZES = {(4, 3), (5, 3), (6, 3), (5, 4), (6, 4), (7, 4), (8, 4)}  # rows x columns the board fits
MAX_NAME = 14  # departures board destination tiles


# ─── Design rules ────────────────────────────────────────────────────────────

def default_moves(level, chapter):
    """A fair move budget from the board and its blockers; specs may override it."""
    tiles = level["rows"] * level["columns"]
    moves = tiles * 3.6 + 6                       # 4x3 -> 50, 5x3 -> 60, 6x4 -> 90, 8x4 -> 121
    moves *= {"easy": 1.15, "medium": 1.0, "hard": 0.85, "boss": 0.95}[level["difficulty"]]
    if level["holes"] == 1:
        moves *= 1.15                             # one hole: far fewer slides available
    if level.get("ice_rows"):
        moves *= 1.10                             # two phases
    if level.get("locked_tiles"):
        moves *= 1.05
    moves *= max(0.9, 1 - 0.02 * (chapter - 3))   # later chapters a little tighter
    return int(5 * round(moves / 5))


def validate(spec):
    errors = []
    chapter = spec["chapter"]
    levels = spec["levels"]
    if len(levels) != LEVELS_PER_CHAPTER:
        errors.append(f"chapter has {len(levels)} levels, needs {LEVELS_PER_CHAPTER}")
    if not 1 <= spec.get("map_art_level", 0) <= len(levels):
        errors.append("map_art_level must be a level's position (1-12)")
    for i, lv in enumerate(levels, 1):
        where = f"level {i} ({lv.get('name', '?')})"
        for key in ("name", "country", "fact", "subject", "rows", "columns", "holes", "difficulty", "medium", "view", "time", "weather"):
            if key not in lv:
                errors.append(f"{where}: missing {key}")
        if errors:
            continue
        r, c = lv["rows"], lv["columns"]
        if (r, c) not in SIZES:
            errors.append(f"{where}: {r}x{c} isn't a supported board size {sorted(SIZES)}")
        if len(lv["name"]) > MAX_NAME:
            errors.append(f"{where}: name longer than {MAX_NAME} letters won't fit the departures board")
        if len(lv["country"]) != 2 or not lv["country"].isupper():
            errors.append(f"{where}: country must be an ISO alpha-2 code like 'JP'")
        if len(lv["fact"]) > 110:
            errors.append(f"{where}: fact is {len(lv['fact'])} characters; keep it under 110 for the postcard")
        if lv["holes"] not in (1, 2):
            errors.append(f"{where}: holes must be 1 or 2")
        if lv["medium"] not in MEDIUMS:
            errors.append(f"{where}: medium must be one of {list(MEDIUMS)}")
        if lv["view"] not in VIEWS:
            errors.append(f"{where}: view must be one of {list(VIEWS)}")
        if lv["time"] not in TIMES:
            errors.append(f"{where}: time must be one of {list(TIMES)}")
        if lv["weather"] not in WEATHER:
            errors.append(f"{where}: weather must be one of {list(WEATHER)}")
        if lv.get("season") and lv["season"] not in SEASONS:
            errors.append(f"{where}: season must be one of {list(SEASONS)} (or left out)")
        if lv["difficulty"] not in ("easy", "medium", "hard", "boss"):
            errors.append(f"{where}: difficulty must be easy, medium, hard or boss")
        ice = lv.get("ice_rows", [])
        locks = lv.get("locked_tiles", [])
        if ice:
            if lv["holes"] != 2:
                errors.append(f"{where}: ice needs 2 holes (one per section)")
            if sorted(ice) != list(range(min(ice), max(ice) + 1)):
                errors.append(f"{where}: ice rows must be one contiguous block")
            if min(ice) != 0 and max(ice) != r - 1:
                errors.append(f"{where}: ice must cover the top or the bottom rows")
            if r - len(ice) < 2:
                errors.append(f"{where}: leave at least 2 rows without ice")
            if any(not 0 <= x < r for x in ice):
                errors.append(f"{where}: ice row out of range")
        if locks:
            if ice:
                errors.append(f"{where}: don't mix locks and ice in one level")
            cells = {(t["row"], t["column"]) for t in locks}
            if len(cells) != len(locks):
                errors.append(f"{where}: duplicate locked tile")
            if any(not (0 <= a < r and 0 <= b < c) for a, b in cells):
                errors.append(f"{where}: locked tile outside the board")
            if len(locks) > (r * c) // 4:
                errors.append(f"{where}: at most a quarter of the tiles may be locked")
            # Locks open once 4 tiles are in place, so enough free tiles must be able to move.
            if r * c - len(locks) - lv["holes"] < 6:
                errors.append(f"{where}: too few free tiles around the locks")
        if lv["difficulty"] == "boss" and i != LEVELS_PER_CHAPTER:
            errors.append(f"{where}: only the chapter's last level is the boss")
    # Variety: a chapter shouldn't look like twelve copies of one photo shoot.
    if not errors:
        times = [lv["time"] for lv in levels]
        weathers = [lv["weather"] for lv in levels]
        seasons = {lv["season"] for lv in levels if lv.get("season")}
        busiest = max(set(times), key=times.count)
        if times.count(busiest) > 3:
            errors.append(f"variety: {times.count(busiest)} levels are '{busiest}'; use each time of day at most 3 times")
        if len(set(times)) < 5:
            errors.append(f"variety: only {len(set(times))} times of day; use at least 5")
        if len(set(weathers)) < 5:
            errors.append(f"variety: only {len(set(weathers))} kinds of weather; use at least 5")
        mediums = [lv["medium"] for lv in levels]
        photos = sum(m in PHOTO_MEDIUMS for m in mediums)
        painted = {m for m in mediums if m not in PHOTO_MEDIUMS}
        if photos < 4 or len(mediums) - photos < 4 or len(painted) < 3:
            errors.append(f"variety: {photos} photos and {len(mediums) - photos} painted/drawn postcards in "
                          f"{len(painted)} styles; use at least 4 of each, the painted ones in 3+ styles")
        views = [lv["view"] for lv in levels]
        if views.count("street") < 4 or len(views) - views.count("street") < 4:
            errors.append(f"variety: {views.count('street')} street views; use at least 4 street and 4 aerial (drone/helicopter)")
        if len(seasons) < 2:
            errors.append("variety: show at least 2 seasons where the places have them")
        for a, b in zip(levels, levels[1:]):
            if (a["time"], a["weather"]) == (b["time"], b["weather"]):
                errors.append(f"variety: {a['name']} and {b['name']} are back to back with the same light and weather")
    return errors


# ─── Pictures ────────────────────────────────────────────────────────────────

def mood(lv):
    parts = [TIMES[lv["time"]], WEATHER[lv["weather"]]]
    if lv.get("season"):
        parts.append(SEASONS[lv["season"]])
    if lv.get("mood_detail"):
        parts.append(lv["mood_detail"])
    text = ", ".join(parts)
    return text[0].upper() + text[1:]


def picture_prompt(spec, lv):
    style = open(os.path.join(HERE, "style.md")).read().split("<!-- prompt -->")[1].strip()
    return style.replace("{city}", lv["name"]).replace("{country}", spec["country_names"].get(lv["country"], lv["country"])) \
                .replace("{subject}", lv["subject"]).replace("{mood}", mood(lv)).replace("{view}", VIEWS[lv["view"]]) \
                .replace("{medium}", MEDIUMS[lv["medium"]][0]).replace("{finish}", MEDIUMS[lv["medium"]][1])


def generate_picture(codex, prompt, out_png, log_path):
    """One Codex run: generate with its image tool, copy the result to out_png."""
    work = tempfile.mkdtemp(prefix="leveldesign-")
    instruction = (
        "Generate exactly one image with your built-in image generation tool, portrait 1024x1536. "
        "Then copy the generated PNG into the current folder as picture.png and reply with only its path. "
        "Don't write any code or change anything else.\n\nImage: " + prompt
    )
    with open(log_path, "w") as log:
        result = subprocess.run(
            [codex, "exec", "--skip-git-repo-check", "-s", "workspace-write", "-C", work, instruction],
            stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, timeout=900)
    produced = os.path.join(work, "picture.png")
    if result.returncode != 0 or not os.path.exists(produced):
        raise RuntimeError(f"codex produced no picture (see {log_path})")
    w, h = image_size(produced)
    if (w, h) != (1024, 1536):
        # Resize to the game's size; sips keeps it simple and lossless enough for photos.
        subprocess.run(["sips", "-z", "1536", "1024", produced], check=True, capture_output=True)
    shutil.move(produced, out_png)
    shutil.rmtree(work, ignore_errors=True)


def image_size(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path],
                         capture_output=True, text=True, check=True).stdout
    vals = [int(line.split()[-1]) for line in out.splitlines() if "pixel" in line]
    return vals[0], vals[1]


# ─── Writing into the project ────────────────────────────────────────────────

def level_json(level_id, lv, moves):
    # Same keys and order as the Level Editor writes (JsonUtility, 4-space indent).
    conf = {
        "id": level_id,
        "rows": lv["rows"],
        "columns": lv["columns"],
        "moves": moves,
        "holes": lv["holes"],
        "name": lv["name"],
        "game_mode": "slide",
        "locked_tiles": [{"row": t["row"], "column": t["column"]} for t in lv.get("locked_tiles", [])],
        "ice_rows": lv.get("ice_rows", []),
        "country": lv["country"],
        "fact": lv["fact"],
    }
    return json.dumps(conf, indent=4, ensure_ascii=False)


def register_map(spec, first_id):
    with open(MAPS_JSON) as f:
        data = json.load(f)
    entry = {"id": spec["chapter"], "name": spec["name"], "startLevel": first_id,
             "endLevel": first_id + LEVELS_PER_CHAPTER - 1, "theme": ""}
    maps = [m for m in data["maps"] if m["id"] != spec["chapter"]] + [entry]
    data["maps"] = sorted(maps, key=lambda m: m["id"])
    with open(MAPS_JSON, "w") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--redo", default="", help="levels (1-12) to regenerate, or 'all'")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--codex", default=os.environ.get("CODEX_BIN", CODEX_DEFAULT))
    args = ap.parse_args()

    spec = json.load(open(args.spec))
    errors = validate(spec)
    if errors:
        print("Spec has problems:\n  " + "\n  ".join(errors))
        sys.exit(1)

    chapter = spec["chapter"]
    first_id = (chapter - 1) * LEVELS_PER_CHAPTER + 1
    only = {int(x) for x in args.only.split(",") if x}
    redo = set(range(1, LEVELS_PER_CHAPTER + 1)) if args.redo == "all" else {int(x) for x in args.redo.split(",") if x}
    cache = os.path.join(CACHE, f"chapter_{chapter:02d}")
    os.makedirs(cache, exist_ok=True)

    plan = []
    for i, lv in enumerate(spec["levels"], 1):
        moves = lv.get("moves") or default_moves(lv, chapter)
        plan.append((i, first_id + i - 1, lv, moves))
        blockers = (f"ice {lv['ice_rows']}" if lv.get("ice_rows") else
                    f"{len(lv['locked_tiles'])} locks" if lv.get("locked_tiles") else "-")
        print(f"  {first_id + i - 1:>3} {lv['name']:<14} {lv['rows']}x{lv['columns']}  holes {lv['holes']}  "
              f"moves {moves:>3}  {lv['difficulty']:<6} {blockers:<16} {lv['medium']:<14} {lv['view']:<10} {lv['time']}, {lv['weather']}"
              + (f", {lv['season']}" if lv.get("season") else ""))
    if args.check:
        return

    if not os.path.exists(args.codex):
        sys.exit(f"Codex CLI not found at {args.codex} (set CODEX_BIN)")

    todo = [(i, lid, lv) for i, lid, lv, _ in plan
            if (not only or i in only) and (i in redo or not os.path.exists(os.path.join(cache, f"level{lid}.png")))]
    print(f"Generating {len(todo)} picture(s) with Codex, {args.jobs} at a time...")
    failed = []

    def job(item):
        i, lid, lv = item
        start = time.time()
        generate_picture(args.codex, picture_prompt(spec, lv), os.path.join(cache, f"level{lid}.png"),
                         os.path.join(cache, f"level{lid}.log"))
        return f"  level {lid} {lv['name']}: {time.time() - start:.0f}s"

    with futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        running = {pool.submit(job, item): item for item in todo}
        for done in futures.as_completed(running):
            i, lid, lv = running[done]
            try:
                print(done.result(), flush=True)
            except Exception as e:  # keep going; report at the end
                failed.append(lid)
                print(f"  level {lid} {lv['name']}: FAILED {e}", flush=True)

    for i, lid, lv, moves in plan:
        if only and i not in only:
            continue
        picture = os.path.join(cache, f"level{lid}.png")
        if not os.path.exists(picture):
            continue
        folder = os.path.join(LEVELS, f"level{lid}")
        os.makedirs(folder, exist_ok=True)
        # (a redone picture replaces the installed one)
        shutil.copyfile(picture, os.path.join(folder, f"level{lid}.png"))
        with open(os.path.join(folder, f"level{lid}.json"), "w") as f:
            f.write(level_json(lid, lv, moves))

    hero = os.path.join(cache, f"level{first_id + spec['map_art_level'] - 1}.png")
    if os.path.exists(hero):
        subprocess.run(["swift", os.path.join(HERE, "blur.swift"), hero,
                        os.path.join(MAPS_ART, f"map_{chapter}.png"), "14"], check=True)
    if all(os.path.exists(os.path.join(LEVELS, f"level{lid}", f"level{lid}.png")) for _, lid, _, _ in plan):
        register_map(spec, first_id)
        print(f"Chapter {chapter} '{spec['name']}' registered as map {chapter} (levels {first_id}-{first_id + 11}).")
    else:
        print(f"Chapter {chapter} not registered yet: some levels have no picture. Rerun to fill the gaps.")
    if failed:
        print(f"Failed: levels {failed}. Rerun the same command to retry them.")
        sys.exit(2)


if __name__ == "__main__":
    main()
