# Needs cc65 and Python 3 with Pillow; Node only for the tests.
# make GAME=<folder in games/> builds another game
# Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
PY ?= python3
GAME ?= steel-fortress
DIR = games/$(GAME)
OUT = build/$(GAME)
export GAME_DIR = $(DIR)

all: dist/$(GAME).html

$(OUT)/tables.inc: $(wildcard tools/*.py $(DIR)/*.py $(DIR)/art/*)
	$(PY) tools/build_assets.py $(OUT)

dist/$(GAME).nes: $(wildcard engine/* $(DIR)/*.s) $(OUT)/tables.inc
	mkdir -p dist
	ca65 -g engine/nfps.s -I engine -I $(DIR) -I $(OUT) --bin-include-dir $(OUT) -o $(OUT)/game.o
	ld65 -C engine/nfps.cfg $(OUT)/game.o -o $@ -Ln $(OUT)/game.lbl -m $(OUT)/game.map

dist/$(GAME).html: dist/$(GAME).nes web/template.html $(DIR)/page.json tools/build_page.py
	$(PY) tools/build_page.py $(DIR) $< $@

# Each game brings its own tests
test: dist/$(GAME).nes
	sh $(DIR)/test/run.sh

clean:
	rm -rf build

.PHONY: all test clean
