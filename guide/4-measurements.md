## 6. Colour

The game's base is a family of blues with light from the top and left. That restraint is what gives it its face. To leave blue, first choose the degree in `2-screens.md`.

**Use by role, never by code.** `COLORS` in `sculptor.py`:

| Role | Name | Value |
|---|---|---|
| Text on light blue | `text` | `#0b246e` |
| Secondary text, values | `text_soft` | `#163996` |
| Icon on button or tab | `icon_light` to `icon_light_base` | `#ffffff` to `#cfe2ff` |
| Selected icon or on a light background | `icon_selected` | `#1e3478` |
| Frame, edge to middle | material `frame` | `#34548c` `#385a93` `#486daf` `#5d8bdb` `#89ccee` |
| Outer outline, 1 px | `fillet` | `#0a2250` |
| Plate | material `plate` | `#88aeea` at the ends, `#addffa` in the middle |
| Well, where items live | material `well` | `#b2dcfa` `#a2c8ef` `#8db0e1` |
| Deep area for rows of buttons | material `recess` | `#30539b` to `#446fbf` |
| Item frame | material `picture_frame` | edge `#0f73c8`, `#cbe7ff` to `#adcff7` |
| Selected | `picture_frame(selected=True)` | `#5f84dc` to `#d6faff`, white outline and glow |
| Link between an item and what it controls | material `wire` | `#64c8ff` with core `#9be6ff` |

Rules:

- **White is selection.** A white outline means "this one is selected". Don't use it for anything else.
- **Bright cyan is a link or a target**, and shows in one place at a time.
- **Strong colour comes from the content**: the wood, the fabric, the object's photo. The interface stays quiet around it.
- Need a new colour (category, alert)? `family('c0392b')` returns the scale with the same light steps as the blue. In degrees 0 and 2, use it only on the item, never on frame or plate. One per screen at most, and always with an icon or text, for those who can't tell colours apart.
- Text with contrast of 4.5 or more. `check.py` measures it.
- Disabled is the same piece at 42% opacity, not another colour.
- Don't copy colour from a screenshot: compression and the game's filters shift the tone.

**Layers, always in this order:** shadow down and to the right, frame, plate, well or recess, items, icon, badge. Skipping a layer is what makes the screen "flat". Leave 14 units free to the right and below the shape: a shadow cut off at the image edge gives the mod away.

## 7. Icons

Search order, no skipping:

1. **Does the game already have it?** `python tools/icons.py find folder,trash,undo` shows the originals and where they are used. The player already knows what they mean: folder is save, trash is delete, asterisk is new, heart is favourite. Never use one with another meaning.
2. **Is the item a game object?** Use its photo. In the mod, the game generates it itself (`Utilities.Photograph`, with `UIManager.GetThumbnailImage`); in the preview, `objects.py photo MODEL`. It is clearer than any pictogram and works with other modders' content without anyone drawing anything.
3. **Only then draw**, with `draw()` and `icon()`.

To draw an icon that looks like the game's:

- A **concrete noun**: padlock, chair, folder. An abstract concept (join, separate, apply) needs to show the object before and after, like two squares overlapping or pushed apart by arrows.
- **Solid silhouette**, one colour. If it needs inner lines to be understood, it won't do.
- Inner detail only as a hole, 2 px or more at final size.
- Draw at 400 px and shrink. `icon()` adds the volume: white on top, very light blue below, short shadow.
- All in one group with the same size (16 to 20 in a round button of radius 14) and the same weight.
- **On/off button** (favourite): selected uses `disc(..., light=True)` with a navy icon. Only changing the rim is barely noticed.
- **Hide** is an arrow pointing where the panel goes; hidden, the same arrow turned around, in the same place.
- Good Buy Mode originals: vase `597baa6c`, plant `72bedfb2`, palm `f37625eb`, coin `33d2fe4a`.
- **Name test:** show the icon alone, at real size. If you need to explain it, swap it.
- Every icon has a tooltip: a verb on the first line ("Join"), the effect on the second ("The selected ones get the same colour").

Lock: `python tools/icons.py check a.png b.png …` must say "icons approved" (one group at a time), and the sheet must be looked at at real size, not just enlarged.

**A badge** (padlock, letter, number) goes in a corner of the item, in a white circle of radius 6 with a blue outline. Two badges use opposite corners, so they don't touch the neighbour.

