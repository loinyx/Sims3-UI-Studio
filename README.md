# Parece do Jogo: a UI kit for The Sims 3 mods

*"Parece do jogo" is Portuguese for "looks like it belongs in the game".* · [Leia em português](README.pt-BR.md)

A kit that lets an AI assistant design interfaces for The Sims 3 mods **out of the game's own pieces**: its frames, buttons, tabs, colours, fonts and objects, measured from your own copy of the game. You describe what the player should be able to do. You get back five finished designs to choose from.

![A gym manager screen, with the gym floor, prices, staff and a broken treadmill](docs/imagens/academia-d.png)

## Why it exists

I'm tired of seeing new mods come out, each one with its own interface, and nothing matching. One has a flat black window, the next looks like a website, the next is a grey box from another decade. Each may be a great mod. Together, they make the game look like a pile of different programs.

I don't blame modders for that. The Sims 3 never came with a UI kit. Making a screen that fits means digging textures out of the game files, guessing sizes and colours, and learning design on top of learning to mod. Most people understandably skip it.

So this kit does that part. **If every mod starts from the same original pieces, mods made by people who never met still match each other, and match the game.**

## Examples

Both sets below came from short, plain requests. They are **design previews**, not finished mods: nothing here has run inside the game yet. The text is in Portuguese because the requests were.

### "A gym: you must join to use the equipment, pay weekly or monthly, and you can run your own"

| Signing up | A training notebook |
|---|---|
| ![Membership window with day, weekly and monthly plans](docs/imagens/academia-a.png) | ![Notebook with a membership card and a week of training stamps](docs/imagens/academia-b.png) |
| **Small notices while you play** | **The whole screen as a row of lockers** |
| ![Three small windows: use the treadmill, training in progress, treadmill broken](docs/imagens/academia-c.png) | ![Locker room with plans on shelves, towels and juice](docs/imagens/academia-e.png) |

The image at the top of this page is the fifth one, for the gym owner.

### "A fishing club: what I've caught, where and with which bait to get the rest, and a weekly tournament"

| Close to the original game | Only what's missing in this lake |
|---|---|
| ![Grid of 21 fish with silhouettes for the missing ones](docs/imagens/pesca-a.png) | ![Small window with three missing fish and their bait](docs/imagens/pesca-b.png) |
| **Which fish is bait for which** | **A clubhouse wall with trophies** |
| ![Chains linking bait to fish](docs/imagens/pesca-c.png) | ![Wooden wall with mounted fish, blackboard and treasure chest](docs/imagens/pesca-d.png) |

![Open fishing journal with a swordfish](docs/imagens/pesca-e.png)

The fish, bait, locations and levels come from the game's own data. Some fish names in these previews are translated by hand and don't match the official Portuguese ones.

## How it works

1. **It measures your game.** The tools read the original layouts and textures from your installation. Colours, sizes and animation timings come from there, not from the AI's memory.
2. **Every screen starts from a real one.** The AI finds the game screen that does the closest job, opens it piece by piece and builds from those pieces. New parts are drawn in the same materials.
3. **You get five different ideas, not five colours.** One stays faithful to the game, two rethink the request, one turns the screen into a place or object, and one changes the whole skin to fit the theme. A script rejects ideas whose outlines are too alike.
4. **Scripts measure the result.** Clipped shadows, crooked icons, low contrast, uneven gaps, text with no room for other languages, buttons that don't react.
5. **Someone else reviews it.** A separate AI agent that didn't draw the screen looks at enlarged crops and lists defects. The designs are only released when both lists are empty.
6. **You choose, by looking.** Pick a letter, or mix them: "B with the cart from D".
7. **Then it becomes a mod.** The guide continues through every situation of the screen, a clickable prototype, a test with someone who never saw it, the code, and a checklist to run inside the game.

You can also bring **a mod that already exists**. The kit redraws its screen while keeping every control the mod's script looks for, and saves it as a new file. If the mod isn't yours, ask its author before publishing.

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

2. Create `ferramentas/jogo.txt` containing only the path to your game, for example `C:\Program Files (x86)\Origin Games\The Sims 3`.

3. Check that it can read your game:

   ```
   python ferramentas/fabrica.py molduras
   ```

   It saves a picture of the original window frames inside the `jogo` folder.

4. Open the folder in your AI assistant and ask:

   > Read all of CLAUDE.md first, and each part of guia/ only when you reach its step. Follow the steps and the checks in validar.py. I want an interface for my mod: [what the player will be able to do]. I don't know design: ask me what you need and show me options as images. Answer in English.

The guide and tool messages are written in Portuguese. AI assistants read them fine and can answer in your language.

## What's in here

| Folder | What it is |
|---|---|
| `CLAUDE.md`, `AGENTS.md` | What the AI reads first |
| `guia/` | The design guide, split by step so the AI only reads what it needs |
| `ferramentas/` | Python tools that read the game, build screens and measure them |
| `exemplo/` | Small samples: a wooden noticeboard screen, and a panel with its code |
| `REVISOR.md`, `JOGADOR.md`, `JUIZ.md` | Instructions for the reviewer, the test player and the final judge |

## Honest limits

- **It hasn't been tested inside the game yet.** The previews are drawn outside it, with a lookalike font. Trust them for the design, not for behaviour.
- It needs an AI assistant, and five polished options use a good amount of its quota.
- It makes interfaces. The mod's gameplay is still yours to write.
- Shadows under objects with a raised base can come out weak in room scenes.

Tried it and something looked wrong? [Open an issue](../../issues) with a picture. "This corner looks odd" is a perfectly good report.

## Legal

The tools and the guide are under the [MIT License](LICENSE): use them, change them and share them, keeping the credit. It does not cover the EA artwork in the example images.

This is a fan project, not affiliated with or endorsed by Electronic Arts. The Sims is a trademark of Electronic Arts. The repository has no game files: the tools read them from your own copy and keep them in the local `jogo` folder, which you shouldn't publish. The example images show The Sims 3 artwork, which belongs to EA.
