## 3. What makes a screen belong to The Sims 3

A study of 506 original game screens. Use this section to invent: it separates what never changes from what is yours to create.

### The families

Choose by the **player's task**, then look at the references with `python tools/ts3.py screen NAME`.

| Family | Use when the player is going to… | See in the game |
|---|---|---|
| **Short question** | answer one thing and go back | `AcceptCancelDialog`, `TwoButtonDialog`, `ThreeButtonDialog`, `StringInputDialog`, `SetHoursDialog` |
| **Pick from a list** | find one item among many | `ObjectListPicker`, `UiObjectPicker`, `SimplePurchaseDialog`, `HUDRewardTraitsShopDialog` |
| **Two or three hinged panels** | move something from one side to the other, or follow steps | `Shop`, `DualPaneSimPicker`, `MovingDialog`, `TripPlanner`, `PartyPicker`, `Enrollment` |
| **Side working panel** | tweak something and see the result live | `CASClothing`, `CASPhysical`, `CASMirror`, `EditTownInfoPanel` |
| **Drawer at the bottom** | look something up without pausing the game | `HUDInventoryPanel`, `HUDSkillsPanel`, `EditTownLibraryPanel`, `PlayFlowBinPanel` |
| **Control stuck to a corner** | use all the time | `HUDPuck`, `Buy`, `Build`, `PlayFlowPuck`, `ZoomPuck` |
| **Diagram** | understand relationships or build a combination | `AdjustTraitDialog` (wheel), `CASGenetics` (parents and child), `HUDSimologyFamilyTreeDialog` (tree) |
| **Log and collection** | see progress and memories | `HUDSkillsJournalDialog`, `HUDCollectionJournalDialog`, `HUDCelebrityJournalDialog` |
| **A real object** | feel they are holding something from the story | `HUDScrapbook` (album), `HUDAdventureJournalDialog` (old book), `PassportDialog` (passport), `ReportCard` (report card), `CAF` (picture on the wall) |
| **Device** | use a service of the Sims' world | `SmartPhoneApp_Template`, `BlogAppDialog`, `RealEstateDialog`, `CheckWeatherDialog`, `BrowseDatingProfilesDialog` |
| **Technology and other worlds** | enter a theme with its own rules | `TimeAlmanac` (grey metal), `CABLoadRobot`, `CABRequiredItemsDialog` (purple and honeycomb) |
| **Surprise** | celebrate | `CarePackageOpenedPopup`, `MysteryGiftOpenedPopup`, `AgeUpDialog` |
| **Balloon** | get an explanation tied to a point | `TutorialBubbleDialog`, `PlayFlowInstructions`, `BuyItemTooltip` |

The drawing shows what is in the layout. Lists and texts the game fills in at runtime show up empty; `screen NAME all` also shows what starts hidden.

### Paths: how the game builds a screen

This is the step that separates "similar blue" from "it's from the game". Drawing from memory gives floating white cards, loose tabs and a web list painted blue, even with the right colours.

1. **Find the original screen** that does the most similar job, in the table above. Replacing or extending a screen that already exists? It is that one, always.
2. **Open the screen:** `python tools/ts3.py path NAME`. You get the numbered image and the list of pieces, bottom to top, with id, position and size.
3. **Write the fate of each piece** in `PROJECT.md`, section Path: `screen: NAME` and one line per id, with `used`, `adapted` (what changed) or `removed` (why). The validator asks for each one.
4. **Build the faithful version first**, with the original pieces in the original places (`assembler.py`). Put it next to the original. Only then change, one thing at a time, looking at both.
5. **Each option has its own path.** Pick a different original screen for each letter and repeat steps 1 to 4 with it. In `PROJECT.md`, the `screen:` line of the Path section is A's; the others go in each letter's line under Options, and the chosen one's piece list goes in after the choice. What carries over from one to another is the quality of the pieces, never the floor plan.

**The layer order in a tabbed window is this.** In another family, take the order from its `path`. Skipping one is what makes the screen look flat:

