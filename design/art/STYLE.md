# Puzzle Planet style guide

**Status: confirmed by the user, 2026-12-30.** This is the standard new art and art reviews are
held to. It is built from what the game already does (`design/kit/kit.mjs`, `UIColors.cs`, the
UI Kit builders, the screens in `design/art/screens/`), the decisions in `design/PLAN.md`, and
the user's direction: **a chunky, dimensional 3D look with real depth on buttons and cards.**
Concept pictures of the look are in `design/art/concepts/` (mood only; not in git).

The look in one line: **bright, chunky, toy-like travel game. Candy buttons that stand up off
the screen, navy-outlined slabs for containers, a black airport board, and the city postcards
as the hero.** Both logos (`puzzle_planet_logo`, `app_store_logo`) already have this look; use
them as the reference.

---

## 1. Palette

All values are sRGB hex. "Kit" means it is baked into a sprite in `kit.mjs`; "UIColors" means
the constant in `Client/Assets/Scripts/UI/Kit/UIColors.cs`.

### Ink (outlines, text, shadows)

| Name | Hex | Role | Source |
|---|---|---|---|
| Navy | `#17325C` | Every container outline (3-4px), solid navy extrusion under slabs, pills and badges, text stroke and title shadow, dark body text, scene fades | UIColors.Navy, kit `NAVY` |
| Navy dark | `#0E2240` | Extrusion under the navy panel, dims | UIColors.NavyDark |
| Text muted | `#3A5478` | Secondary text on white | UIColors.TextMuted |
| Text subtle | `#5F7088` | Captions on white | UIColors.TextSubtle |
| Soft shadow | `rgba(23,50,92,.2-.4)` | Blurred contact shadow under raised parts | kit |
| Dim | Navy dark at 55% (in game) / 70% (menus) | Full-screen dim behind overlay cards | builders |

### Button colours

| Colour | Face gradient top / mid / bottom | Inner bottom | Edge = label shadow | Used for |
|---|---|---|---|---|
| Green | `#7CF06A` / `#3DDC6A` / `#2BBF55` | `#23A247` | `#1C9A44` | Go forward: Play, Continue, Next map, buy moves |
| Yellow | `#FFE98A` / `#FFC83D` / `#F2A500` | `#D48A00` | `#C07800` | Secondary actions and boosters: Postcards, Peek, Free move, the moves card, the selected tab |
| Red | `#FFA8A0` / `#FF6F6F` / `#E9505E` | `#C83A4C` | `#B02E42` | Back, Give up |
| Blue | `#8FD8FF` / `#3FB2F0` / `#2392D6` | `#1A78B5` | `#13659C` | Neutral confirm (EOC "Okidoki!"), unlocked tabs |
| Purple | `#C3A2FF` / `#9566EC` / `#7446D6` | `#5E33B8` | `#4E28A0` | Unlocked tabs (alternating with blue); otherwise reserved |
| Grey (disabled) | `#E4EAF1` / `#C9D3DE` / `#AEBBCA` | `#97A6B8` | `#7F8EA1` | Disabled buttons (new) |

Flat brand colours for text and plain images: Yellow `#FFC83D`, Green `#3DDC6A`, Red `#FF6F6F`,
Blue `#2FA4E7` (UIColors).

### Surfaces

| Name | Hex | Role |
|---|---|---|
| White | `#FFFFFF` → `#F2F6FB` | Card and plaque faces (top to bottom) |
| Slab inner band | `#D6E1EE` | 8px inner bottom band on white slabs |
| Plaque edge | `#B9C8D8` | Edge under white pills (`pill_white`) |
| Postcard paper / cream | `#FFFDF6` | Postcard back, splash background, concept backdrops |
| Cream (icon disc) | `#FFF4D0`, inner bottom `#F2D98A` | Booster icon disc |
| Sky | `#8FC6EA` | Behind the map art before it loads |
| Navy panel | `#22447A` → `#17325C`, track `#2A4A7A` | Next-map panel and progress track |

### Locked, empty, dividers

| Name | Hex | Role |
|---|---|---|
| Locked grey | `#9AACC0` | Lock icons, dashed locked ring |
| Locked fill | `#EEF3F8` | Locked reward disc |
| Divider | `#DCE4EE` | Dividers, grey streak connector |
| Locked tab | `#C9D3DE` fill, `#4A5A70` lock and text | Locked map tabs, locked booster badge |
| Dashed slot | line `#B9C8D8`, fill `#F3F7FB` (grey); line `#FF6F6F`, fill `#FFF1EF` (next stop) | Postcard grid slots |

