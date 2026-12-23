# NFPS

[![tests](https://github.com/InfinityFactory/nfps/actions/workflows/tests.yml/badge.svg)](https://github.com/InfinityFactory/nfps/actions/workflows/tests.yml)

An engine for first-person shooters on the NES: walls in perspective, built from
thousands of ready-made tiles, enemies, a boss, weapons, music and sound
effects, in a real 6502 ROM that runs at 30 to 60 frames per second on an
emulated console.

It comes with a complete game, **Steel Fortress**: a story told in
pictures, ten levels, seven kinds of soldiers, three weapons, locked and secret
doors, and a giant boss at the end. Take the engine and make your own.

<img src="games/steel-fortress/docs/title.png" width="256" alt="Title screen of Steel Fortress"> <img src="games/steel-fortress/docs/story.png" width="256" alt="The hero, Sergeant Rufus Bellamy, in the introduction"> <img src="games/steel-fortress/docs/results.png" width="256" alt="Results between two levels">
<img src="games/steel-fortress/docs/ice.png" width="256" alt="Snow troopers in the ice store"> <img src="games/steel-fortress/docs/mirrors.png" width="256" alt="An officer in the mirror hall"> <img src="games/steel-fortress/docs/boss.png" width="256" alt="The boss, an armoured giant with a cannon for an arm">

Winter 1949. The war is over, but Baron Morgen still has an army in his
fortress, and it has stolen every bell in the valley of Orlo to cast a giant.
Sergeant Rufus Bellamy, from a long line of bell makers, goes in through the
drain: his sister Ida is a prisoner up there, and she knows how bells break.

## Play Steel Fortress

Download the zip file of the [latest
release](https://github.com/InfinityFactory/nfps/releases/latest), or take the
two files from `dist/` in this repository.

- **In a browser**: open `steel-fortress.html`. It is a single file with
  the ROM and the [jsnes](https://github.com/bfirsh/jsnes) emulator inside.
- **In an emulator**: load `steel-fortress.nes`. It needs MMC5 support
  (mapper 5).

| Action | Keyboard (web page) | Controller |
|---|---|---|
| Move and turn | Arrow keys | D-pad |
| Strafe | Shift + left/right | B + left/right |
| Circle around what is ahead | Shift + up + left/right | B + up + left/right |
| Fire | Space | A |
| Change weapon | Q | Select |
| Start, skip the story, map of what you have seen | Enter | Start |

Circling keeps a soldier in the middle of the view while you move around them,
best from about a cell and a half away. Against a wall, the view stops with you.

Push against doors to open them, and against walls that you do not trust. Each
level needs a key to get out; health, ammunition, weapons and score come along
to the next one. If you die, the level starts again. After each level you get a
code: press Select at the title and enter it to start from there.

<img src="games/steel-fortress/docs/map.png" width="256" alt="The map of the first level, half explored">

The map shows only what you have seen.

| Level | | New |
|---|---|---|
| 1 | The Drain | Riflemen |
| 2 | The Barracks | Officers, the shotgun |
| 3 | The Cells | Commandos, a locked block |
| 4 | The Ice Store | Snow troopers and long corridors |
| 5 | The Railway | Heavies, the machine gun |
| 6 | The Foundry | Stokers around the furnaces |
| 7 | The Archive | A maze with four secret doors |
| 8 | The Mirror Hall | Red guards; left and right are the same, almost |
| 9 | The Baron's Rooms | Ambushes behind every door |
| 10 | The Crucible | The boss |

## How it works

- One ray is cast for each edge of the 26 strips, 8 pixels wide, that make up
  the window. The slope between two rays selects slanted edge tiles, so walls
  have smooth outlines rather than 8-pixel steps.
- Walls are drawn by picking tiles, not pixels: about 13,700 brick and door
  tiles are precomputed for up to 35 wall heights, from a greyscale drawing of
  the stones. Light falls off with distance and near ceiling and floor. Walls
  seen at an angle have their own tiles, where the courses of stones run
  towards the horizon. On near walls each stone is cut in eight pieces, chosen
  by the position on the wall.
- The MMC5 does what a plain cartridge cannot: extended attributes choose a
  bank and a palette for every tile, its multiplier speeds up the ray casting,
  and a scanline interrupt updates the attributes while the TV draws the HUD.
- Only the columns that changed are drawn again. Up to ten of them are replaced
  on screen in a single vblank; beyond that, the image is double buffered and
  copied over two. So standing and turning slowly often run at 60 frames per
  second, and running at 30.
- A ray between two that hit the same side of the same wall goes straight to it,
  without searching the map.
- The ray code is written out once for each quadrant, and the wall columns once
  for each height, so the inner loops have almost nothing left to decide.
- The cartridge is 128K of program, 1 MB of graphics (the MMC5 maximum) and 8K
  of extra RAM, where the map of the level is: so doors can disappear.
  Sprites are precomputed in 16 sizes.
- The pictures of the story are 256 x 128 pixels with 512 different tiles, each
  with its own palette, again thanks to extended attributes.

## Build

You need [cc65](https://cc65.github.io) and Python 3 with Pillow:

```sh
brew install cc65
python3 -m venv .venv && .venv/bin/pip install pillow
make PY=.venv/bin/python
```

The build stops if a level cannot be finished: border open, key, exit, soldiers
or items out of reach. `make test` (needs Node) has a bot finish the ten levels,
one of them hunting every soldier and secret, then tries random buttons, an
idle player, doors, codes, death, the screens between levels and the ending.
`games/steel-fortress/test/bot.mjs 1 10 30` plays the whole game in one go.

## Make your own game

Copy `games/steel-fortress` to `games/my-game`, change what you like, then:

```sh
make GAME=my-game PY=.venv/bin/python
```

Before you share your game, replace the pictures, maps, story, music and sounds
of Steel Fortress with your own: they are not free to reuse. See
[LICENSING.md](LICENSING.md).

| Path | Contents |
|---|---|
| `engine/` | NFPS: rendering, sprites, movement, messages, audio, video |
| `tools/` | Turns pictures and data into NES tiles and tables |
| `web/` | Page template and emulator |
| `games/<name>/levels.py` | The maps, drawn with characters, and their colours |
| `games/<name>/story.py` | Pictures, pages of text, codes |
| `games/<name>/level.py` | Soldiers, weapons, messages, songs, sound effects |
| `games/<name>/look.py` | Walls, door, status panel, sprites |
| `games/<name>/art/` | Sprite sheets, drawings of walls and doors, pictures of the story |
| `games/<name>/game.s`, `screens.s`, `hud.s`, `vars.s` | Rules, what happens between levels, status panel and variables, in 6502 assembly |
| `games/<name>/page.json` | Title and help of the web page |

New levels, a new story, new pictures or different soldiers need only the `.py`
files and `art/`.

### What a game provides

The engine knows nothing about health, keys or bosses. It calls these routines:

| Routine | Called | What it does |
|---|---|---|
| `game_init` | At power on, with the 3D view off | Shows the title, then `loadlevel` and `window` |
| `game_tick` | 60 times a second | Rules of the game; `jmp move` lets the player walk |
| `game_wall` | The player pushes a wall | A = kind of wall, Y = its cell in `map` (see below) |
| `game_pose` | For each soldier on screen | X = entity. Returns A = pose, Y = set of sprites |
| `game_message` | Once or twice per image | Returns A = message to show (`M_...`), or 0. Must not change anything |
| `game_written` | After a message is drawn | Can change its text in `buf` |
| `game_hud` | Once per image | Sets `bgc`, the backdrop colour; prepares the panel, then sets `hready` to `$80` |
| `PANEL` | In vblank (a macro) | Copies the panel tiles; time is very short |

The engine leaves these for the game to read:

- `eaim`: the entity in the crosshair plus one, or 0.
- `evis,x` and `eq,x`: how much of an entity is visible, and how large it is.
- `pad` and `newp`: buttons held, and just pressed.

The game sets `est,x`, the state of an entity (5 or more means down, 7 or more gone), `wpn` and
`gunt`, the weapon in hand and its animation timer. `SFX` and `NSE` play the
sound effects defined in `level.py`.

The renderer needs nearly all of the 2 KB of RAM; variables of the game that are
not in a hurry go in the segment `WRAM`, on the cartridge.

Limits: maps of 16 x 16 cells, 32 soldiers and items in each, 4 palettes for
sprites.

### Levels

`levels.py` explains the characters of a map. `loadlevel` (A = level, from 0)
copies one to `map`, places player and entities and fills `linfo`, the numbers
listed in `engine/entities.s`. Cells are 0 when empty, 1 and 2 for the two
colours of wall, 3 for the exit, 4 for a locked door, 5 for a door, 6 and 7 for
secret doors that look like 1 and 2. To open one, write 0 in `map` and call
`redraw`. What a door needs is up to the game, in `game_wall`.

### Pictures and text

While a picture is on screen the 3D view is off and the game waits, so these
routines (in `engine/screen.s`) can be called one after the other:

| Routine | What it does |
|---|---|
| `picture` | Shows picture A, a number `PIC_<name>` |
| `typetext` | Writes the text at `p` a letter at a time, then waits for fire |
| `showmap` | Shows the cells of the level the player has seen, until a button is pressed. Icons and colours are in `look.py` |
| `forget` | Clears what the player has seen: for a new level |
| `tell` | Tells story A: pictures and pages from `STORY` in `story.py`. Start skips it |
| `window` | Back to the 3D view |

Pictures are 256 x 128 PNG files in `art/story/`, already in NES colours: four
palettes of three colours plus one shared by all. `tools/picture.py` turns any
picture into one. Those of Steel Fortress are computed, not drawn: `paint.py`
renders the scenes described in `scenes.py` (it also needs numpy).

```sh
PYTHONPATH=tools python3 games/steel-fortress/paint.py valley hero
```

### Sprite sheets

Draw a sheet on a solid magenta background and cut it:

```sh
python3 tools/cut_sheet.py drawing.png games/my-game/art/officer.png soldier
```

Soldiers and the boss (`boss`) have ten figures in two rows of five: four walk
steps, aiming, firing, hit, two falling, dead. Weapons (`weapon`) have three in
a row: at rest, recoil, reloading. In Steel Fortress they go in
`art/pistol.png`, `art/shotgun.png` and `art/machinegun.png`; a weapon with no sheet uses the drawing in `look.py`.

A weapon needs one more argument for each frame: panel of the drawing, x and y
of the point where hand and metal meet, scale, tilt. Light metal also needs the
light that becomes grey and white. The weapons were cut with:

```sh
python3 tools/cut_sheet.py drawing.png games/steel-fortress/art/pistol.png weapon 0,334,440,7.6,0 1,1013,494,8.1,0 0,334,440,7.6,24
python3 tools/cut_sheet.py drawing.png games/steel-fortress/art/shotgun.png weapon 0,440,660,17,0 0,490,660,17.6,-5 1,1330,724,17,0 .32,.8
python3 tools/cut_sheet.py drawing.png games/steel-fortress/art/machinegun.png weapon 0,450,670,17,0 0,462,652,17,-1.5 1,1337,670,17,0 .3,.72
```

The objects on the floor are one row in one drawing; the last argument is how
wide each one is, in pixels, when near:

```sh
python3 tools/cut_sheet.py drawing.png games/steel-fortress/art/items.png items 27,27,18,39,39
```

## Known limits

- Tested in the emulators jsnes and Mesen 2, not on a real console. The vblank
  transfer has very little time to spare.
- With several soldiers in view while running, some images take three frames
  (20 per second): about 8% of them when a bot plays the ten levels.
- The NES shows 8 sprites per line: the boss, soldiers at close range and
  groups may flicker. The engine alternates what is dropped, so that nothing
  stays invisible unless it overlaps something nearer.

## License

Copyright (c) 2026 Infinity Factory.

- **NFPS, the engine, and all code**: free software under the
  [GNU General Public License, version 3 only](LICENSE), with a permission to
  combine it with pictures, maps and music under other terms.
- **The contents of Steel Fortress** (pictures, maps, story, music and sounds):
  [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). Share
  the game unchanged and free of charge; do not sell it. They are not open
  source.
- **The names** "NFPS" and "Steel Fortress" are not covered by these licences:
  give your own version or game a different name. See
  [TRADEMARKS.md](TRADEMARKS.md).
- **jsnes**, the bundled emulator: [Apache License 2.0](web/vendor/jsnes-LICENSE).

[LICENSING.md](LICENSING.md) has the details, file by file. Bug reports and ideas
are welcome; pull requests and patches are not accepted: see
[CONTRIBUTING.md](CONTRIBUTING.md). What changed in each
version is in [CHANGELOG.md](CHANGELOG.md).

NES is a trademark of Nintendo. This project is not affiliated with or
endorsed by Nintendo.