| Layer | What it is | Sizes in `Shop` and `HUDAdventureRewardsShopDialog` |
|---|---|---|
| 1. Body | dark frame, blue plate with glow and shadow, in a single image | 432x643 and 508x627; the second body sits 15 lower and slides under the first, with the hinge |
| 2. Title glow | light band behind the name (`54c62bb0`) | 52 tall |
| 3. Portrait | deep frame with the photo of the subject (`5f5a0e99`) | 54x54, top left corner; the title starts 9 after |
| 4. Inactive tabs | darker, drawn **before** the sheet (`d88f30e4`) | 121x43, one every 122 |
| 5. Sheet | light **raised** plate, with a lit corner (`1d22a854`) | 20 margin on the sides; covers the bottom 12 of the tabs |
| 6. Active tab | drawn **after** the sheet, melts into it with no line (`60920c1f`) | same place and size as the others |
| 7. White area | where list and grid live (`766f8cac`) | 12 to 14 in from the sheet |
| 8. Columns | hairline of 1, no horizontal lines (`ce94bff5`) | header in blue, above the white area |
| 9. Items | photo, name and number **straight on the white area**, no card | row of 50 to 60; photo of 42 to 54 |
| 10. Selected item | becomes a small raised sheet, the same piece as layer 5 | 2 to 3 margin around |
| 11. Wide buttons | light, navy lettering (`efcc8e0b`) | 29 the common ones, 39 the primary; 127 and 177 wide |
| 12. Scrollbar | track `8af6409d`, bar `07670b7c`, arrows `af9e7e2a` and `27873013` | 20 wide |
| 13. Badge and arrows | light little orb for a number (`0189747f`); game arrows for quantity | badge 24; arrow 22x25 |

**Other setups worth knowing:** `CASClothing` (side panel with upright tabs, stuck to the frame), `HUDInventoryPanel` (drawer at the bottom), `Buy` (corner control), `HUDScrapbook` (real object), Create a Style (`e0ed38c3`). Run `path` on every one that resembles your request.

**Never do:** a white-bordered card floating on the plate; a round plus and minus button on every row; a loose title with no band or portrait; empty space at the foot of the screen; content that touches nothing.

### Two tracks, the same demand

- **Integrated:** the piece appears next to a game panel, like an extension. Success is disappearing. Curve, slant, colour, shine and motion are the neighbour's; it slides under it, the lines match, and it opens and closes with it.
- **Creative:** the screen has a world of its own inside, like a street market, a fridge or a flyer. Success is delighting without feeling odd. In the free one, the game stays at the edges and the place in the middle; in the immersive one, the place takes everything. The game stays **around** it, tied to the place by the same frame. A blue panel hanging under a wooden object looks like it belongs to another screen: put the commands inside the object (a sign, the drawer, the label) or make the game window hold everything.

**Explicit context.** Cover all the text: can someone looking still say what place it is? If the answer is "a pretty list", the option isn't free, it is decorated. To get there:

1. **Study the game's place:** `objects.py study MODEL` puts front, corner, close-ups, colours by how much they show and materials on one sheet, with a readable theme for the factory. (`place` gives every texture, if you need more.) Note 4 to 6 signs: at the grocery they are a green and white awning, a wine beam, a cream plank wall, an orange cornice, a green counter, crates.
2. **Give each sign a job** on the screen: the counter holds the prices, the crate is the item, the awning closes the top of the sheet, the cart shows the purchase.
3. **Use 3 to 5 signs.** Fewer doesn't tell the story; more turns into stage scenery.
4. **Stop at the edge of the sheet**, when the free one uses a game window. Frame, title band, tabs, scrollbar, badges and wide buttons stay as in the game. Only one piece may cross the sheet, and only a little (the awning sticks out 14 on each side).

**The balance point**, approved in a real grocery test: the original shop's double body, title and tabs untouched, awning at the top of the sheet, nine full crates on three shelves with price tags, and a wire cart with the purchases inside in the second body. Lots of blue around, lots of colour in the content, nothing competing with the price. Aim there: creative in the middle, game at the edges.

Creative gets no discount. On top of everything that applies to integrated:

- **Real photos** of the game's models (`objects.py`), staged with `place`, `block` and `render`: a full crate, a served dish, a cart with the purchases inside.
- **One light only:** all photos with the same `turn`, the same `tilt` and the same `picture_frame`. A photo at another angle gives away the collage.
- **Everything rests on something:** shelf, floor, paper. Nothing floats, nothing spills out of the box, nothing passes through.
- **Material is support:** wood, awning and paper take little room; the background stays light. A brown screen is a failed screen.
- **The scenery works:** the crate is the button, the tag is the price, the cart is the list. Decoration that does nothing, remove it.

### The bar: quality, not floor plan

Three grocery screens were approved without reservation. Copy their **finish**, never their layout: two panels side by side are for moving things from one side to the other, and only for that.

