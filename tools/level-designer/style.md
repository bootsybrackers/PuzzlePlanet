# Puzzle Planet picture style

Every level is one city, shown as a postcard. Chapters 1–2 (levels 1–24) are vintage
paintings and chapter 3 (levels 25–36) is photographs; from chapter 4 on, photos mix with
painted and drawn postcards. The game's overall look is in `design/art/STYLE.md`.

- **A postcard, photographed or painted** (`medium`): a crisp modern photo, a vintage 1970s
  photo postcard, a watercolour, a storybook gouache, an ink sketch with colour washes, a
  mid-century travel poster or an impressionist oil painting. A chapter has at least 4 photos
  and 4 painted or drawn ones, the painted ones in at least 3 styles. Whatever the medium, the
  picture fills the whole frame with detail: no white margins, borders or stamps, which would
  be cut into blank tiles.
- **Portrait 2:3, 1024×1536**, the size the game cuts into tiles.
- **The city's most recognisable sight**, seen three ways (`view`): a low **drone** shot, a high
  **helicopter** shot over the city, or a **street** photo at eye level, as a traveller would
  take it, the landmark rising above the street. A chapter has at least 4 street and 4 aerial
  pictures. Whatever the view, every part of the frame needs detail: a slider puzzle needs
  every tile to be distinguishable, so avoid large areas of plain sky, water or wall.
- **Varied light, weather and season.** Every level picks a time of day (sunrise to night), a
  kind of weather (clear, misty, after rain, snow...) and, where the place has them, a season:
  cherry blossom in spring, autumn colour, winter snow; wet or dry season in the tropics. Keep
  it true to the place (no snow in Singapore) and attractive: a puzzle in fog so thick the
  city disappears is no fun. A chapter mixes them (the script checks): at most 3 levels per
  time of day, at least 5 times and 5 kinds of weather, and 2 seasons.
- **Rich colour**, the city detailed in any light and any medium.
- **Nothing that breaks the puzzle or the postcard**: no text, captions, logos, watermarks,
  borders or frames; no people close to the camera; no tilt-shift or fisheye.

`subject` in a chapter spec names the landmark and the viewpoint, for example *"Tokyo Tower in
the middle distance with Mount Fuji faint on the horizon"*. The fact on the postcard should be
about something you can see in the picture.

The prompt sent to Codex. `{city}`, `{country}` and `{subject}` come from the level, `{medium}`
and `{finish}` from its `medium`, `{view}` from its `view`, and `{mood}` from its `time`, `weather`, `season` and optional `mood_detail`
(the wording for each is in `build_chapter.py`):

<!-- prompt -->
{medium} of {city}, {country}, in portrait orientation (2:3, 1024x1536), with the charm of a classic travel postcard. {view}: {subject}. {mood}. {finish} The picture fills the whole frame edge to edge. No text, no lettering, no captions, no logos, no watermarks, no stamps, no borders, no frames, no white margins, no people in close-up.
<!-- prompt -->
