# The Phone

Request: "adapt the game's phone".
Nothing here was seen inside the game yet, and the background is plain. The services are the ones the game already has, plus the market and the newsstand of the other examples. Prices are samples.

color reference: place:CarTaxi place:CarPolice place:CarServiceFiretruck place:accessorybucket place:CarBusSchool place:FoodPizza place:Wrench place:TelescopeNotebook place:PhoneTableModern place:TeddyBear place:MailboxColonial place:tomatoesWhole place:lettuce place:bellPeppers place:FoodBirthdayCake place:FishSalmon place:ClutterWallCorkboard place:cratesWooden

## Use scene
1. The shower breaks in the morning, and the bus arrives in an hour.
2. The player opens the phone and the repair service is already asking for attention.
3. They click it, see the price and call.
4. Later, the same place says that the fridge is empty and takes them to the market.
5. They hang up and go back to the game.

## Product
- before: something broke, ended or is about to happen, and the player remembers the phone.
- during: deciding who to call now, knowing what the house needs and how much each service costs.
- after: the car of the service arrives at the door, and the reminder is gone from the phone.
- no screen: answering a call and calling the fire department in a fire already happen without a menu.

## Verb
Ask for help: the house has a problem and somebody out there solves it.

## Family
List of contacts. The less obvious cousin is the opportunities panel, because it also starts from what is missing.

## Path
screen: SmartPhoneApp_Template
- ab03a96f: used, the body of the phone, at its original size
- 7ece6688: used, the close button, in the same place

## Degree
0 in A: it is the game's own phone. 3 in B: the screen is a corner of the kitchen.

## References
`references.png`: BlogAppDialog and SmartPhoneApp_Template, plus phones, service cars and the corkboard of the game.

## Options
asked: 2, both
based on: PhoneTableModern
A: faithful; screen SmartPhoneApp_Template; shape object; bet: it opens over the game without covering it, and every service is one click away instead of inside a long menu; it loses: small pictures and no prices
B: immersive; screen HUDOpportunitiesPanel; shape scene; bet: what the house needs is pinned to the right card, with the price in view before calling; it loses: it covers the game, so it is for home and not for the street

## Choice
Recommended: A everywhere, B when the Sim uses the phone of the kitchen table. Waiting for the person.

## Actions
| action | how | where | tooltip |
|---|---|---|---|
| open a service | click its picture or card | screen or board | name and price |
| solve what is missing | click the reminder | top of the screen (A), note (B) | what opens |
| call | "Call" button | under the phone (B) | when they arrive |
| close | X (A), "Hang up" (B) | phone | back to the game |

## Motion
The reminder arrives by sliding from the top (A) or is pinned to the card (B). Not animated yet: comes after the choice.

## Coherence
The red number and the yellow note mean the same thing: something is waiting for you. The market and the newsstand have the same pictures as in their own screens.
