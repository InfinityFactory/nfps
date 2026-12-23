#!/bin/sh
# A bot finishes each level, then random buttons, an idle player, doors, boss, screens, codes, circling and flicker. Six at a time
# Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
cd "$(dirname "$0")/../../.."
xargs -P 6 -L 1 node --no-warnings <<END
games/steel-fortress/test/bot.mjs 10 10 30
games/steel-fortress/test/bot.mjs 9 9 30
games/steel-fortress/test/bot.mjs 4 4 30
games/steel-fortress/test/bot.mjs 1 1 64 12000 all
games/steel-fortress/test/bot.mjs 1 2 30
games/steel-fortress/test/bot.mjs 3 3 30
games/steel-fortress/test/bot.mjs 5 5 30
games/steel-fortress/test/bot.mjs 6 6 30
games/steel-fortress/test/bot.mjs 7 7 30
games/steel-fortress/test/bot.mjs 8 8 30
games/steel-fortress/test/flow.mjs random 4000
games/steel-fortress/test/flow.mjs idle 2500
games/steel-fortress/test/flow.mjs doors
games/steel-fortress/test/flow.mjs boss
games/steel-fortress/test/flow.mjs screens
games/steel-fortress/test/flow.mjs codes
games/steel-fortress/test/flow.mjs map
games/steel-fortress/test/flow.mjs ammo
games/steel-fortress/test/flow.mjs circle
games/steel-fortress/test/flow.mjs sides
END
