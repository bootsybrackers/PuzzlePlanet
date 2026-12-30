# Art director tools

Used by the `art-director` agent (`.claude/agents/art-director.md`), which keeps the style
guide in `design/art/STYLE.md` and writes reviews to `design/art/reviews/`.

`sheet.py` makes contact sheets of the game's art, each image on a checkerboard with its
pixel size, and font specimens:

```
python3 tools/art-director/sheet.py list        # groups: kit, icons, effects, logos, maps, fonts, screens, levels:N
python3 tools/art-director/sheet.py all         # every group -> design/art/sheets/<group>.png
python3 tools/art-director/sheet.py "Client/Assets/UI/Sprites/Kit/btn_*.png" --name buttons
```

Put in-game screenshots (Game view at 390x844, or a phone) in `design/art/screens/` for the
`screens` sheet. Sheets and screenshots are not in git. Needs Google Chrome
(`CHROME=/path` to override).
