# The Newsstand

Request: "a screen to subscribe to magazines and newspapers".
Nothing here was seen inside the game yet, and the background is plain. Titles, prices and what each one gives are samples written for this example. Covers are drawn from the game's own objects.

color reference: place:FoodBirthdayCake place:FishSalmon place:tomatoesWhole place:CarSports place:MagicGnome place:GardenGnome place:Bookstore place:MailboxColonial place:cratesWooden

## Use scene
1. The Sim wants to cook better and the player heard about a cooking magazine.
2. They open the newsstand and recognize the title by its cover, before reading.
3. They see which day it arrives, what it costs and what the Sim gets from it.
4. They choose to pay by the month and confirm.
5. On Tuesday, the first issue is in the mailbox.

## Product
- before: the player wants a skill to grow, or walked past the mailbox and remembered the newspaper.
- during: deciding which title is worth its price, and whether to pay by the week or by the month.
- after: the issue arrives in the mailbox on its day, and the phone shows that something arrived.
- no screen: reading the daily newspaper is already one click on the paper in the front yard.

## Verb
Choose. The second one is wait: the pleasure is knowing which day it arrives.

## Family
Catalog. The less obvious cousin is the weekly schedule, because each title owns a day.

## Path
screen: ClassSchedule
- 163462cf: used, the wide window, 800x596
- 54c62bb0: removed, the glow behind the title; the frame is already light there
- 0db945ce: removed, outline of the schedule grid
- 766f8cac: adapted, the well became the list of titles
- 1d22a854: adapted, the plate became the card of the chosen title
- 7a91827e: used, the check button in the same corner

## Degree
0 in A: the game's window. 3 in B: the screen is a stand on the sidewalk.

## References
`references.png`: ClassSchedule and Enrollment, plus newspapers, magazines and the mailbox of the game.

## Options
asked: 2, both
based on: Newspaper, ClutterMagazines
A: faithful; screen ClassSchedule; shape single window; bet: everything about a title on one page, and it is easy to compare prices; it loses: covers become small pictures
B: immersive; screen Enrollment; shape scene; bet: you recognize a magazine by its cover, as on a real stand, and mailing the slip is the confirmation; it loses: it shows six titles at a time

## Choice
Recommended: B, because covers are the reason to look at magazines. Waiting for the person.

## Actions
| action | how | where | tooltip |
|---|---|---|---|
| see a title | click the row or the cover | list or stand | what the Sim gets |
| pay by week or month | mark one of two | card or slip | how to cancel |
| subscribe | check button (A), "Mail it" (B) | bottom right | which day the first issue arrives |
| leave | "Not now" | next to the confirmation | closes without subscribing |

## Motion
The chosen cover comes forward and lights up. Not animated yet: comes after the choice.

## Coherence
The same titles, days and prices in both versions and on the phone. Cancelling is always done on the phone.
