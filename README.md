# 0/1 Knapsack Blitz: Fastest Solver Wins

[![0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/adhiejoey/makefun-knapsack-blitz-20261208/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/adhiejoey/makefun-knapsack-blitz-20261208/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in pure Python 3.13 (standard library only, no
network). It reads a batch of cases from `/input/<id>.in` and writes one
optimal total value per case to `/output/<id>.out` — it never reads stdin
and never prints to stdout.

## How it works

Each case is solved by the cheapest exact method for its own shape:

1. **Everything fits** — if the usable items' total weight is at most `W`,
   the answer is the sum of their values.
2. **Exact reduction** — per weight class `w`, at most `W // w` items can
   ever fit, so only the `W // w` largest values of that class are kept.
   (This collapses e.g. 20,000 items with `W = 60` to a few hundred.)
3. **Meet in the middle** — for `n <= 30`: split in half, enumerate both
   halves, sort one half and keep its prefix maxima, then binary-search
   the best partner for every subset of the other half.
4. **Pareto frontier** — otherwise, keep the list of nondominated
   `(weight, value)` pairs, built item by item with a `sorted()` merge of
   the two sorted halves (Timsort merges the runs in C) and a
   strictly-increasing-value prune. The frontier is bounded by
   `min(W, total value) + 1`, so it stays tiny on every case the bounty
   allows.
5. **Plain DP fallback** — if the frontier ever grows past 20,000 pairs,
   fall back to a DP over capacity or over value, whichever is smaller
   (the bounty guarantees one of them is at most 2,000,000 cells).

Edge cases handled: `N = 0`, `W = 0`, every item too heavy, value-0 items,
duplicate items, `W = 10^18`, weights up to `10^12`, values up to `10^9`.
Deterministic, no randomness, no output on stdout.

## Layout

- `main.py` — the whole solver (entrypoint)
- `LICENSE` — MIT
