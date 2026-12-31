## Adapt a finished mod

### Adapt a mod that already exists

The request is "make this mod's screen pretty". Its script looks up each window by a number; the new screen can be different, but the numbers must still be there. That way you don't need the mod's code.

1. `python tools/adapt.py MOD.package xray`: draws its screens into the folder `xray`, lists what is off standard and writes `contract.json`. Show the person `before_1.png` and ask what bothers them.
2. The x-ray tells which case you are in:
   - **it has its own screen**: go on below;
   - **it only uses game dialogs**: it already meets the standard. A screen of its own is another mod, with a change in the script; say so and ask if it is worth it;
   - **no script**: it is a swap of a game screen. The same path applies, and the contract is with EA's script.
3. Understand the product from the contract: what is a choice, what is a result, what only repeats. Then do the whole of `1-invent.md`, with the options the person asked for (5 if nobody said). Changing the old screen's colour is not adapting.
4. Draw the chosen one in the factory and write `mapping.json`: in `windows`, each new name points to the old number. Grids, text fields and bars the game fills go in `living`: leave them a `space` block on the new screen. They keep the old drawing; check in the preview that it matches. What the script looks for and the player doesn't need goes in `hide`.
5. `python tools/adapt.py MOD.package mapping.json drawing.package NEW.package`: any number lost or of another type is an error, and nothing is written.
6. Test **every** button of the old screen in the game. The kit doesn't read the script: if it moves windows, swaps images or writes text while running, only the game shows it. If something breaks, the way out is to ask the author for the code.

The original file stays untouched. To publish the new version of someone else's mod, that person must authorise it: ask first.
