## 4. How to invent a new interface

### Product first, then the screen

The person says "I want a screen for X". Your job is to understand what the player lives through with X **before, during and after** it, and only then decide how many screens there are, what size and where. Write in `PROJECT.md`, section Product, one line for each:

- `before:` what makes the player need this? Are they already at the place, or are they told while doing something else?
- `during:` what is **the** decision? What do they compare to decide, and what is just detail?
- `after:` with the screen closed, where do they see progress? How do they know it is done? This is usually what gets used most and what everyone forgets.
- `no screen:` what the game already solves: menu on clicking the object, notification, action queue, wishes, inventory, opportunities panel, map tag.

Also count **how many times per session** and **how long each time**. Once a week can be big and pretty. All the time has to be small, in the corner, without pausing the game.

Example, a vegetable garden: *before*, the plant wilts and nobody warns you; *during*, the decision is what to plant in this bed this season; *after*, they want to know what is ready to harvest without walking there; *no screen*, watering is already one click on the plant. Ideas come out of this that are very different from "a list of seeds": a marker above the plant, a corner strip with today's harvest, a calendar of the seasons, the bed seen from above.

### One shape for each bet

Each option is a different answer to the four lines above, and gets its own **shape**. Don't repeat a shape or an original screen between letters; the validator fails it.

| Shape | When it wins | Start from |
|---|---|---|
| `double window` | moving things from one side to the other. Only in that case | `Shop`, `DualPaneSimPicker` |
| `single window` | one decision, with the game paused | `HUDRewardTraitsShopDialog`, `ObjectListPicker` |
| `one at a time` | few choices, each deserves attention: flip the card, the page, the poster | `LifetimeWishSelectionDialog`, `CareerSelectDialog`, `CarePackageOpenedPopup` |
| `side panel` | tweak and see the result in the world | `CASClothing`, `EditTownInfoPanel` |
| `drawer` | look something up without pausing the game | `HUDInventoryPanel`, `HUDOpportunitiesPanel` |
| `corner` | keep an eye on it all the time, in a few centimetres | `HUDPuck`, `HUDInteractionQueue`, `HUDCareerPanel` |
| `in the world` | the information belongs to a place or a Sim: tag, balloon, menu on the object | `HUDPieMenu`, `TutorialBubbleDialog`, `MapTag` |
| `map` | where matters more than what | `EditTownInfoPanel`, `HUDNavigation` |
| `diagram` | time, relationship or combination | `ClassSchedule`, `AdjustTraitDialog`, `HUDSimologyFamilyTreeDialog` |
| `object` | hold something from the story: book, letter, passport | `HUDScrapbook`, `PassportDialog`, `HUDAdventureJournalDialog` |
| `scene` | be in the place: the counter, the wall, the whole table are the screen | `CAF`, `CASFamilyScreen` |

- **With three or more options, at least one** solves the *after*, with the game running. With five, **at least one** has almost no panel.
- An option can be a set: a small window to decide and a corner strip to follow. Show both in the same image, and say when each appears.
- `bet:` says what the player gains **and what they lose**. An option with no loss wasn't thought through.
- Before drawing, sketch them all as grey boxes, with no text or colour. Two look alike? Swap one now, while it is cheap.

### The steps

Originality in the game comes from the **idea**, not from decoration. Follow the order and record it in `PROJECT.md`.

1. **Verb.** What the player does, in one word: gather, compare, plant, investigate, combine.
2. **Family.** From the verb, in the table above. Also pick a second, less obvious one, to compare.
3. **Real-world thing.** Look in the game first (`objects.py find`). Which object would a Sim use to do this? A herbarium to plant, a corkboard to investigate, a sewing box for fabrics, a menu card to cook. If no object helps understanding, stay at degree 0.
4. **Central gesture.** One action only this screen has and that is fun to repeat: turn a page, pin a photo, spin the wheel, snap the piece in. Only one. The rest uses the game's common controls.
5. **Degree of departure** from blue, with the reason in one sentence.
6. **The options** (CLAUDE.md, "Show to decide"), in the number and style the person asked for; nobody said, five: one faithful, two rethought, one free and one immersive. For the rethought ones, rewrite the request as the question the player asks in their head, and draw the answer. Each letter with its own shape, from the table above.
7. **Check the nine rules that never change.** Broke one? Only with a reason that helps the player.

**Example paths.** They are for understanding the reasoning. Don't hand one in: reach your own.

| Mod | Obvious | Better |
|---|---|---|
| Gardening | list of seeds in a dialog | open herbarium: the pressed plant on one page, the bed on the other, drag from the page to the soil |
| Detective | list of clues with buttons | corkboard: photos of Sims pinned up, string between two to form a suspicion |
| Band | table of notes | side panel with stacked tracks, each musician is a thumbnail that goes on and off stage |
| Restaurant | menu form | the menu itself, where you write the dish and price on the line |
| Modular furniture | window with menus | the piece's frame next to Create a Style, with the colours linked to the thumbnails |

**Signs you left the style:** all corners square or all pill shaped, big soft shadow, frosted glass, gradient between two vivid colours, thin line icons, all-caps lettering, grey text, identical cards in a grid with title and subtitle, emoji. Any of them: go back to the reference.

**Signs you only copied:** swap the text and the screen would serve any other mod. Go back to step 3.

### Questions they won't ask, and you must answer

Read this list silently before drawing. Each forgotten item becomes a round of fixes.

- Does this really need a **window**? What does the player do with it closed?
- Can the panel be **hidden**? Where is the button to bring it back? Does it remember the choice?
- If it is a panel next to one of the game's, does it follow the neighbour's curve? Does it slide under it?
- Can you **undo**? And cancel everything? Do the game's X and check still mean the same?
- What shows when nothing is saved? And with 200 items?
- Does the player understand what is selected **without reading anything**?
- Do the eyedropper, duplicate, sell and sledgehammer still work on the object?
- Does it work with a larger interface (Tiny UI Fix), at 1280x720 and at 4K?
- Does a click on the panel go through to the scene? Does the game's colour drag still work?
- Does the tooltip show above the panel?
- Does it work with content you don't know about yet?