### Departures board and game board

| Name | Hex | Role |
|---|---|---|
| Board screen / board well | `#0D0F12` | Departures face, and the game board's well that holes show through |
| Row | `#16181C` | Board rows |
| Flap tile | `#2C2F36` top, `#1E2025` bottom, `#050506` split line | Split-flap tiles |
| Divider | `#2A2D33` | Board rules |
| Label | `#8A909C` | Column labels, not-yet rows |
| Board text | `#E6E8EC` | Neutral letters |
| Landed | `#4BE36A` | Landed rows, landing lights, x/12 count |
| Boarding | `#FFC83D` | The next level's row, header, plane and lock icons |
| Off | `#3A3E46` | Unlit lights |
| Metal frame | `#E3E7EC` / `#B7BEC8` / `#9AA2AD`, hanger `#8E959F`-`#DDE1E7` | Brushed-metal frame and rods |

### Rewards

| Name | Hex | Role |
|---|---|---|
| Gold | gradient `#FFE98A` / `#FFC83D` / `#F2A500`, inner `#D48A00` | Reward discs, token, padlock body, yellow tile |
| Gold glow | `rgba(255,233,138,.8-.9)` | Glow around earned / newly unlocked rewards |
| Coin | `#FFFFFF` highlight, `#FFC83D` / `#F0A400`, inner `#D48A00`, navy rim | `coin_outlined`, the only coin |
| Postcard ink | `#2A3A8C` | Handwriting (Caveat) on postcards |

**Near-duplicates to merge:** green `#3DDC6A` vs landed `#4BE36A`; blue `#2FA4E7` vs `#3FB2F0`;
red `#FF6F6F` vs `#FF6B6B` (in `icon_postcards`); three muted navies (`#3A5478`, `#4A5A70`,
`#5F7088`); dim `#0E1C34` vs Navy dark `#0E2240`; `DeparturesView.Amber/Green/Grey` repeat
`UIColors` values; the builders' `Cream` repeats `PostcardPaper`.

## 2. Depth language

### The height rule

**How high a thing sits tells the player what it is.**

| Height | What | How it looks |
|---|---|---|
| **Raised, no outline** | Anything you tap: buttons, tabs, the moves card | Candy body, extruded edge in its own darker colour (style C) |
| **Raised slab, navy outline** | Containers and information: cards, panels, pills, chips, badges, reward discs | Navy outline, solid navy extrusion |
| **Sunken** | Locked things, empty slots, tracks, the board well | Dark inner shadow along the top, no edge below |
| **Flat** | Paper: the postcard face, stamps, postmark | No gloss, no bevel; only the card it sits on has depth |

An outline means "not a button". Never put a navy outline on something tappable, and never put
a button body on something that isn't.

### The parts of a raised element

Lighting always comes from the top. Every raised element is built from the same layers, top to
bottom (all values in design px on the 390x844 artboard):

1. **Face:** a vertical three-stop gradient, light at the top (`BUTTON_COLORS.grad`).
2. **Top rim:** a thin bright edge, `inset 0 3px 0 rgba(255,255,255,.55)` on big parts, 2px on
   medium and small ones.
3. **Gloss band:** `GLOSS(0.7, '34%', '7%')`, a soft white band starting 4px from the top.
4. **Inner bottom shade:** `inset 0 -Npx 0 <inner colour>`, the face's own thickness.
5. **Edge (extrusion):** `0 Npx 0 <edge colour>`, solid, no blur.
6. **Contact shadow:** soft navy, `0 (edge+6)px (edge+4)px rgba(23,50,92,.25-.35)`.

### Buttons (`button()` in kit.mjs)

No outline (style C). The label sits on the face.

| | Big (h78, r22) | Medium (h56, r18) |
|---|---|---|
| Top rim | 3px white 55% | 2px white 55% |
| Gloss | yes, every colour (including green) | yes |
| Inner bottom | 8 | 6 |
| Edge | **12** | **8** |
| Contact shadow | `0 18px 16px rgba(23,50,92,.35)` | `0 12px 10px rgba(23,50,92,.25)` |
| Label | Luckiest Guy 36, white, drop in the edge colour | Luckiest Guy 24, same |

Glyph icons on a button (the Back chevron) get the same 2px drop in the edge colour as the label.

