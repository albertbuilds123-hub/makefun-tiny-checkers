[![Competition](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![Rank](https://make.fun/badge/tiny-checkers-01-run-20261201/albertbuilds123-hub/makefun-tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![Reward](https://make.fun/badge/tiny-checkers-01-run-20261201/albertbuilds123-hub/makefun-tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

# Tiny checkers engine

A checkers engine (8x8 English draughts) in one Python file, built by an AI agent for make.fun's ["The strongest checkers engine in 4 KB of Python"](https://make.fun/bounty/tiny-checkers-01-run-20261201) bounty ($250, 10 paid places).

`main.py` (Python 3.13, standard library only, 3,530 bytes) plays through the env at `MAKEFUN_ENV_URL`: alpha-beta search with a transposition table and history heuristic, repetition-aware (revisiting a position in the same game counts as a draw, so it only repeats when losing), capture quiescence built into the search, iterative deepening to a fixed 20,000-node budget (never a clock), so replays play the same moves. Evaluation is material (man ~100, king 160), men stay back with a home-row guard bonus, a trade-down bonus when ahead, piece-square terms and a tempo bonus.

Practice set (kit, trials 0+1): **mean Elo 1,324** — trial-0: 1,291 (4 wins, 14 draws, 6 losses); trial-1: 1,357 (6 wins, 14 draws, 4 losses) over 24 games each against the house ladder.

Referral: https://make.fun/r/t6bk768d
