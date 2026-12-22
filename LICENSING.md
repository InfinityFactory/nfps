# What each licence covers

This repository holds two things: NFPS, an engine that anyone can use, and
Steel Fortress, a game made with it. They have different licences.

| Part | Licence |
|---|---|
| Code: `engine/`, `tools/`, `web/template.html`, `Makefile`, `page.json`, and in `games/steel-fortress/` all assembly (`*.s`), the tests and the Python code | [GNU GPL, version 3 only](LICENSE), with the two terms below |
| Contents of Steel Fortress (listed below) | [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/legalcode) |
| The names "NFPS" and "Steel Fortress" | Neither: see [Names](#names) |
| `web/vendor/` (the jsnes emulator) | [Apache License 2.0](web/vendor/jsnes-LICENSE) |
| Documentation (`*.md`) | GNU GPL, version 3 only |

Copyright (c) 2026 Infinity Factory, except `web/vendor/`.

## Contents of Steel Fortress

- Every picture in `games/steel-fortress/art/` and `games/steel-fortress/docs/`.
- The story and all texts shown in the game: `story.py`, and the messages in
  `level.py`.
- The maps in `levels.py`.
- The music and the sound effects in `level.py`.
- The scenes in `scenes.py`, and the drawings that `look.py` and `paint.py`
  contain or produce.

Some of these files are Python. Their functions and the format of their data are
code, under the GPL; what they describe (this map, this tune, this text, this
drawing) is content.

In short, and without replacing the licence, you may share the contents
unchanged, free of charge, if you name Infinity Factory as the author. You may
not sell them, or share changed versions of them. You may change them for
yourself.

## The game as a whole

`dist/steel-fortress.nes` and `dist/steel-fortress.html` hold both code and
contents. You may play them, and share them unchanged for non-commercial
purposes. Their source code is this repository: include it, or a link to it.

## Additional terms for the code

**Permission under section 7 of the GNU GPL, version 3.** You may combine the
code covered by the GPL in this repository with contents under other terms, and
convey the result, for example as one NES program or web page. Contents are
pictures, maps, texts, music, sounds and the numbers that describe levels,
characters and weapons. They do not have to be under the GPL. All program code
of the result, including the rules of the game, must still follow the GPL.

**Names, under section 7(e).** This license does not grant any rights under
trademark law to use the names "NFPS" and "Steel Fortress".

## Names

You may write about NFPS and Steel Fortress, and say that your game is "made
with NFPS" or "based on NFPS", as long as nobody could take it for ours. A
changed version of the engine or of the game needs a different name. See
[TRADEMARKS.md](TRADEMARKS.md).

## Making your own game

1. Copy `games/steel-fortress` and use its code as you like, under the GPL.
2. Before you share your game, replace the contents: pictures, maps, story,
   music and sounds. Until then, use it only for yourself.
3. Give it a name of its own, and publish its source code.
4. Your own contents can have any licence you choose.
