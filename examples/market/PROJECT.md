# Corner Market

Request, in the person's words: "a market where I drag items into the cart, in the style of a real store, with walls and everything".
Nothing here was seen inside the game yet. The images use a plain background because no screenshot was given. Food names, groups and prices come from the game's `Ingredients` table. Family funds are a sample.

color reference: place:apple place:tomatoesWhole place:lettuce place:watermelonSlice place:grapes place:bellPeppers place:onionsWhole place:potatoes place:garlic place:lime place:cheeseWedge place:egg place:meatSteak place:foodPrepHotDogs place:foodCookSingleHamburger place:foodPrepStuffedTurkey place:cratesWooden place:Bookstore

## Use scene
1. The fridge is almost empty and there is a party tonight.
2. The player opens the market and sees what is for sale, with the price on each shelf.
3. They grab a watermelon, drag it over and drop it in the cart. The total changes on the spot.
4. They changed their mind about the steak, so they take it back out.
5. They pay, and the food is in the Sim's inventory.

## Product
- before: the Sim is cooking or planning a party and noticed there is nothing left at home.
- during: deciding what to take and how much, while the total stays visible next to the family funds.
- after: the food is in the Sim's inventory, and the phone stops saying that the fridge is empty.
- no screen: buying a single tomato for a recipe already happens by itself when the Sim cooks.

## Verb
Gather: you pick things one by one and watch the pile grow.

## Family
Shop. The less obvious cousin is the inventory, because dragging is already how the game moves things there.

## Path
screen: Shop
- 87d63845: used, left panel, 432x643, same size and place
- cf3582e8: used, right panel, 508x627, same place
- 1d22a854: used, both content plates
- d88f30e4: used, tabs of both panels
- 766f8cac: adapted, both wells became taller because the filters are gone
- 0db945ce: removed, it is the list outline that only shows with the filters
- efcc8e0b: used, "Empty cart" and "Pay", plus the small plus and minus buttons
- 54c62bb0: used, light behind both titles
- 5f5a0e99: used, frame of each food
- 3ed2a546: used, close button in its original cut-out

## Degree
0 in A: it is the game's own shop. 3 in B: the screen is the store itself.

## References
`references.png`: the Shop and Buy screens, plus the foods as the game models them.

## Options
asked: 2, both
based on: groceryGreekRevival
A: faithful; screen Shop; shape double window; bet: the player already knows how to use it, and sees every price and amount in lists; it loses: it looks like any other shop
B: immersive; screen Buy; shape scene; bet: you shop from shelves and see the food pile up in the cart, so the total makes sense without reading; it loses: it covers the game and holds fewer products at once

## Choice
Recommended: B for a trip to the store, A when ordering from the phone. Waiting for the person.

## Actions
| action | how | where | tooltip |
|---|---|---|---|
| add food | drag to the cart, or double-click | shelf | says both ways |
| take it out | drag out of the cart (B), minus button (A) | cart | "One less" |
| pay | button with the total written on it | bottom right | says where the food goes |
| close | X in the top right corner | frame | "Close" |

## Motion
While dragging, the food leaves a faded copy on the shelf (A) and the drop area lights up. Not animated yet: comes after the choice.

## Coherence
Same name, same prices and same cart on the shelf, on the phone and at the counter. The strongest button is always "Pay".