| Approved | Why |
|---|---|
| Faithful: original shop pieces, product grid and cart table | nobody would point out the mod |
| Free: full crates under an awning, wire cart with the purchases inside | the object does the job of the button and the list; the game's blue rests around it |
| Immersive: the same market with a wine frame, cream plate and amber buttons | everything changed material, not one blue left |

Every screen, in any shape, shares this with them:

- real game objects, big, with the information always in the same position;
- the result of the action shows at once, where the player is already looking;
- the number that decides (price, deadline, what's left) always in sight, near the action;
- one single action stronger than the others;
- no instruction text: the screen explains itself through the drawing;
- **every object belongs to the era and the place**: a modern framed certificate in a tavern gives it away. Without the right object, use a drawn symbol or take the frame out.

### Immersive screen: new skin, new shape, the game's pieces

The game does this itself: the celebrity journal is golden, the future is purple with honeycomb, the China book is old paper. It is the best choice when the mod **is a world**: giants, RPG, magic, pirates, another era, a place with a strong face. For a control the player uses all the time, or next to a blue panel, prefer the faithful or the integrated one.

1. **Choose the shape from the theme**, not from A: open book, table seen from above, wall, unrolling scroll, map. Find the original screen of that family (`HUDScrapbook`, `HUDAdventureJournalDialog`, `PassportDialog`, `CAF`) and build with its pieces. It gives you proportion, curve, relief and fit.
2. **Dress each piece** with `reskin(im, tone)`. It swaps the colours by the light of each point, so the game's corner, shine, hairline and shadow stay. `TONES` has `frame`, `cream`, `amber`, `leather`, `sand` and `green`; for your theme, write the ramp from dark to light.
3. **A palette of five roles**, taken from the textures of the place, never from memory:

| Role | In the game | At the grocery | Example in an RPG | Example with giants |
|---|---|---|---|---|
| Frame, the darkest | steel blue | wine `7a3423` | dark iron | mossy stone |
| Plate and sheet, the lightest | light blue | cream `faf2d8` | parchment | misty sky |
| Action: tab, button, scrollbar | bright blue | amber `e6a03c` | old gold | copper |
| Second material | mid blue | green `3f8a4e` | wine leather | leaf green |
| Lettering | navy | brown `3a1f10` | near-black ink | very dark green |

4. **Change everything or nothing.** One navy letter forgotten on a cream tag gives it away. Check text, arrow, badge, icon, tooltip, shadow (dark in the theme's tone, `3a2410` and not black) and every button state.
5. **The background stays light.** The first version of this grocery was rejected for having a brown background everywhere: the wood fought the food. The approved one has more cream than anything, and heavy material only on the frame and the beam.
6. **One architectural gesture** may break out of the silhouette: the awning with a hanging sign, the book's spine, the gate's chain. It rests on something and has a shadow. The X and the primary action stay where the player looks.
7. **Two-distance test:** from afar, the person names the theme; up close, they recognise the tabs, the raised sheet and the buttons of The Sims 3.
8. **The font is the game's.** A themed font only in a sign drawing, with one or two words.

### How far you can go from blue

The game leaves blue when the screen **is** a thing in the world, and never for decoration.

| Degree | What changes | What stays | Game example |
|---|---|---|---|
| **0. Blue** | only shape and content | everything | nearly all |
| **1. Tinted** | the colour of the whole frame and plate | shape, volume, orb, positions | celebrity journal, in gold |
| **2. Texture** | light pattern on the plate, frame colour | panel anatomy, navy text | robots: honeycomb and purple frame |
| **3. Object or place** | material, outline and tabs become part of it | check at bottom right, light, shadow, clear reading | album, passport, old book |

- Everyday tool, used all the time: degree 0.
- Mod with its own theme (magic, beach, mafia): degree 1 or 2 in general, and **one** degree 3 screen, the most important.
- At degree 3, the object's tabs are real tabs: paper bookmark, ribbon, divider. A plain blue button doesn't get in; the check stays, because the player looks for it.
- `tint(img, color)` does degree 1. `paper`, `wood`, `fabric` and `metal` are the base of degree 3. Text then stops being blue: use the material's own dark ink, with contrast of 4.5 or more. Gold, red and green call for dark text of the same family, not blue.
- `Shape.dialog(x0, y0, x1, y1, cancel=, close_x=)` gives you the dialog window ready, with the check bump and the X notch, and returns where the buttons go.
- A screen has **one** degree. Half paper and half blue panel looks like a mistake.
- Requests like "realistic", "colourful", "with the look of" and "redefine" are degree 3. Start with the reference board.

### Research the place, not just the screen

The game has already drawn almost everything a mod wants to show: the grocery, the florist, the hospital, the book stall, the child's room. Copy materials, colours and objects from there. Players recognise it without knowing why.

Before drawing, make a **reference board** with four parts and keep the image in `PROJECT.md`:

| Part | Question | Command |
|---|---|---|
| **Screen** | How does the game solve this today? | `ts3.py layouts shop`, `ts3.py screen Shop` |
| **Place** | Where in town does it happen? | `objects.py find grocery`, `objects.py study grocery` |
| **Things** | Which real objects show up? | `objects.py sheet apple#foodWhole,lettuce#lettuce_whole` |
| **Data** | Real names, prices, categories? | `objects.py table Ingredients CanBuyFromStore=True` |

- Internal names are in English. Try synonyms: grocery, market, food, shop.
- `place` returns the building's photo and all its textures. **Pick the colours from there with an eyedropper** and note: material, colour, where it is used. Example, the grocery: green `#3f8a4e` and white striped awning, cream wood, orange cornice, wine frame, full shelf at the back.
- Choose **one** strong trait of the place (the awning, the sign, the counter) and at most two supporting ones. The whole place doesn't fit on a screen.
- Never invent a product, price or name the game already has.
- Also read what the original screen does well. A screen that "redefines the experience" must keep everything the old one did, and improve what was tiring. List both.

### Realistic and colourful, without leaving The Sims 3

"Realistic" here means **looks made of real things**, in the game's light. It is not an internet photo, nor glossy 3D.

1. **A real object is the photo of the game's model**, big, with a contact shadow underneath. No pictogram in place of the product.
2. **Material has texture and thickness.** Wood has grain and a rounded corner, fabric has folds and fringe, paper has fibre, metal has a short reflection. Draw with `wood()`, `fabric()` and `paper()`, in the colours taken from the place.
3. **Vivid colour has an address.** Content and the place's strong trait are colourful; what holds the reading (text, price, buttons) sits on a calm, light background. A ratio that works: 60% neutral material, 25% content, 10% place colour, 5% highlight.
4. **One highlight only**, with the warmest colour on the screen, on the primary action.
5. **Everything in the same light**, from top and left, with the same short shadow. A realistic thing with a different light looks like a collage.
6. **Fill it the way the place is full.** An empty shelf looks like a bug. If there are few items, use a smaller shelf.
7. **Things are supported.** A product rests on a board or in a basket (`set_down()`), never floating on a card.

### Where the screen shows up

| Moment | Category on load | Position reference, at 1024x768 |
|---|---|---|
| Create a Style and CAS | `UICategory.CAS` | panel on the left; see `CASClothing` |
| Live Mode, next to the game | `UICategory.HUD` | the bar takes 0 to 640 across and the bottom 165 (`HUDSimDisplay`); drawers, from 618 to the right (`HUDInventoryPanel`) |
| Buy and build | `UICategory.BuildBuy` | bottom left corner, 268x159 (`Buy`) |
| Window that pauses the game | `UICategory.Dialogs` | centred; the original shop uses 929x665 (`Shop`) |

The whole screen must fit in 1024x768 with a margin of 14. A panel that lives alongside the Live Mode bar is 580 tall at most. **List bigger than the grid:** pages when the player searches by position (up to about five), a scrollbar when the list is long or of unknown size. Never both.

### When the screen replaces an existing one

**Change the face, keep the engine.** The game already knows how to buy, sell, charge, store in the inventory and warn when money is short. Call those functions instead of redoing them:

- Find out with `ts3.py api CLASS`. In the shop: `ShoppingModel` has `BuyMultipleItems`, `TotalFunds`, `SaleActive`, `SaveCart` and the shop's name; the household's money is in `Household.FamilyFunds`.
- If the engine refuses or errors, open the original screen. The player can never be unable to buy because of your mod.

**Shopping, what the player expects:** see the product, the price and how many they already have; add with one click and remove with another; see the total and the money left changing at once; empty the cart with a way back; and the pay button saying the amount. Without money, the button is disabled and the total changes colour **and** shows how much is missing. Leaving with a full cart asks once.

### Colour outside blue: how to declare it

In `PROJECT.md`, one line with names of game screens or `place:MODEL`, separated by spaces. Free text doesn't work:

```
color reference: HUDAdventureJournalDialog place:fishingChest
```
