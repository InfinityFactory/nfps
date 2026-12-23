# Changelog

All notable changes are listed here. Versions follow
[Semantic Versioning](https://semver.org/).

## 1.1.2 - 2026-12-23

- Fixed: with more than 8 sprites on a line, a soldier alone at close range always
  lost the same side, such as a leg. Now the two sides flicker in turn.

## 1.1.1 - 2026-12-23

- Weapons: each frame is cut into sprites that follow hands, sleeves, wood and
  metal, so that colours no longer spread from one to the other.
- Black in place of dark green in the sprites: outlines of hands and sleeves are
  those of the drawings, and green soldiers have black outlines, boots and rifle.
- The nose and mouth of green soldiers are drawn for each size.
- The shadows on skin and red uniforms are brown, no longer dark red.
- Web page: light grey is neutral, as on the console, no longer beige.

## 1.1.0 - 2026-12-23

First public release.

- B + up + left or right: the player circles around a point 1.6 cells ahead, and
  the view turns the other way, so an enemy there stays in the middle.
- Fixed: wrong colours in the first 24 pixels of the top line, in emulators that
  follow the MMC5 closely.
- Tested in the emulators jsnes and Mesen 2, not on a real console.

## 1.0.0 - 2026-12-22

First complete version, not published.

- **NFPS**, an engine for first-person shooters on the NES with the MMC5:
  walls in perspective made of tiles, sprites in 16 sizes, doors and secret doors, a map that grows
  as you explore, pictures with text, music and sound effects.
- **Steel Fortress**, a complete game made with it: a story, ten levels, seven
  kinds of soldiers, three weapons and a boss.
- Tested only in the jsnes emulator.
