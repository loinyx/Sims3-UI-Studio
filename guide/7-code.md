## 10. The game's technical rules

**Package and loading**
- Types: layout `0x025C95B6`, PNG `0x2F7D0004`, XML `0x0333406C`, script `0x073FAA07`, names `0x0166038C`. Instance = FNV64 of the name in lowercase.
- The game only runs the class if there is an XML with instance FNV64 of `Namespace.Class`, a `[Tunable]` variable in it and `[assembly: Tunable]`.
- An exception in `OnWorldLoadFinished` hangs loading. Protect it with `try` and warn only once, with `StyledNotification`.
- C# 3 and .NET 2: no `async`, no `$"..."`, no XPath.

**Layout**
- **One element per line**, as in the originals. On a single line, the game didn't load.
- `Area` is `left,top,right,bottom`, relative to the outer window. Negative values are distance from the right or bottom edge.
- **Order of a button's 8 images:** normal, disabled, hover, pressed and the same four for selected. Swapping the second with the third is the most common mistake.
- **Stuck to an edge of the screen or outer window:** the `SimpleLayout` effect with `Anchor`, adding 4 left, 8 right, 1 top, 2 bottom. 13 stretches in width; 10 pins bottom right. `CenterInParentLayout` centres.
- `WindowFlags`: 1 visible, 2 active, 0x10 ignores the mouse, 0x400 clips.
- Name prefix and id range of your own only.

**Script**
- Load with `UIManager.LoadLayoutAndAddToWindow(key, UICategory.CAS)`, not straight into the top window: that way tooltips and dialogs stay on top. Keep the `Layout` in a static variable.
- Call `MoveToFront()` from back to front. Don't rely on the XML order alone.
- Change an image: `StdDrawable[ControlStates.kNormal]`; icon: `(button.Drawable as MultiDrawable)[1] as IconDrawable`; thumbnail: `ImageDrawable.Image`.
- Dialogs run in `Simulator.AddObject(new Sims3.UI.OneShotFunctionTask(...))`, never straight in the click.
- Save data: `[PersistableStatic]` on a `string` with XML survives version changes.
- **Larger interface (Tiny UI Fix):** compare the current width of a neighbouring original window with its width in the game's layout and apply that ratio to your windows and icon scale, once, on creation.
- **With the cursor over the panel, the scene must not receive the mouse**: `UIManager.GetSceneWindow().IgnoreMouse`. Release during a colour drag and whenever the panel closes.
- Close everything you turn on: events, effects, camera and scene lock, also when the player leaves by the unexpected path.

**Changing an object in the world, live** (each line cost a bug in a real mod)
- Never create, delete or swap an object inside the click itself: leave it for the next frame.
- With Create a Style open, point it at the new piece **before** deleting the old one, or it closes. `SetTargetObject` is ignored without warning while the game is busy: check and ask again.
- The piece vanishes for an instant during the swap. Don't take that as "the object was sold" and close the panel.
- The game's own highlight swaps the material and may turn it black. Use a colour tint of your own, and always give the original back.
- If a swap fails halfway, undo everything. One refused piece becomes "object in use", never half a chair.
- Dropping a colour on the tab or on the drawing counts as dropping it on the piece.
- The panel didn't come up whole? Close and build it again once; only then warn the player.

**Ready to copy:** `examples/panel/Utilities.cs` has the Tiny UI Fix scale, the scene lock, the hidden-panel memory, the XML catalogue and the object photo. Unsure about a game class: `ts3.py api CLASS filter`, never from memory.

**Rules outside the interface.** Sums, lists, limits and undo live in `MODLogic.cs`, with no `Sims3.UI`. `MODTest.cs` runs on Windows: first the cases a player does, then 10,000 random clicks checking after each what can never be false (total equals the sum, nothing negative, every step can be undone). The screen script only calls the logic and redraws: `Changed()` reads the whole state and paints everything, so the screen never disagrees with the sum. Model: `examples/panel/ExampleLogic.cs` and `ExampleTest.cs`.

**What gate 9 looks for in the code:** frame or loading without `try`, event connected and never disconnected, scene locked and never released, click that goes through, layout button nobody handles, error swallowed in silence, C# the game doesn't accept.

**Other modders' content**
- Categories and items come from XML, not from code. `new Sims3.SimIFace.CAS.KeySearch(0x0333406C)` walks the XML of all packages; filter by a group of yours (FNV32 of a name).
- Only the minimum is required: name and list of items. Icon, order and area names have automatic defaults.
- Handle what is missing: item not installed (`World.ResourceExists`), missing icon, empty category, more items than fit.
