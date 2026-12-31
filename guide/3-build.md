## Build the screen

### The factory: from idea to drawing in minutes

Write **what** the screen has, and `tools/factory.py` builds it: original frame stretched the way the game stretches it, content only in its plain area, 30% room for other languages, aligned rows, whole selected item, tabs joined to the page, photos standing with a shadow. What doesn't fit it refuses, with the way out.

```json
{"name": "idea_c", "id": "0x7E570000", "theme": "game", "parts": [
  {"frame": "block", "w": 300, "h": 170, "blocks": [
    {"kind": "list", "name": "bed", "items": [
      {"photo": "object:tomatoesWhole#tomatoWhole", "name": "Tomato", "progress": 1, "sub": "Harvest"},
      {"photo": "object:apple#foodWhole", "name": "Apple", "progress": 0.4, "sub": "3 days"}]}]}]}
```

- `python tools/factory.py frames` shows the frames: windows, side panel, drawer, corner strip, balloon, book, passport, album, picture frame, paper, metal. For the list of blocks, run `python tools/factory.py` with nothing after it.
- `theme`: `"game"`, `"place:NAME"` (colours taken from the building or object) or three colours of your own, `{"frame": "7a3423", "plate": "faf2d8", "action": "e6a03c"}`. Contrast comes out right already. Check the sample: if the place gives a dull colour, pick the three yourself from its photo.
- Book, passport, album, picture frame and metal don't change proportion, and book and passport have two pages: one list of blocks for each.
- You also get `Ids.cs`, with the number of each window, for the script. The names are the ones you gave.

### The work panel: changing the parts of one object

For "swap the back of this chair", "change the engine of this car", "dress this doll". It comes from a modular furniture panel approved after many rounds, and the factory already has it: frame `"work panel"`. Copy `examples/workpanel/generate.py` and change the subject.

- **One object, never a collection.** Every tab is a part of the same thing, and each tab shows only that kind of part: backs with backs, legs with legs. A tab for the chair and another for the lamp is another product, and the player asks why there are different objects there.
- **The part comes from the model.** `MODEL^-1/.40` is what lies between those heights, in metres: the legs, under the seat. `MODEL^-1/9/-9/-.13` also cuts in depth: the back **with its rear legs, down to the floor**; a back cut at the seat looks like a sign or a paddle. Photograph a few cuts and keep the ones where the part is recognised alone: legs that take the seat along look like a stool. In the drawing, place the parts slightly apart, close enough to still read as one object.
- **The world is the preview.** The panel stays beside the object, never over it, and each click changes it live. That is why there is no OK button.
- **The first tab is the whole object,** a little apart from the others; it keeps the saved ones. The meter reports that gap: accept it in `PROJECT.md` with the reason, as `examples/workpanel/PROJECT.md` does. The drawing at the top says which part is being changed: that one is lit, the others are quiet.
- **Few commands.** Two icons in the footer were enough. When a button does what dragging or clicking already does, remove the button.
- **It can be folded:** hiding the drawing gives another row of parts. The arrow stays in the same place.
- **More than 7 parts?** Scroll the tabs and always leave the next one in sight.

### Components in the scene's material

When the screen leaves blue, **no game component stays behind in blue**. Button, tab, bar, selected, check and X are redone in the object's material. `python tools/materials.py` shows the sheet; choose by what would exist there:

| Scene | Primary / secondary button | Tab | Small confirm | Name, tag | Selected |
|---|---|---|---|---|---|
| wood, leather, stone | amber / cream | drawer, leather strap, slab | round with brass rim | `m.name()`: paper in a recess | niche or lit piece |
| paper, book, letter | leather / sand | ribbon or leather, coming out from behind the page | wax seal | `m.label()`: card with eyelet | lifted sheet with gold thread |
| the game's blue window (`Material('game')`) | light blue / closed blue, the two originals | the game's, `2-screens.md` | orb with check | plain text | raised blue sheet |
| brass, machine | leather / cream | key | light round | engraved | light sheet |

```python
from materials import *
m = Material('wood', '8a4a20')
c.comp(m.tab(110, 44, True), x, y)                  # before the page: its foot stays hidden
c.button_of(m, x, y, 170, 38, 'Accept', 'Accept\nGoes into the Sim\'s journal', 12, True)   # the cradle comes with it
c.control('checkbox', x, y, tip='Show only new ones', tone='cream')
c.picture_frame(x, y, 54, shield)                   # icon at the optical centre of the portrait frame
```

`examples/panel/noticeboard.py` builds a whole scene this way, in 60 lines. Run it and look before making yours; copy the method, never the screen.

#### Button: what makes it look original

