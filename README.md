# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/wantakimax6/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/wantakimax6/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in Python 3.13 (standard library only), built for
[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
on make.fun. It reads a batch of cases from `/input/<id>.in` and writes one
exact maximum-value line per case to `/output/<id>.out`.

## How it works

Every case is guaranteed to meet at least one of four bounds, and the solver
picks the cheapest exact method for each case:

- **All-fit shortcut** — when every usable item fits in the capacity, the
  answer is just the total value.
- **DP over capacity** — when `n × W` is small, a 1-D DP with
  list-comprehension slice updates.
- **DP over value** — when `n × total value` is small, a min-weight-per-value
  DP with the same slice trick.
- **Meet-in-the-middle** — when few items remain (`n ≤ 30`), subset
  enumeration of both halves with a Pareto frontier and binary search.

Before choosing, the solver drops value-0 items and reduces each weight class
to the `W // w` most valuable items of that weight (a feasible solution can
hold at most that many of them). A Pareto-frontier solver stands by as a
fallback for any case outside the promised bounds, so a malformed case
degrades instead of crashing the batch.

## Verification

- All 4 public examples pass (100% correct, including the corrected second
  example: answers `0` and `11`).
- 900 random small cases checked against exhaustive brute force across all
  four bound regimes (small capacity, small values, meet-in-the-middle,
  all-fit) plus edge cases (`N = 0`, `W = 0`, identical items, value 0,
  exact fits, items heavier than `W`) — 0 mismatches.
- Synthetic large tests mirroring each hidden test (15,000-item all-fit
  batches, `N = 20,000` with `W = 4,000` and only 250 usable items,
  meet-in-the-middle at `n = 26/28/30`, `N = 150` with `W = 8,000`,
  `N = 20,000` with `W = 60`, 20 cases of `N = 80–120`, `N = 500` with
  values 1–4, 1,500 small random cases, 40 mixed cases) — all correct, each
  run 48–237 ms locally against 1.0–1.6 s caps.
- Deterministic: two runs produce byte-identical outputs; nothing is read
  from standard input and nothing is printed to standard output.

## Run it

```sh
python3.13 main.py   # reads /input/<id>.in, writes /output/<id>.out
```