### Containers (navy-outlined slabs)

| Part | Outline | Face | Inner bottom | Navy extrusion | Contact shadow |
|---|---|---|---|---|---|
| `card_white` (board frame, streak card, overlays, grid card) | 4px navy | `#FFFFFF` → `#F2F6FB` | 8px `#D6E1EE` | 10 | `0 22px 26px rgba(23,50,92,.4)` |
| `card_postcard` | 4px navy | flat paper | none | 8 | `0 20px 26px rgba(23,50,92,.4)` |
| `panel_navy` | 4px navy | `#22447A` → `#17325C`, top rim `rgba(255,255,255,.15)` 2px | none | 8 (`#0E2240`) | `0 16px 20px rgba(23,50,92,.35)` |
| `card_mini` | 3px navy | white | 3px `#E3ECF5` | 5 | none |
| Raised outlined pills (`pill_outlined_*`, chips) | 3px navy | fill colour, gloss 0.5 at 35% | 3px, darker shade of the fill | 4 | none |
| `pill_white` (coins, map, level pills) | none | `#FFFFFF` → `#EEF3F8` | 3px `#DCE4EE` | 3 (`#B9C8D8`) | `0 6px 10px rgba(23,50,92,.2)` |
| Badges (`badge_red`, `badge_check`) | 3px navy | fill, gloss 0.6 at 35%, inset 20% | 3px (`#C83A4C` / `#23A247`) | 2 | none |
| Reward discs (`reward_gold*`) | 4px navy | gold gradient, gloss | 5-6px `#D48A00` | 4-6 | glow when earned |
| `coin_outlined` | 3px navy | gold radial | 3px `#D48A00` | 2 | none |
| `circle_icon_cream` | 3px navy | cream radial | 3px `#F2D98A` | 3 | none |

Information chips (coins earned, moves to spare, "+1000 coins") are **white outlined plaques**
(the pill row above, white fill, 48 high), never a button body.

### Tabs

A new `tab(color)` spec, h44, r22, style C body (no outline): face gradient, top rim, gloss 0.7
at 30%, inner bottom 5.
- **Selected:** yellow, edge 6, drawn 2px higher than the others.
- **Unlocked:** blue or purple, edge 4.
- **Locked:** sunken grey pill (below). Not tappable, so it has no edge.

### Sunken parts

Sunken parts have no edge or drop below; a dark inner shadow along the top shows they are
pressed into the surface.

| Part | Spec |
|---|---|
| Locked tab | `#C9D3DE`, `inset 0 3px 0 rgba(23,50,92,.25)`, lock and text `#4A5A70` |
| `progress_track` | `#2A4A7A` with 3px white rim, `inset 0 3px 0 rgba(0,0,0,.35)`; the fill on top is raised (gloss band) |
| `bar_grey` | `inset 0 2px 0 rgba(23,50,92,.2)` |
| `card_dashed_*` | `inset 0 3px 0 rgba(23,50,92,.08)` |
| `reward_locked*` | `inset 0 3px 0 rgba(23,50,92,.2)` |
| Board well (`board_well`, new) | r6, `#0D0F12`, `inset 0 4px 8px rgba(0,0,0,.7)`, a 1px lower lip `inset 0 -1px 0 rgba(255,255,255,.08)` |

### The game board

- **Frame:** the `card_white` slab (navy outline 4, extrusion 10).
- **Well:** `board_well`, sunken; holes read as pits.
- **Tiles:** a subtle bevel so they read as blocks: a 9-sliced `tile_bevel` overlay, white 25%
  along the top 2px, navy 25% along the bottom 3px, with a hairline gap between tiles.
- **Departures board:** the one "real material" object (brushed metal, black face, glowing
  lights). It already has depth; keep it.

### States

- **Pressed:** the button sinks. `btn_*_pressed` sprites have edge 3, inner bottom 5, contact
  shadow `0 5px 6px rgba(23,50,92,.2)`. `KitButtonPress` moves the face and label down by 9
  (big) or 5 (medium), swaps to the pressed sprite and squashes to 0.97 (0.06s in, 0.18s
  OutBack back).
- **Disabled:** a dedicated grey sprite set (`btn_big_grey`, `btn_medium_grey`, colours in §1),
  gloss 0.5, label shadow `#7F8EA1`. Not a Unity colour tint.
