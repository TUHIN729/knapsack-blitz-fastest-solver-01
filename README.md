# 0/1 Knapsack Blitz — Fastest Exact Solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/TUHIN729/knapsack-blitz-fastest-solver-01/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/TUHIN729/knapsack-blitz-fastest-solver-01/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in pure Python 3.13 (standard library only),
built for the make.fun bounty
[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).
It reads a batch of cases from a file and writes the exact maximum total
value for each case — and it picks the fastest exact method for every
single case, because the score is CPU time.

## How it works

`main.py` reads the batch from `/input/<id>.in` (the only file in `/input`)
and writes one answer line per case to `/output/<id>.out`. Standard input
is closed and standard output is not read, so answers go only to the file.
Input format: first line `T`, then per case a line `N W`, then `N` lines
`weight value`. Output: one line per case, the exact maximum total value.

Every case is guaranteed to meet at least one of four bounds, and the
solver dispatches per case to the cheapest exact method for a bound that
case meets:

| Bound the case meets | Method used |
|---|---|
| Every usable item fits (`total weight <= W`) | Sum of values — no DP at all |
| `n * W <= 2,000,000` | DP over capacities: `dp[c]` = max value at weight `<= c` |
| `n * total value <= 2,000,000` | DP over values: `dp[x]` = min weight reaching exactly value `x` |
| `n <= 30` | Meet in the middle: enumerate both halves, Pareto-prune, bisect |

(Usable = weight `<= W`; zero-value items are dropped — they can never
raise the answer. `n` counts usable items only.)

When several bounds hold, the solver compares the estimated cell counts
(`n*W` vs `n*total value` vs `~2^(n/2)` subset pairs) and runs the
cheapest. A Pareto-frontier solver is kept as a fallback for any case
that meets none of the four bounds.

## Why it is fast

- **One fast parse**: the whole input is read once and split into ints
  with a single `map(int, data.split())` — no per-line I/O.
- **Single-pass comprehensions**: both DPs update a whole slice in one
  list comprehension (`dp[w:] = [b+v if b+v>a else a for a,b in
  zip(dp[w:], dp[:lim-w])]`). This benchmarked about 2x faster than the
  equivalent C-level `map(max, ...)` formulation on the kit's shapes.
- **No wasted work**: unusable items (heavier than `W`) and zero-value
  items are filtered while parsing; all-fit cases never touch a DP;
  meet-in-the-middle prunes subsets heavier than `W` during generation
  and Pareto-prunes the second half before bisecting.
- **Minimal startup**: only `sys`, `bisect`, and `os` are imported.

## Verify locally

```sh
# all 4 public examples must match byte-for-byte
python3 main.py <kit>/examples/input/ex1-brief.in /tmp/ex1.out
diff /tmp/ex1.out <kit>/examples/reference/ex1-brief.out
python3 main.py <kit>/examples/input/ex2-brief.in /tmp/ex2.out
diff /tmp/ex2.out <kit>/examples/reference/ex2-brief.out
python3 main.py <kit>/examples/input/ex3-edges.in /tmp/ex3.out
diff /tmp/ex3.out <kit>/examples/reference/ex3-edges.out
python3 main.py <kit>/examples/input/p1-practice.in /tmp/p1.out
diff /tmp/p1.out <kit>/examples/reference/p1-practice.out
```

Local results on this machine (Python 3.12, wall time incl. interpreter
startup): ex1/ex2/ex3 ~30 ms each, practice test ~113 ms — all matching.
Exactness was checked against brute force on 900 random small instances
(including `N=0`, `W=0`, zero values, weights up to `10^12`, `W` up to
`10^18`) with zero mismatches, and each of the four methods was checked
individually the same way.

## Benchmarks (hidden-test shapes, local, best of 3 runs)

| Shape | Time |
|---|---|
| 1,500 small cases (N 1–12, W 0–60) | 39 ms |
| 3 × 15,000 all-fit cases | 58 ms |
| N = 20,000, W = 4,000 (250 usable) | 81 ms |
| 40 mixed cases | 41 ms |
| MITM, N = 26 / 28 / 30 | 103 ms |
| N = 150, W = 8,000 | 92 ms |
| N = 20,000, W = 60 | 108 ms |
| 20 cases, N 80–120, W 500–800 | 96 ms |
| 2 × N = 500, values 1–4 | 147 ms |

Each hidden test caps at 1–1.6 s on graders roughly 4–5x slower than a
fast laptop, so every shape above keeps a wide margin.

## Files

- `main.py` — the solver (entrypoint)
- `README.md` — this file
- `LICENSE` — MIT

## License

MIT — see `LICENSE`.
