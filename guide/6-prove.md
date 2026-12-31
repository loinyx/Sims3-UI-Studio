## 11. Prove and deliver

```
python tools/validate.py FOLDER                           the ten gates
python tools/behavior.py prototype FOLDER                 the clickable screen
python tools/check.py MOD.package --photo print.png       the screen in place
python tools/check.py MOD.package --zoom x,y,w,h          each seam, at 4x
python tools/check.py --side MINE.png ID                  each new material next to the original
python tools/icons.py check icon1.png icon2.png           each group of icons
```

The validator measures what can be measured: covered or cut text, contrast, room for other languages, contested clicks, buttons without tooltip, identical states, selection that only changes colour, size at 1280x720, script ids. What it doesn't measure, you look at and answer in writing in `PROJECT.md`:

- [ ] I opened the images of **this** version, whole and at 4x
- [ ] Same action, same icon, place and sound on every screen of the mod
- [ ] Light comes from the top and left on every piece
- [ ] In the blurred version only one highlight remains, and it is the primary action
- [ ] Each icon passes the name test, at real size
- [ ] You can hide, bring back, undo and cancel
- [ ] The degree 3 colours came from the reference board, with the source noted
- [ ] Nothing the player did on the original screen is gone
- [ ] It works with content I don't know: 0, 1, 7 and 200 items

**scenes.json** swaps what is in the layout, with no programming. A situation that doesn't exist in your mod gets a sentence with the reason in place of the changes:

```json
{"Empty":  {"0x7E570100": {"visible": false}, "0x7E570002": {"text": "Choose a product"}},
 "Full":   {"0x7E570100": {"image": "photos/apple.png"}, "0x7E570010": {"state": "selected"}},
 "Limit":  {"0x7E570003": {"state": "disabled"}, "0x7E570004": {"text": "§12 short"}},
 "Hidden": "the screen is a window that pauses the game; the X already closes it"}
```

**In-game script**, on a throwaway save, with the game closed while installing: open; hover each button and see the tooltip above; click each one; double-click fast; hide and bring back; drag a colour; undo; cancel; confirm; duplicate and use the eyedropper; save, quit and load; repeat with a larger interface.

Compare a game screenshot with the approved image. A difference you can see is a defect, even if nobody complained. Record in `game.json` only what was seen to happen:

```json
{"mark": "the package version, in VALIDATION.md", "screenshots": ["game1.png"], "opens": "ok", "tooltips on top": "ok", "every button": "ok", "fast double click": "ok", "hide and show again": "ok", "undo": "ok", "cancel": "ok", "confirm": "ok", "click does not go through": "ok", "save, quit and load": "ok", "enlarged interface": "ok", "1280x720": "ok", "matches the approved image": "ok"}
```

When it doesn't apply, `"ok"` with the reason in `PROJECT.md`.

**Delivery message:** what the screen does, one image, what was tested in the game, what wasn't, and one single question, if a decision is pending.

### The flow and the player

`flow.json` is the proof that the UX holds. For each scene, it says where **each** enabled button leads. The validator walks it all and fails a button that does nothing, a click that doesn't change the screen, a scene never reached, a dead end, no way back and a task of more than 7 clicks.

```json
{"start": "Empty",
 "clicks": {"Empty":    {"0x7E570100": "One item", "0x7E570005": "close"},
            "One item": {"0x7E570101": "Empty", "0x7E570003": "Paid", "0x7E570005": "close"},
            "Paid":     {"0x7E570005": "close"}},
 "no_way_back": ["Paid"],
 "tasks": {"Buy an apple": "Paid", "You grabbed it by mistake. Take it out of the cart": "Empty again"}}
```

Tasks use the player's words, **never** a button's name. "Buy dinner spending up to §30" tests; "click Pay" tests nothing. At least three: the main one, fixing a mistake and the blocked situation.

`python tools/behavior.py prototype FOLDER` builds `prototype.html`, the clickable screen with states, tooltips and motion. Use it yourself first. Then give the page and `PLAYER.md` to someone who has never seen the screen. If that person hesitated, the screen is wrong, not the person: change the design, never the task.

Ask yourself at every button: **what does the player think will happen, what happens, and how do they notice it happened?** All three answers must fit in the image.

### The judge

Whoever drew it can no longer see its flaws. So:

```
python tools/validate.py FOLDER --jury Shop HUDScrapbook BookPurchaseDialog     original screens of the same degree and size
```

Give **another agent or a new conversation** only `JUDGE.md`, `jury.png`, `validation.png` and the printed mark. Don't tell the idea, don't explain, don't defend. Fix every `high` and `medium` defect, and ask for a new judgement: any change to the drawing voids the previous one. With no other agent, ask the person to open a new conversation with those files; without that, the project stays "not judged", and you say so.

### The adjustment round (mandatory)

Built the first version? It is the starting point. Run `python tools/details.py FOLDER`: it keeps the version in `rounds/1.png` and creates `adjustments.json`. Look at the image **seven times, one area at a time**, at real size and blurred, next to the original screen it was born from:

| Area | Question | Common fix |
|---|---|---|
| `ui` | Is every piece from the same world? Does every button look like a button and change on hover? | swap the piece for the component in the scene's material |
| `ux` | Does someone who never saw it know what it is, what to do, how to go back and how to close? Any extra step? | clearer word, remove a choice, show the result before confirming |
| `hierarchy` | Squinting, what comes 1st, 2nd and 3rd? Is that the order of importance? | enlarge the 1st, lower the contrast of the 3rd; never enlarge everything |
| `spacing` | Equal gaps between siblings? Is the gap inside a group smaller than between groups? | 4 to 8 inside, 12 to 20 between groups, the same margin on all four sides |
| `layout` | Do edges, columns and text lines align? Any hole or cramped corner? | pull everything to the same 2 or 3 vertical lines |
| `depth` | What is recessed, what is flat, what is in front? One light only? | button in a cradle, photo with the model's shadow, selected item higher |
| `integration` | Does it look like one piece? Does it sit well with the game panel open beside it? | follow the neighbour's curve and edge, repeat its material, lettering and X |

In each area write `saw` (what is wrong, with place and measurement) and `changed` (what you did). Fix **in the drawing**, generate and run again. If an area was already right, `changed` says why it stayed, with the measurement that proves it; seven areas right on the first try means you didn't look. Show the person the before and after.

The validator refuses the letter without the seven areas or with the image equal to the first. After the round comes the reviewer, and what they find opens another.
