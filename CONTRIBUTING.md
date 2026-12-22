# Contributing

Thanks for your interest! Bug reports and ideas are welcome.

## Pull requests and patches

NFPS and Steel Fortress do not accept contributions of code or art: pull
requests are closed without being merged, and patches or diffs pasted into an
issue are not applied, copied or used as a starting point. Every change is made
from scratch by the maintainer. This keeps the copyright of the engine and of
the game in one hand.

So the most useful report is a description, not a fix: what happened, what you
expected, and the steps to make it happen. A fix that comes from your report is
credited to you in the [changelog](CHANGELOG.md).

You are free to change the engine in a copy of your own, and to make games with
it, under the GPL and with a different name: see [LICENSING.md](LICENSING.md)
and [TRADEMARKS.md](TRADEMARKS.md).

## Reporting a bug

Open an [issue](https://github.com/InfinityFactory/nfps/issues/new/choose)
with:

- the version, and whether you play the web page or the ROM;
- the browser, or the emulator and its version, or the console and cartridge;
- the level, what happened, what you expected, and a picture if you can.

Reports from real consoles are especially useful: so far the game has been
tested only in the emulators jsnes and Mesen 2.

## Working on the code (maintainer notes)

- Run `make` and `make test` before every change is committed, and commit the
  new files in `dist/`.
- Nothing may be written to video memory outside the vblank: the tests check it.
- Update `README.md` when behaviour changes, and add a line to `CHANGELOG.md`.
  The version is also in `games/steel-fortress/page.json`.

## Style

- English for code, comments, messages and docs.
- Keep user-facing messages short and say what to do next.

The code is released under the [GNU General Public License, version
3](LICENSE). The contents of Steel Fortress and the names are not covered by
it: see [LICENSING.md](LICENSING.md) and [TRADEMARKS.md](TRADEMARKS.md).
