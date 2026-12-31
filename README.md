# Sims 3 UI Studio

**A UI kit with which your AI assistant builds mod interfaces that look like they shipped with The Sims 3.**

You say what the player should be able to do. It asks you a few plain questions, draws finished screens **out of the game's own pieces** (frames, buttons, tabs, colors, fonts and objects, read from your own copy of the game), measures them, has them reviewed, and lets you choose by looking.

![A corner market: shelves with fruit and vegetables, a cold case, a shopping cart being filled by dragging, a receipt and a checkout counter](docs/images/market-creative.png)

*"A market where I drag items into the cart, in the style of a real store, with walls and everything." That was the whole request.*

**Contents:** [Why](#why-it-exists) · [Like the game or creative](#like-the-game-or-creative) · [Examples](#three-requests-each-solved-both-ways) · [What it asks you](#what-it-asks-you) · [How it works](#how-it-works) · [Getting started](#getting-started) · [Tools](#the-tools) · [Limits](#honest-limits) · [Legal](#legal)

## Why it exists

I'm tired of seeing new mods come out, each one with its own interface, and nothing matching. One has a flat black window, the next looks like a website, the next is a grey box from another decade. Each may be a great mod. Together, they make the game look like a pile of different programs.

I don't blame modders for that. The Sims 3 never came with a UI kit. Making a screen that fits means digging textures out of the game files, guessing sizes and colors, and learning design on top of learning to mod. Most people understandably skip it.

So this kit does that part. **If every mod starts from the same original pieces, mods made by people who never met still match each other, and match the game.**

## Like the game, or creative

Every request can be answered in two ways. The kit does both, and asks which one you want.

| | **Like the game** | **Creative** |
|---|---|---|
| In one sentence | Nobody can tell it came from a mod | The screen *is* the place or the object of the story |
| It starts from | The original game screen that does the closest job | The shop, the newsstand, the corkboard: where it would really happen |
| Frame, buttons, tabs | The game's own, same pieces and sizes | The game's shapes, remade in wood, paper, steel or fabric |
| How the player learns it | They already know it | They recognize the thing: a cart, a receipt, a price tag |
| Best for | Screens used many times a day, next to other game panels | A visit, a special moment, the face of your mod |
| The price you pay | It is less memorable | It takes more of the screen, and fits fewer items |

**What never changes, in either one:** light comes from the top left; close is at the top right and the main action at the bottom right; there is one main action per screen; every button reacts to the mouse; text has room to grow in other languages. That is why a creative screen still feels like an expansion instead of another game.

## Three requests, each solved both ways

These are **design previews**. They have not run inside the game yet. Each folder has the scripts that draw them and a `PROJECT.md` with the reasoning.

### 1. A market where you drag food into the cart

| Like the game | Creative |
|---|---|
| ![The game's shop window with food on the left and the cart on the right](docs/images/market-game.png) | ![The inside of a small market](docs/images/market-creative.png) |
| The game's own **Shop** window: same two panels, same tabs, same item frames. What is new is dragging. The food you pull leaves a faded copy behind, and a dashed area shows where to drop it and what it will add. | There is no window. The **shelves are the list, the cart is the cart, the receipt is the total and the counter is the confirmation**. You see the pile grow, and take something back with the minus on the receipt. |
| *Choose it for ordering from the phone.* | *Choose it for a trip to the store.* |

Food names and prices come from the game's own `Ingredients` table. [See the files](examples/market)

### 2. Subscribing to newspapers and magazines

| Like the game | Creative |
|---|---|
| ![A wide blue window with a list of titles and the details of the chosen one](docs/images/newsstand-game.png) | ![A green street newsstand with six covers, an order slip and a mailbox](docs/images/newsstand-creative.png) |
| The wide window with the check button, from the **class schedule**. List on the left, the chosen title on the right: what your Sim gets, the day it arrives, and the price by week or by month. | A **street newsstand**. You recognize a magazine by its cover, as in real life. The slip is the form, and mailing it is the confirmation. Titles you already get have a green tag. |
| *Choose it to compare prices quickly.* | *Choose it to make people want the magazine.* |

The covers are drawn from game objects, and their names are ordinary text, so they can be translated. [See the files](examples/newsstand)

### 3. The game's phone, adapted

| Like the game | Creative |
|---|---|
| ![The game's smartphone with twelve services and a reminder that the fridge is empty](docs/images/phone-game.png) | ![A phone table next to a corkboard with nine service cards](docs/images/phone-creative.png) |
| The body is the game's **original smartphone**. The long menu of services became a home screen: each service is one click away. A reminder at the top says what the house needs now. | A **corner of the kitchen**. Each service is a card on the corkboard, with its price in view before you call. What the house needs today is pinned to the right card. |
| *Choose it for anywhere: it doesn't cover the game.* | *Choose it for the phone at home.* |

The market and the newsstand show up in both phones: screens from one mod family should know each other. [See the files](examples/phone)

### Where the rules came from: modular furniture

![Four states of a blue panel for swapping the parts of a chair: choosing the back, the drawing folded away, saved furniture, and a piece with six parts](docs/images/modular-furniture.png)

This one was **not made by the kit**. It is the work that came before it, and the kit's rules grew out of getting it right. It is a like-the-game panel that opens below Create a Style, to swap the parts of a chair (back, seat, support) and save the result. From left to right:

1. Choosing the back.
2. The drawing folded away, leaving more room for the parts.
3. Saved furniture.
4. A piece with six parts, split into pages.

The kit now has this panel **ready to reuse**. It can cut any game object into parts, so the same shape works for a chair, a car or a doll. Here it is with a chair from the base game, drawn by the kit alone:

![Four states of the same kind of panel, made by the kit: choosing the back of a base game chair, the drawing folded away with the seats, saved chairs, and an empty list](docs/images/work-panel.png)

[See the file](examples/workpanel)

The furniture panel belongs to a mod still in development and testing, so there is nothing to download yet. The image is a computer rendering of the layout, not a game screenshot. The wooden parts were made by a friend. The panel's text is in Portuguese: *Cadeira* is chair, *Encosto* is back, *Assento* is seat and *Apoio frontal* is front support.

### More examples

Two earlier requests, each with five options. Their text is in Portuguese, because the requests were.

<details>
<summary><b>A gym: join to use the equipment, pay weekly or monthly, or run your own</b></summary>

| | |
|---|---|
| ![Membership window with day, weekly and monthly plans](docs/images/gym-a.png) | ![Notebook with a membership card and a week of training stamps](docs/images/gym-b.png) |
| ![Three small windows: use the treadmill, training in progress, treadmill broken](docs/images/gym-c.png) | ![Locker room with plans on shelves, towels and juice](docs/images/gym-e.png) |

![A gym manager screen with the gym floor, prices, staff and a broken treadmill](docs/images/gym-d.png)

</details>

<details>
<summary><b>A fishing club: what I've caught, which bait gets the rest, and a weekly tournament</b></summary>

| | |
|---|---|
| ![Grid of 21 fish with silhouettes for the missing ones](docs/images/fishing-a.png) | ![Small window with three missing fish and their bait](docs/images/fishing-b.png) |
| ![Chains linking bait to fish](docs/images/fishing-c.png) | ![Wooden wall with mounted fish, blackboard and treasure chest](docs/images/fishing-d.png) |

![Open fishing journal with a swordfish](docs/images/fishing-e.png)

Some fish names here were translated by hand and don't match the official ones.

</details>

## What it asks you

You don't need to know design words. Questions come in small groups, each with a suggested answer, so **"yes to all" is a valid reply**. Each group uses what you said in the one before.

**First, the direction**

1. **What is the look based on?** Totally on the game's own UI, on something of the game (a place, a building, an object), or both to compare.
2. **How many variations do you want to see?** 2, 3 or 5. Never just one: it is easier to choose by comparing.
3. What will the player be able to do? Tell it like a scene.
4. Where does it open? Clicking an object, on the phone, beside a panel the game already has open, a button on screen, or by itself.

**Then, what it is based on**

5. Which game screen should it feel like? You get three, in images.
6. Is it a window of its own, or a piece of a panel the game already shows?
7. Which place or object? You get three from the game, in images.
8. How far does it go: details, the place inside a game window, or the whole skin?

**Then, how it is used**

9. Does the player click, drag, or both?
10. Does the game stop while it is open, or does the change show live?
11. What can never be missing, and what can be hidden?
12. Can you send a full-screen screenshot of that moment?

**Last, only what matters for your screen:** a look you want to avoid, how many items it shows, expansions, languages, content by other people, animation and sound, screen size.

Before drawing, it reads everything back in five lines, so you can correct it while that is still cheap. More variations cost more time and more of your AI quota: three is a good number, five for the main screen of a mod.

### Already have a mod?

Then the questions wait. First it makes an **overview of the whole mod**: every screen, every game dialog, what the mod touches, and the original game screen most like each one. From there it proposes **where each thing belongs in the game's UI**: a menu, a corner note, a panel stuck to Create a Style, or a window of its own. You approve that map, and only then does it draw.

## How it works

1. **It measures your game.** The tools read the original layouts and textures from your installation. Colors, sizes and animation timings come from there, not from the AI's memory.
2. **Every screen starts from a real one.** The AI finds the game screen that does the closest job, opens it piece by piece and builds from it. New parts are drawn in the same materials.
3. **You get different ideas, not different colors.** A script compares the outlines and rejects options that are the same screen dressed differently.
4. **Scripts measure the result:** clipped shadows, crooked icons, low contrast, uneven gaps, text with no room for other languages, buttons that don't react.
5. **Someone else reviews it.** An AI agent that didn't draw the screen looks at enlarged crops and lists defects. For the six screens above, the first review found 56. Options are only released when both lists are empty.
6. **You choose by looking.** Pick a letter, or mix them: "B with the cart from D".
7. **Then it becomes a mod.** The guide goes on through every situation of the screen, a clickable prototype, a test with someone who never saw it, the code, and a checklist to run inside the game.

**Already have a mod?** The kit can redraw its screen while keeping every control its script looks for, and save it as a new file. If the mod isn't yours, ask its author before publishing.

## Getting started

You need:

- The Sims 3 on Windows
- Python 3.9 or later
- An AI assistant that can read files and run commands, such as Claude Code, Codex or Cursor
- .NET Framework 3.5, only when you reach the code step

1. Download this repository and install the two libraries:

   ```
   pip install pillow numpy
   ```

2. Create `tools/game.txt` containing only the path to your game, for example `C:\Program Files (x86)\Origin Games\The Sims 3`.

3. Check that it can read your game by drawing one of the examples:

   ```
   python examples/market/a.py
   ```

   Open `examples/market/options/A/drawing.png`. The first run reads the whole game and can take a few minutes; the next ones are fast.

4. Open the folder in your AI assistant and ask:

   > Read all of CLAUDE.md first, and each part of guide/ only when you reach its stage. I want an interface for my mod: [what the player will be able to do]. I don't know design: ask me the questions and show me options as images.

Write in any language: the AI answers in yours.

**Not happy with something?** Say it your way: "it's crooked", "I don't get this icon", "it looks like a mod". The guide has a chapter that goes from complaints like these to their cause.

## The tools

Your AI runs these. You can too: each one prints its commands when you run it alone.

| Tool | What it does |
|---|---|
| `ts3.py` | Opens original screens and textures, measures them, finds official names in any language |
| `objects.py` | Finds, studies and photographs the game's objects and buildings, or just a part of them, reads its data tables (prices, levels, baits) |
| `factory.py` | Builds a whole screen from a short description |
| `assembler.py`, `sculptor.py`, `materials.py`, `controls.py`, `icons.py` | Draw custom scenes: wood, paper, steel, fabric, buttons, sliders and icons |
| `details.py`, `finish.py`, `check.py` | Measure the drawing and crop every component for review |
| `validate.py` | The ten gates a screen must pass, from the idea to the test in the game |
| `behavior.py` | Clickable prototype, motion and code checks |
| `overview.py` | The whole of an existing mod on one page, before redesigning it |
| `adapt.py` | Swaps the screen of an existing mod |

| Folder or file | What it is |
|---|---|
| `CLAUDE.md`, `AGENTS.md`, `SKILL.md` | What the AI reads first |
| `guide/` | The design guide, split by stage so the AI only reads what it needs |
| `examples/` | The three requests above, plus `workpanel` (changing the parts of one object) and `panel` (a small sample with its code and tests) |
| `REVIEWER.md`, `PLAYER.md`, `JUDGE.md` | Instructions for the reviewer, the test player and the final judge |

## Honest limits

- **No screen made with the kit has been tested inside the game yet.** The previews are drawn outside it, with a lookalike font. Trust them for the design, not for behavior. Dragging, for example, is drawn but not programmed.
- Food prices are the game's. Prices of services and subscriptions, and what each magazine gives, are samples.
- It needs an AI assistant, and five polished options use a good amount of its quota.
- It makes interfaces. The mod's gameplay is still yours to write.

Tried it and something looked wrong? [Open an issue](../../issues) with a picture. "This corner looks odd" is a perfectly good report.

## Legal

The tools and the guide are under the [MIT License](LICENSE): use them, change them and share them, keeping the credit. It does not cover the EA artwork in the example images.

This is a fan project, not affiliated with or endorsed by Electronic Arts. The Sims belongs to Electronic Arts. The repository has no game files: the tools read them from your own copy and keep them in the local `game` folder, which you shouldn't publish. The example images show The Sims 3 artwork, which belongs to EA.
