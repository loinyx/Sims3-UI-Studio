## Adapt a finished mod

### Adapt a mod that already exists

The request is "make this mod's screen pretty". Its script looks up each window by a number; the new screen can be different, but the numbers must still be there. That way you don't need the mod's code.

**First, the overview. No question and no drawing before it.** A screen redesigned alone comes out pretty and still foreign, because the problem is usually where it lives.

`python tools/overview.py MOD.package FOLDER` (or a folder with all its packages) reads what is inside, what the mod touches in the game, which dialogs it opens, and puts each screen above the game screen most like it. What the script fills in while running (photos, lists, icons) is not in the file, so a panel may look empty there: ask for **one in-game screenshot of each screen** before judging it. Then you fill in what no tool can know:

1. **The mod in four lines:** what it is for, what the player was doing one second before, what works and must not be lost, what tires or looks foreign.
2. **The integration table, one line per thing the player does,** not per window. Things of the same moment become one line. For each, the first place on this list that solves it: menu on the object, corner note, a panel the game already has open, drawer or strip, window. A window is the last choice, not the first.
3. **The neighbour:** which game panel is open at that moment, and what is copied from it (curve, height, side of the tabs, sound). If there is one, the screen opens and closes with it.
4. **The redesign in one sentence:** what is joined, what disappears, what stays as it is.

Show `overview.png` and that table, and ask **one** question: "is this how it should fit in the game?". Only with a yes come the opening questions, already with what you learned. The validator refuses a redesign without `OVERVIEW.md`, or with a `TO FILL` left in it.

Example, modular furniture: before, one tall window with three lists stacked, one per part. Overview: the player is recolouring the chair, so the neighbour is Create a Style. It became a side panel under it, with one tab per part, and the chair in the world is the preview. Nothing covers what is being changed.

Then, the screen itself:

1. `python tools/adapt.py MOD.package xray`: draws its screens into the folder `xray`, lists what is off standard and writes `contract.json`. Show the person `before_1.png` and ask what bothers them.
2. The x-ray tells which case you are in:
   - **it has its own screen**: go on below;
   - **it only uses game dialogs**: it already meets the standard. A screen of its own is another mod, with a change in the script; say so and ask if it is worth it;
   - **no script**: it is a swap of a game screen. The same path applies, and the contract is with EA's script.
3. Understand the product from the contract: what is a choice, what is a result, what only repeats. Then do the whole of `1-invent.md`, with the options the person asked for (at least 2; 5 if nobody said). Changing the old screen's colour is not adapting.
4. Draw the chosen one in the factory and write `mapping.json`: in `windows`, each new name points to the old number. Grids, text fields and bars the game fills go in `living`: leave them a `space` block on the new screen. They keep the old drawing; check in the preview that it matches. What the script looks for and the player doesn't need goes in `hide`.
5. `python tools/adapt.py MOD.package mapping.json drawing.package NEW.package`: any number lost or of another type is an error, and nothing is written.
6. Test **every** button of the old screen in the game. The kit doesn't read the script: if it moves windows, swaps images or writes text while running, only the game shows it. If something breaks, the way out is to ask the author for the code.

The original file stays untouched. To publish the new version of someone else's mod, that person must authorise it: ask first.