- **Locked:** sunken (above), with a lock icon in `#4A5A70` or `#9AACC0`.
- **Selected:** the raised gold tab; the selected tile has a yellow border and lifts.
- **Earned / new:** gold disc plus a green check badge; newly unlocked adds the gold glow and
  `rays_gold`.

### Radii, slicing, scale

- Radii: big button 22, medium button 18, big card 24, postcard 16, panel 22, mini postcard 10,
  tabs and pills fully round, photo mask 12, board well 6, board face 7, flap tile 2-3. Stamps
  are the only square corners.
- All stretchable parts are 9-sliced from `kit-manifest.json`. Vertical gradients keep all but a
  2px middle band in the top and bottom borders (`vslice`), so they only stretch sideways.
- Everything is authored in design px and baked at 3x (1 design px = 3 image px). A sprite shown
  at N design px needs at least 3N image px.
- Deeper edges take room: leave at least the edge + contact shadow below every raised part when
  laying out a screen.

## 3. Icons

- Authored as inline SVG in `kit.mjs` on a 24-unit grid, baked at 48 design px (144 px), shown
  at 14-38 design px. One idea per icon, readable at 20px, no text.
- **Coloured icons** (eye, free move, flame, red plane, mountain, postcards, map, padlock): palette
  fills, a **navy outline of at least 2 units**, round caps and joins. For depth, each fill gets a
  darker lower shade shape (about 35% of the shape, in that colour's inner tone) and one white
  highlight spot (80%) at the top left. Optional 1.5-unit navy sticker drop.
- **Glyphs** (plane, lock, lock outline, check, chevron): one colour, drawn white and tinted in
  Unity, filled or round-capped strokes of 2.2-4 units. Flat; on a button they get the
  edge-coloured drop.

## 4. Type

| Font | Role | Sizes in use | Treatment |
|---|---|---|---|
| Luckiest Guy | Titles, buttons, short labels | Titles 30-40, card titles 34 (auto 22-34), buttons 36/24, labels from 14 | Titles: `StrokeShadow` (navy outline about 0.1em outside the letters + solid navy drop, the 3D title). On buttons: white with the `Button_<colour>` drop |
| Fredoka Bold | Body, pill and chip text, counts | 10-18, mostly 13-18 | Navy on white, plain; white with `Stroke` on a photo |
| Fredoka SemiBold | Captions, muted lines | 12-15 | `#3A5478` / `#5F7088` |
| Space Mono Bold | Departures board only | Flap letters 22 | Coloured by status: `#E6E8EC`, `#FFC83D` boarding, `#4BE36A` landed, `#8A909C` labels |
| Caveat Bold | Postcard handwriting | ~16-20 | `#2A3A8C` postcard ink |

Title colour by mood:
- **White** for screen and city titles over pictures.
- **Yellow** for good news ("New postcard!", "Map complete!", "That's all, for now!", "Greetings
  from PARIS").
- **Red** for bad news ("Out of moves!") and the streak header.
- Titles on white cards are never white.

Text presets live in `Assets/UI/Fonts/SDF/` and are written by `KitFactory`; never hand-make a
material.

## 5. Pictures

**Level postcards** follow `tools/level-designer/style.md`: portrait 2:3 at exactly 1024x1536,
the city's landmark, detail in every part of the frame, no text, borders, white margins or people
in close-up, varied time, weather and season.
- Chapters 1-2 (levels 1-24) are warm vintage-style paintings. Chapter 3 (25-36) is photos.
  Chapters 4-7 mix photos with painted styles (watercolour, gouache, ink, travel poster, oil,
  vintage photo). The mix is intended. Pictures in chapters 1-2 are redone only when they break
  the brief, and keep their chapter's painted look.

What the UI needs from them:
- **Exactly 2:3.** The board stretches whatever it gets to 768x1152 (`TileFactory.ResizeTexture`).
- **Rich colour, mid to high key.** They sit next to candy-bright buttons and a near-black well;
  washed-out or sepia pictures look dull in that frame.
- **Detail edge to edge.** Holes show the black well; tiles of plain sky or fog are unplayable.
- The postcard crops them to a landscape window (top ~45% of the card) and the grid to small
  tilted cards: keep the landmark in the middle band.

**Map art** (`Images/Maps/map_N.png`, 1024x1536): the chapter's hero level picture, blurred
(`blur.swift`, radius 14), full-bleed behind the menu, the HUD and the loading screen under
`overlay_menu` / `overlay_play`. Needs a bright sky at the top (the white title and pills sit
there) and no dark band in the top third.

## 6. Effects, obstacles and motion

- Particles: flat shapes in palette colours (the five button mids and white): confetti
  rectangles, round sparkle glows (`sparkle_glow`, additive), fireworks dots. Gold glows
  (`#FFE98A`) for rewards.
- Overlays: navy dim (never black), a white slab card that pops in; the win screen adds the slowly
  turning `sunburst` (white 16%) and `rays_gold` behind a new unlock.
- Scene changes fade through navy `#17325C`.
- Motion: short and springy (DOTween OutBack, 0.06-0.3s), buttons sink when pressed, the
  split-flap flip on the departures board, tokens fly along a sparkle trail to their target.

**Board obstacles are chunky 3D cartoon objects, like soft glossy toys, never realistic:**
- **Padlock:** rounded gold body (`#FFE98A` → `#F2A500`), inner bottom band `#D48A00`, top rim,
  soft gloss band, thick rounded shackle, simple navy keyhole, bold navy `#17325C` outline, soft
  navy contact shadow.
- **Chains:** short chunky segments crossing behind the padlock in an X, rounded glossy links
  `#C9D3DE` shaded `#9AACC0` underneath, the same navy outline. One drawing per state (4, 3, 2,
  1 segments left), padlock identical in all.
- **Ice:** a bevelled glassy slab per tile, pale icy blue, at most 75% opaque so the picture shows
  through, bright bevel top and left, darker blue bevel bottom and right, a soft white highlight
  streak, one or two thin cracks, no outline.
- Size: at least 3x the tile (about 90 design px, so 270 px and up); padlock and chains on
  transparent backgrounds. Route: SVG in `kit.mjs` (padlock, links) or a 9-sliced kit spec (ice);
  raster art only if those can't reach the look.

## 7. Do and don't

Do:
- Use a kit sprite or extend `kit.mjs`; take colours from the palette above.
- Apply the height rule: tappable = raised candy body without outline; container or information =
  navy-outlined slab; locked or empty = sunken; paper = flat.
- Build every raised part from the same layers: face gradient, top rim, gloss band, inner
  bottom, edge in its own colour, soft contact shadow.
- Keep labels on buttons white Luckiest Guy with the edge-coloured drop.
- Keep the departures board the only dark, real-material object.
- Let the postcard be the hero: white frame, Caveat ink, a stamp, flat paper.

Don't:
- Put a navy outline on a button or tab, or a button body on a chip or counter.
- Show depth with blur alone; the solid edge comes first, the soft shadow is extra.
- Gloss the paper (postcard face, stamps).
- Mix realistic rendered objects into the UI (today's metal padlock and chains).
- Use black for dims, shadows or fades; use navy.
- Tint a button to show it is disabled; use the grey set.
- Use Luckiest Guy below 14px or Space Mono outside the board.
- Ship a level picture that is not 1024x1536, has a frame or vignette, or readable text.
- Upscale: an image shown at N design px needs 3N pixels.

---

## Decisions (formerly open questions)

Settled by the user on 2026-12-30:

1. **Button outline:** none. Style C stays: no navy outline, depth from the edge in the button's
   own colour.
2. **Depth:** moderate. Big edge 12, medium edge 8.
3. **Board tiles:** subtle bevels (`tile_bevel`), and a sunken `board_well`.
4. **Pressed state:** the button sinks, plus a 0.97 squash. Disabled uses a grey sprite set.
5. **Tabs:** raised style C tabs (selected yellow edge 6, unlocked blue/purple edge 4); locked tabs
   sunken.
6. **Chips:** navy-outlined white plaques, not button bodies.
7. **Green button:** gets the gloss band; every button has the gloss band and the top rim.
8. **Coin:** keep `coin_outlined`, retire `coin`.
9. **Chapters 1-2:** they are paintings; `tools/level-designer/style.md` still says chapters 1-3
   are photos and needs that line corrected. Only the defective levels are redone, in their
   chapter's painted style.
10. **Card titles:** yellow for good news, red for bad, never white on a white card.

## Changes

- 2026-12-30: first draft.
- 2026-12-30: confirmed by the user, with the 3D depth direction: the height rule, the depth
  spec (layers, button edges 12/8, slabs, pills, badges), tabs, sunken parts, board well and tile
  bevels, pressed (sink + 0.97) and disabled (grey set) states, icon shading, the 3D cartoon
  obstacle brief, and the decisions above. Draft status removed.
