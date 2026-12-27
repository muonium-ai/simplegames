# Run the games via uv.
#
# Usage:
#   make                          # show help
#   make install                  # uv sync (install/refresh deps)
#   make list                     # list every game target
#   make <game>                   # run a game (see `make list`)
#   make chess PGN=path/to.pgn    # chess replay viewer needs a PGN file
#   make 2048-server              # start the 2048 AI solver Flask service

PY ?= uv run python

GAMES := 2048 asteroid blackjack bricks chess chess-autoplay chess-game \
         flappybird gameoflife genetic-car grid-maze hex-maze \
         klondike minesweeper minesweeper-probability minesweeper-solver \
         multi-snake pong rubiks rubiks-3d snake solitaire \
         spaceinvaders sudoku tetris

EXTRA_TARGETS := 2048-server play-all play-all-auto hub benchmark catalog

.PHONY: help install list $(GAMES) $(EXTRA_TARGETS)

help:
	@echo "SimpleGames - pygame collection"
	@echo ""
	@echo "Common targets:"
	@echo "  make install                  # uv sync (install/refresh deps)"
	@echo "  make test                     # run headless regression tests"
	@echo "  make hub                      # browse games, compare solvers and watch replays"
	@echo "  make benchmark                # compare five Minesweeper solvers"
	@echo "  make catalog                  # rebuild CATALOG.md from the library"
	@echo "  make list                     # list every game target"
	@echo "  make <game>                   # run a game (see 'make list')"
	@echo "  make 2048 ARGS='--headless --seed 42'  # run one seeded round"
	@echo "  make play-all                 # run every game sequentially (ESC to advance)"
	@echo "  make play-all-auto            # run every game in autoplay mode with a per-game timeout"
	@echo "  make chess PGN=path/to.pgn    # chess replay viewer needs a PGN file"
	@echo "  make 2048-server              # start the 2048 AI solver Flask service"
	@echo ""
	@echo "Run 'make list' for the full set of games."

list:
	@printf '  %s\n' $(sort $(GAMES) $(EXTRA_TARGETS))

install:
	@command -v uv >/dev/null 2>&1 || { echo "uv is not installed. See https://docs.astral.sh/uv/"; exit 1; }
	uv sync

hub:
	$(PY) -m hub $(ARGS)

benchmark:
	$(PY) -m hub.benchmark $(ARGS)

catalog:
	$(PY) -m hub.catalog

play-all:
	@./play-all.sh

play-all-auto:
	@./play-all-auto.sh

# The launcher resolves paths and translates common options for each game.
$(filter-out chess,$(GAMES)) 2048-server:
	$(PY) play.py $@ $(ARGS)

chess:
	@test -n "$(PGN)" || { echo "Use make chess PGN=path/to/game.pgn" >&2; exit 1; }
	$(PY) play.py chess -- "$(PGN)"

.PHONY: test
test:
	SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy $(PY) -m unittest discover -s 2048
	SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy $(PY) -m unittest discover -s tests
