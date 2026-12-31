## 8. Motion and sound

The times for button, panel and swap were measured in the game's 655 layouts; the camera one is a recommendation. Use these.

| Moment | How the game does it | In the kit |
|---|---|---|
| Hover on a button | glow in 0.23 s | `button()` already includes it |
| Panel appears or disappears | fades in over 0.25 s and slides with a spring over 0.5 s | `effects=appear(dx, dy)` |
| Content changes inside the panel | fade of 0.2 to 0.3 s | `appear()[:1]` on the content window |
| Tooltip | disappears and appears in 0.1 to 0.25 s | the game's already does |
| Camera goes to the object | about 1 s, speeds up and brakes | `RequestLerpToTarget` |

Rules:

- **One clock only.** Everything that changes because of one click starts on the same frame and ends together: item, link, swatch and object. Loose movements look like a bug.
- **Immediate response, finish after.** Pressed shows at once; only the result animates.
- The panel comes out **from behind the neighbour or the edge** it is stuck to, and goes back the same way. When hiding, the button that brings it back doesn't move.
- Clicking again mid-animation reverses from there. Nothing restarts from zero, nothing blocks the click.
- Dragging follows the cursor with no delay; animation only exists on release.
- A refused action (locked item) responds: a short shake and the sound `ui_error`. Silence looks like a bug.
- Nothing blinks or spins forever. One element breathing slowly per screen, at most.
- Game sounds, with `Audio.StartSound`: common button `ui_tertiary_button`; confirm `ui_primary_button`; open and close panel `ui_softwindow_open`, `ui_softwindow_close`; pick up and drop colour `ui_style_pickup`, `ui_style_plop`; save `ui_style_save`; delete `ui_style_delete`. A button with its own sound in the layout needs no other in the script.

### A panel that works with the world

- **Four things light up as one:** hovering a part in the world, its shape in the drawing, its tab or its row lights the other three, on the same frame.
- **A hint, not a flash.** Hover only lightens a little, and the others step back a little. It goes out quickly and lights up slowly; wait for the cursor to rest an instant before reacting, or crossing the screen turns into a strobe.
- Changing tab makes the camera glide to that part, only if it isn't already well framed.
- Never reorder the list under the cursor. What was chosen gets marked where it is.
- Change something of a group (four chairs around a table)? All of them change together, on the same frame.

### Motion table

Every touch by the player has a line in `PROJECT.md`, in the **Motion** section. An action with no line is an action with no response.

| Action | What moves | Time | Sound |
|---|---|---|---|
| Hover on the item | the item lightens, its price too | 230 ms | none |
| Put in cart | the item sinks; the photo appears in the basket; the total changes | 250 ms, together | `ui_style_plop` |
| Refused action | the button shakes, the cause is marked | 240 ms | `ui_error` |

- Each line answers: what confirms the touch **at once**, what shows the result, and what happens if clicked again midway.
- `behavior.py film FOLDER` draws the opening in 6 frames (`motion.png`). No frame may have a loose piece, text before the background or a jump.
- **A creative screen moves the way the object would move**, with the game's times: the fruit hops from the crate to the cart and settles (250 ms), the pen circle draws itself (240 ms), the shelf receives the product that was ghosted, the page turns. One gesture per screen; the rest uses lighten, sink and grow, as always.
- **Count the reactions:** hover, press, release, select, deselect, refuse, open, close, change tab, reach the limit. Ten lines in the table, at least those the screen has. None can be missing for being "small".
- **Repeated fast clicks** in the middle of any animation: the new one starts from where the old one is. Nothing blinks, nothing goes back to the start, nothing gets stuck.
- The prototype mimics the times; spring and sound are only confirmed in the game. Say so.
