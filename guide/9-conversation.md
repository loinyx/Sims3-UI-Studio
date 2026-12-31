## Translate what the person says

People outside the field describe the symptom. Find the cause, fix it and show before and after with zoom.

| They say | It is almost always | Do |
|---|---|---|
| "it's not faithful", "looks like a mod" | colour or material from memory | `--side` with the original, at 4x; redo with a measured value |
| "doesn't look original", "looks like a website" | the screen wasn't born from a game screen | go back to Paths, open the original and rebuild with its pieces |
| "it's crooked", "doesn't fit" | glued seam, outline in pieces, grid off line | one single shape with `join_shapes()`; alignment warnings |
| "the curve looks weird" | single arc, shoulder or corner with a radius different from the neighbour's | `side_curve`, vertical tangent at the ends; show 3 curves |
| "the colours clash" | tones off the game's scale, or equal contrast everywhere | only `COLORS`; one highlight per screen |
| "I don't get the icon" | abstract pictogram or too much detail | concrete object, solid silhouette; see `4-measurements.md` |
| "it's cluttered" | boxes inside boxes, text repeating the drawing | remove a layer, then another; stop when something is missing |
| "it's bland" | no depth, response or real photo of the content | well, short shadow, photo of the game object, glow on hover |
| "I want it more realistic" | pictogram and flat colour in place of a real thing | reference board, model photos, textured material |
| "it looks like the other one" | started from the kit's example, not from the idea | go back to `1-invent.md` and change the structure |
| "it's not intuitive" | the action is hidden in a shortcut or a second click | everything visible; what affects something is linked to it by line, colour or position |
| "looks buggy" | hard swap, animations at different times | one clock only; see `5-motion.md` |
| "I can't click it" | a text or image window in front of the button | flags `0x13` on what only draws; button of 24 or more |
| "the previous one was better" | you changed what wasn't asked | go back to the saved previous one and change only the criticised point |

Keep a copy of the drawing for every version shown. Going back has to be immediate.