A person rejected an almost finished screen for three reasons: the buttons were **laid on top** of the wood, they were **all the same** as the little plaques, and one had **the colour of the background**. What fixes it:

1. **The game's shape, the scene's colour.** The button is always the original (`efcc8e0b`), dressed in the tone that stands out. Never a plank with text. `c.button_of(material, …)` already picks the right pair.
2. **Seated, not laid on.** A cradle of the same shape, 3 bigger on each side, dark on top and with a thread of light below. The button casts no shadow on the wood: the cradle has the shadow.
3. **Three roles, three faces.** Primary in the warm colour, secondary in the light tone, and **information never looks like a button**: name and caption sit flush or recessed, on paper, with no volume and no shadow.
4. **Against the background.** Squinting, the buttons are the first thing found in the footer. `details.py` fails it when the button's colour and the surface's are alike.
5. **Aligned to the frame.** The primary ends on the same line as the edge of the frame above. Same margin below and at the side.

| State | In the game | Rejected |
|---|---|---|
| hover | lights up and gets a thin light halo | darkening, washing out until the text vanishes, changing colour |
| pressed | the same colour, deeper, with the light below (`3bae25dd`) | turning a golden button blue, only moving 1 pixel |
| disabled | loses colour and contrast, keeps the shape (`7e688206`) | vanishing, or only getting a bit lighter |
| selected | its own piece, whole around the item | a thin border on one side |

`details.py` measures all four. Also look at the material's row in `python tools/materials.py`, with the four side by side.

#### Controls the game already has

Don't draw a similar slider: copy the game's, which already knows how to drag, type, open and answer the keyboard. `python tools/controls.py` shows them all in four colours.

| For | `c.control(...)` | In the script |
|---|---|---|
| yes or no, taking effect at once | `'checkbox'` | `Click`, `Selected` |
| one of 2 to 4, all in sight | `'radio'`, one per line | `Click`, `Selected`; uncheck the siblings |
| one of 5 or more | `'list'` | `SelectionChange`, `ValueList` |
| rough quantity (volume, size) | `'slider'` | `SliderValueChange`, `Value`, `MinValue`, `MaxValue` |
| small exact number | `'counter'`, with the number beside it | `SpinnerValueChange`, `Value` |
| name, search | `'field'` | `TextChange`, `Caption` |
| action | `c.button`, `c.button_of`, `c.round_button_of` | `Click` |
| change subject | the game's tabs, `2-screens.md` | `Click` |
| many items with photos | the factory grid, or `('ItemGrid', SCREEN)` | |
| anything else | `(CLASS, SCREEN)`; find the screen with `controls.py CLASS` | `ts3.py api CLASS` |

Outside blue, pass `tone=`. All controls on one screen use the same tone, and only the primary action uses the warm tone. Each one has a label beside it, centred on the same line, and a tooltip.

- **One piece of furniture only.** What confirms lives **inside** the object: on the frame's rail, in the drawer, on the cover. A second window hanging below is another screen.
- **A corner button has a cradle.** Use the original frame that already brings the notch (`window with x`, `dialog with check`), or make the recess with `Material.seat`. Never lay a round button over the fillet.
- **The scenery answers the story.** For each object that isn't an item, a control or information, write what the player learns from it. Learns nothing? Remove it.

**Real things are not identical.** On a noticeboard, bookshelf or book:
- Papers on the same wall vary: size, tone, torn edge, tack, a folded corner. **Don't tilt the sheet**: the game doesn't rotate text, and straight text on crooked paper looks pasted on. Six identical cards become a grid.
- What is still to be earned appears as an empty plaque with a name. Nobody recognises a silhouette on its own: use `"missing": true` in the factory, which shows the silhouette in the theme's colour, always with the name below.
- The photo must read at its final size: a dark or thin object turns into a smudge at 40x40. Rotate it (`objects.photo(name, side, turn, tilt)`), make it bigger or swap it.
- Many recolourable objects come out grey. Photograph the candidates with `objects.py sheet a,b,c` **before** writing the story around them.

**The factory is the floor, not the ceiling.** It guarantees space and fit, not ideas. In the faithful and rethought options, it can give you the whole screen. In the free and immersive ones, use it for the content and draw the scenery and central gesture with `assembler.py` and `sculptor.py`: `factory.build(d, folder, before=my_scene)`. If three letters came out the same with a different frame, you didn't think about the product: go back to the table of shapes.

### Tight grid

Long names side by side fight: each box wants 30% room, and the gaps must be equal. In this order: fewer columns; name on two lines (the factory does it by itself); narrower card with the same step. Chains and diagrams with different sizes: let the longest row set the step, and don't put the one with the long name against the margin.
