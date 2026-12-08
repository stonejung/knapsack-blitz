# knapsack-blitz

A fast, exact 0/1 knapsack solver — an entry for make.fun's
["0/1 Knapsack Blitz: Fastest Solver Wins"](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
bounty ($2 in USDC).

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/stonejung/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/stonejung/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

## How it works

One self-contained `main.py` (Python 3.13, standard library only). It reads
a batch of cases from `/input/<id>.in` and writes one maximum value per case
to `/output/<id>.out`. Each case is solved exactly by the cheapest of four
methods, chosen per case:

1. **DP over capacities** when `n * W` is small.
2. **DP over values** (minimum weight per value) when `n * total value`
   is small.
3. **Meet in the middle** when `n <= 30`, with dominated-pair pruning and
   binary search.
4. **Take everything** when all usable items fit in the capacity.

The capacity DP keeps `dp[w]` = best value with weight at most `w` for every
`w`, including the entries above the running weight sum (filled with the best
value so far, never a stale zero), so no value is ever lost at the boundary.
Everything is counted in items and cells, never wall-clock time, and every
order is fixed, so two runs on the same input produce byte-identical output.

## Run it

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

Input format: first line `T`, then per case a line `N W` followed by `N`
lines of `weight value`. Output: one line per case, the maximum total value.

## Local checks

All 4 public examples pass (ex1-brief, ex2-brief, ex3-edges, p1-practice),
plus 3,000 brute-force cross-checked random cases and 600 oracle
cross-checked cases across all four method regimes. The 20-case practice
batch runs in ~0.17 s locally.

## License

MIT — see [LICENSE](LICENSE).
