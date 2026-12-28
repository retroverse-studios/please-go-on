# PLEASE GO ON. `make` builds the cartridge; `make test` runs every check;
# `make run` opens it in Stella. The framework is the lab kit, copied into
# kit/: see kit/KIT.md.

NAME     := please-go-on
BOOKS    := books/dark-light books/one-passenger-short books/night-operator books/signs-of-life
KIT      := kit
ROM      := build/$(NAME).bin
GEN      := build/gen
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
PY       := python3
SRC      := $(wildcard src/*.asm src/*.inc $(KIT)/src/*.inc)
SLICES   := 64
FIRST_BOOK := 2
ART0     := $(shell echo $$(( $(SLICES) - 5 )))

all: $(ROM)

$(GEN)/font.inc: tools/font.py $(KIT)/tools/make_font.py
	@mkdir -p $(GEN)
	$(PY) tools/font.py $@

# The books, packed into slices from FIRST_BOOK (as src/main.asm says),
# in the shelf's order.
$(GEN)/book_equ.inc: $(addsuffix /book.toml,$(BOOKS)) tools/cart.py tools/engine.py tools/font.py tools/art.py
	@mkdir -p $(GEN)
	$(PY) tools/cart.py $(GEN) $(FIRST_BOOK) $(BOOKS)

# The library's pictures, from ART0 (SL_ART0 in src/main.asm).
$(GEN)/art.inc: tools/art.py tools/font.py
	@mkdir -p $(GEN)
	$(PY) tools/art.py $(GEN) $(ART0)

# The colour of every row of every screen.
$(GEN)/rows.inc: tools/mkrows.py tools/art.py tools/engine.py $(KIT)/tools/rows.py $(addsuffix /book.toml,$(BOOKS))
	@mkdir -p $(GEN)
	$(PY) tools/mkrows.py $@ $(BOOKS)

# The report's QR code, and each word's bits in it.
$(GEN)/send.inc: tools/send.py tools/report.py tools/qr.py tools/engine.py $(addsuffix /book.toml,$(BOOKS))
	@mkdir -p $(GEN)
	$(PY) tools/send.py $@

$(ROM): $(SRC) $(GEN)/font.inc $(GEN)/book_equ.inc $(GEN)/art.inc $(GEN)/rows.inc $(GEN)/send.inc
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); want=$$(( $(SLICES) * 2048 )); if [ $$size -ne $$want ]; then echo "FAIL: ROM is $$size bytes, not $$want"; exit 1; fi

test: $(ROM)
	$(PY) -B tests/run.py
	$(PY) -B tools/report.py check

run: $(ROM)
	stella -type 3E $(ROM)

# The landing page's screenshots, from the real picture: tools/shots.py.
shots: $(ROM)
	$(PY) tools/shots.py

# The date spin as a GIF, and the poster, box and label to print, in downloads/.
gif: $(ROM)
	$(PY) tools/spin_gif.py

print: $(ROM)
	$(PY) tools/box_screen.py
	$(PY) tools/print_art.py

# The cartridge the landing page plays and offers.
release: $(ROM)
	@mkdir -p downloads
	cp $(ROM) downloads/$(NAME).bin

.DELETE_ON_ERROR:
.PHONY: all test run shots gif print release
