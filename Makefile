# PLEASE GO ON. `make` builds the cartridge; `make test` runs every check;
# `make run` opens it in Stella. The framework is the lab kit, copied into
# kit/: see kit/KIT.md.

NAME     := please-go-on
BOOK     := books/dark-light
KIT      := kit
ROM      := build/$(NAME).bin
GEN      := build/gen
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
PY       := python3
SRC      := $(wildcard src/*.asm src/*.inc $(KIT)/src/*.inc)
SLICES   := 64

all: $(ROM)

$(GEN)/font.inc: tools/font.py $(KIT)/tools/make_font.py
	@mkdir -p $(GEN)
	$(PY) tools/font.py $@

# The book, packed into slices from slice 2 (FIRST_BOOK in src/main.asm).
$(GEN)/book_equ.inc: $(BOOK)/book.toml tools/cart.py tools/engine.py tools/font.py
	@mkdir -p $(GEN)
	$(PY) tools/cart.py $(BOOK) $(GEN) 2

$(ROM): $(SRC) $(GEN)/font.inc $(GEN)/book_equ.inc
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); want=$$(( $(SLICES) * 2048 )); if [ $$size -ne $$want ]; then echo "FAIL: ROM is $$size bytes, not $$want"; exit 1; fi

test: $(ROM)
	$(PY) -m unittest discover tests

run: $(ROM)
	stella -type 3E $(ROM)

# The landing page's screenshots, from the real picture: tools/shots.py.
shots: $(ROM)
	$(PY) tools/shots.py

# The cartridge the landing page plays and offers.
release: $(ROM)
	@mkdir -p downloads
	cp $(ROM) downloads/$(NAME).bin

.PHONY: all test run shots release
