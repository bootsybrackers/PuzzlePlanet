# Level designer

Makes whole chapters of Puzzle Planet: 12 cities, each a level with a Codex-generated
picture, a board design and a postcard fact, plus the chapter's map art and its entry in
`maps.json`. The `level-designer` agent (`.claude/agents/level-designer.md`) writes the specs
and runs this; you can also run it yourself.

```bash
python3 tools/level-designer/build_chapter.py design/levels/specs/chapter_04.json --check   # validate, print the levels
python3 tools/level-designer/build_chapter.py design/levels/specs/chapter_04.json           # generate and install
python3 tools/level-designer/build_chapter.py design/levels/specs/chapter_04.json --redo 5  # new picture for level 5
```

- **Input:** the chapter plan in `design/levels/World_Puzzle_Game_Chapters.txt` and one spec per
  chapter in `design/levels/specs/chapter_NN.json`.
- **Pictures:** each one is a `codex exec` run of the ChatGPT app's Codex CLI, using its built-in
  image tool. That takes about a minute per picture; 4 run at once. They are cached in
  `design/levels/generated/` (git-ignored), so a rerun only fills the gaps. The style and the
  prompt are in [style.md](style.md).
- **Output:** chapter *N* holds levels `(N-1)*12+1` to `N*12` in
  `Client/Assets/Resources/Levels/levelX/` (the picture plus the level JSON), the map art in
  `Client/Assets/Resources/Images/Maps/map_N.png` (the hero level's picture, blurred), and map
  *N* in `Client/Assets/Resources/Config/maps.json`. The map is only registered once all 12
  levels have a picture. Unity imports everything when it next gets focus.

## Spec

```json
{
  "chapter": 4,
  "name": "Asian Wonders",
  "map_art_level": 1,
  "country_names": { "JP": "Japan" },
  "levels": [
    {
      "name": "Tokyo", "country": "JP",
      "rows": 4, "columns": 3, "holes": 2, "difficulty": "easy",
      "subject": "Tokyo Tower in the middle distance with Mount Fuji faint on the horizon",
      "medium": "watercolour", "view": "drone", "time": "morning", "weather": "few_clouds", "season": "spring",
      "mood_detail": "cherry blossom trees all around the tower",
      "fact": "On clear days you can see Mount Fuji from Tokyo, more than 100 km away!",
      "locked_tiles": [{ "row": 0, "column": 1 }],
      "ice_rows": [0, 1],
      "moves": 55
    }
  ]
}
```

`season`, `mood_detail`, `locked_tiles`, `ice_rows` and `moves` are optional.

| Picture | Values |
|---|---|
| `medium` | photos: `photo`, `retro_photo`; painted/drawn: `watercolour`, `gouache`, `ink_wash`, `vintage_poster`, `oil` |
| `view` | `drone`, `helicopter`, `street` |
| `time` | `sunrise`, `morning`, `midday`, `afternoon`, `golden_hour`, `dusk`, `night` |
| `weather` | `clear`, `few_clouds`, `dramatic_clouds`, `overcast`, `after_rain`, `showers`, `mist`, `haze`, `wind`, `light_snow` |
| `season` | `spring`, `summer`, `autumn`, `winter`, `wet_season`, `dry_season` |

The words each value adds to the prompt are in `build_chapter.py` (`MEDIUMS`, `VIEWS`, `TIMES`,
`WEATHER`, `SEASONS`). Without `moves`, the budget comes from the
board size, holes, blockers, difficulty and chapter (`default_moves` in the script).

## Design rules (checked by `--check`)

| | |
|---|---|
| Board sizes | 4x3, 5x3, 6x3, 5x4, 6x4, 7x4, 8x4 (rows x columns) |
| Holes | 1 or 2. One hole is much harder: few tiles can move at a time |
| Ice | one block of rows at the top or bottom, at least 2 rows free, needs 2 holes. The iced rows unfreeze once the rest is solved |
| Locks | at most a quarter of the tiles, never with ice in the same level. Locks open once 4 tiles are in place |
| Names | at most 14 letters (the departures board) |
| Facts | under 110 characters, about something in the picture, child-friendly, end with "!" |
| Boss | only the last level of a chapter |
| Mediums | at least 4 photos and 4 painted/drawn postcards per chapter, the painted ones in 3+ styles |
| Views | at least 4 street and 4 aerial (drone or helicopter) per chapter |
| Light and weather | each time of day at most 3 times per chapter, at least 5 different times and 5 kinds of weather, at least 2 seasons, never the same light and weather twice in a row |

A chapter's 12 levels follow an arc: an easy opener, medium and hard levels with an easy
breather every 3-4 levels, a 1-hole level or two, and a big (7x4 or 8x4) boss to finish. Each
chapter has 2-3 ice levels and 2-4 lock levels; rotate which blocker the boss uses.

## Checking difficulty

`simulate.py` plays every level with a bot, the same way the game sets the board up, and
prints the pass rate for a skilled, an average and a casual player (0%, 15% and 30% of their
moves wasted):

```
python3 tools/level-designer/simulate.py --chapter 4          # 10 runs per level
python3 tools/level-designer/simulate.py --levels 37-84 --runs 50 --streak
```

The bot solves the way people learn to: tile by tile, row by row, the last two rows column by
column. Compare a new chapter with chapters 1-3 rather than reading the numbers as real pass
rates. With 10 runs a level's rate is good to about ±15%; use `--runs 50` before retuning moves.
A `stuck` count means a scramble couldn't be won at all (the locks walled the holes in); the
game now scrambles again when that happens, so it should stay empty.

`--tune design/levels/specs/chapter_NN.json ... --runs 200` sets each level's `moves` in the
specs from the average player's results. Streaks are part of it: streak 2 gives +20 moves and
streak 3 also a free swap, so the script follows players from level 1 to see how many arrive
on each streak. A level's first-try pass rate, streaks included, should be 90% for easy
levels, 70% medium, 50% hard and 30% for the boss (`TARGETS`). A lost level is replayed with
no streak, so the no-streak pass rate stays at least half the target (`RETRY_FLOOR`). Pass
every chapter from the first one you change to the last, then rebuild them to install the
moves. `--streak 0-3` plays the plain report on a given streak.