## 9. Shape and measurements

### Finish: what gets measured on every screen

`python tools/finish.py MOD.package` measures all of this on the finished image, and gate 2 fails it. After that, look with `--zoom`: corner by corner, every tab, every shadow, every text.

**Space**
- Text: 6 free on the sides, 4 above and below, to any edge, frame or curve. A title near a bulging top: measure from the curve at that point, not from the top of the panel. Two texts on the same line: 6 between them; a number inside a badge: 2.
- Equal gaps between equal things. The leftover from the last item to the edge equals that from the first.
- Numbers aligned right, with the label on the same line. Name and price have room for the **longest** text, not the example's.
- Centre is that of what you see, not of the box. Icon and number in a circle: look at 4x.

**Fit**
- Active tab and sheet are one thing: zero line between them. With an original piece, use the order of layers 4, 5 and 6; drawn, `Shape.tabs()`. No tab crosses the edge of the sheet.
- Two bodies touch at the hinge. An edge button grows from a bump of the outline.
- A round piece or arrow scales evenly; only a frame stretches through the middle.

**Selected item**, the state that gives you away most. Look at it at 4x in **every** option:
- One signal only, around the **whole** item. An outline that wraps the picture and disappears behind its tag leaves the item half selected.
- The signal fits in the item's space: 2 to 3 of room to the neighbour, the list edge and the scrollbar. It doesn't cut the column lines: they stop before or go on inside.
- Same language as the game: raised sheet, or soft glow. Never a thick white outline, nor two signals together (outline and colour change).
- The content doesn't change place or size, and the numbers stay in the others' column.

**Shadow and light**
- Light comes from the top and left. The shadow falls 1 to 4 down and to the right, soft, in navy (`#10162e`), at 30 to 45% strength. Never black, never upward.
- Every resting object has a contact shadow: dark and narrow where it touches, fading out within 14. Its centre sits **on the line where the object touches the ground**; 5 lower and the object already floats. The meter doesn't see this: look at 4x at every foot, wheel and base.
- The shadow ends at zero **inside** the image. If it touches the texture's edge, a straight cut appears. Leave a margin of 14, or trim it on purpose at a wall or frame.
- One shadow per piece. A shelf's shadow doesn't leave the shelf; an awning's shadow falls on what is behind it.
- Relief has three parts: dark hairline, light corner on top, body in a short gradient. Miss one and it looks like a sticker.

**Colour weight**, over the whole screen: average light between 0.47 and 0.85; dark up to 30%; brown up to 32%; vivid colour up to 45%. Colour comes from content, the panel is the rest.

### Shapes

These measurements are for the side panel. For another family, measure its reference with `ts3.py screen` and `ts3.py measure`.

- Side panel 335 wide; 88 frame every 96; 50x50 tab in the texture; outer corner 11; well and frame corner 8. For a dialog, start from `Shape.dialog()`. Next to a game panel, copy its curve.
- **Curves:** the sides change width in a long S, with a vertical tangent at both ends. The bottom curve is the top one mirrored. No single arc, no straight chamfer.
- **Next to a game panel:** measure its outline, repeat the same slant and radius, and slide your piece under its edge. Your lines match its lines.
- **A round or irregular object** has no panel corner: check and X sit on its outline, bottom right and top right, in the usual order.
- **A slanted line** is drawn with `t.segment()`: the layout doesn't rotate images. A line that changes during use is a row of dots, each in its own window.
- A round edge button sits on a bump of the outline, welded with `join_shapes(…, 6)`, never half outside a straight edge.
- Spacing: 8 between equal items, 14 between groups. Two spacings are enough for the whole screen.
- Game fonts by id (`FONT`): title 11 or 12, text 10, caption 9. Short text, with the words the game already uses.
- One screen, one primary action. What the player always uses stays visible; the rest is one click away, never behind a secret shortcut.

| Original texture | Start of the id |
|---|---|
| Create a Style panel | `e0ed38c3` |
| CAS panel | `57b55d94` |
| Vertical tab: normal, selected | `416d061a`, `74767973` |
| Blue orb | `ea3bde17` (radius 43.5 in 101 px) |
| Small round button: normal, selected | `144e813f`, `dde09700` |
| Save folder, trash | `0de16a4e`, `61451b37` |
