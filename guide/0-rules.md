## What never changes, on any screen

1. **It is an object, not a page.** Every screen has an edge, thickness, light from the top and left, and a short shadow. Even the college report is a sheet of paper with a shadow.
2. **The outline bulges outward.** In a dialog, the middle of the top and of the bottom sit further out than the corners, about 3% of the width (9 on 300, 19 on 650). The plate follows and has a glow in the centre. The CAS side panel is another case: its top drops from left to right. Straight rectangles only on paper, computer screens and phones.
3. **The check button lives in the bottom right corner.** Of the 60 dialogs with a blue confirm orb, all 60 put it there. It is almost always 56x56, on a bump of the outline. Cancel sits to its left, smaller.
4. **The close X sits in the top right corner**, 32x32, **inside the notch** the frame brings for it. Measured on 8 game screens with window `04c6a16b`: 51 from the right, 18 from the top. On the side panel `57b55d94`: 55 and 35. There is frame all around; if part of the little orb crosses the edge, it is wrong. A frame with no notch gets no X: use the check button or a "Close" button. A view-only screen uses the X or the check button, not both.
5. **Title at the top, on the left**, about 25 by 19 units from the corner, in navy `#0b246e`. It is the game's most used text colour.
6. **Content sits in a well**, lighter or deeper than the plate. Never loose on the plate when it is a list.
7. **Icon buttons are round or square**: 32, 42, 64, 40, 50 and 56 are the most common sizes, in that order. A wide button is for a word: 35 tall, 120 to 200 wide.
8. **Equal buttons touch or nearly touch**: 0 to 5 units between them, because the image already has its own margin.
9. **The game stays visible.** A working panel hugs one edge of the screen; only a dialog takes the middle.

## Coherence: the screen works as the player expects

A pretty screen that behaves differently from the game still looks like a mod. These rules apply to all screens of the same mod, together.

- **Same thing, same look, same place.** Save has one icon, one position and one sound in the whole mod. Make a table `action, icon, place, sound, tooltip` in `PROJECT.md` and check it before creating each button.
- **Game meanings don't change.** Check accepts, X closes without accepting, trash deletes, dice randomises, double arrows turn the page. Escape counts as X.
- **Cause and effect together.** A control touches what it changes, or a line links them. If the player has to hunt for the result, the position is wrong.
- **Live result** on the object or the Sim whenever possible. The game almost never uses "apply".
- **Nothing is lost for good.** Undo for what is quick; a short question only for what can't be undone.
- **One primary action per screen**, the biggest and the closest to the check corner.
- **What can't be used says why** in the tooltip: "Choose a piece first".
- **Three reading levels:** in 1 second, what this screen is; in 3, what is selected; in 10, everything you can do.
- **Empty is an invitation**: one sentence and the button that fixes it, never a blank well.
- **The game's words**: "household", "lot", "Simoleons", "Buy Mode". Use the official in-game name in the mod's language (default English), looked up with `python tools/ts3.py name "Goldfish,Shark" pt-br`, never from memory. Short sentences, no exclamation marks, no technical terms.
- **First time with no manual.** If it needs a tutorial, the design isn't ready. One balloon at most.
