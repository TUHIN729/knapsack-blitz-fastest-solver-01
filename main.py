"""0/1 Knapsack Blitz: exact solver, fastest method per case.

Reads the batch from /input/<id>.in (the only file in /input) and writes
one answer line per case to /output/<id>.out. Python 3.13 stdlib only.

Per case the solver dispatches to the cheapest exact method for a bound
the case meets (RULES.txt guarantees at least one):
  * every usable item fits          -> sum of values
  * n * W <= 2,000,000              -> DP over capacities
  * n * total_value <= 2,000,000    -> DP over values
  * n <= 30                         -> meet in the middle
Both DPs run through single-pass list comprehensions over slices,
which benchmarked ~2x faster than C-level map() for the same cells.
"""

import sys
from bisect import bisect_right
from os import listdir, makedirs


def solve_cap(items, W):
    """DP over capacities: dp[c] = max value with total weight <= c.

    Single-pass list comprehensions: the shifted list is a slice copy,
    so the right-hand side is fully evaluated before assignment.
    (Binary splitting of same-weight groups is NOT valid here: the
    groups' values differ per rank, so a fixed segment decomposition
    undercounts -- verified against brute force. Plain per-item DP.)
    """
    dp = [0] * (W + 1)
    lim = W + 1
    for w, v in items:
        dp[w:] = [b + v if b + v > a else a
                  for a, b in zip(dp[w:], dp[:lim - w])]
    return dp[W]


def solve_val(items, W, V):
    """DP over values: dp[x] = min weight achieving exactly value x."""
    INF = 10 ** 19
    dp = [INF] * (V + 1)
    dp[0] = 0
    lim = V + 1
    for w, v in items:
        dp[v:] = [b + w if b + w < a else a
                  for a, b in zip(dp[v:], dp[:lim - v])]
    for x in range(V, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def _subsets(items, W):
    """All (weight, value) subset sums of items, pruned to weight <= W."""
    res = [(0, 0)]
    for w, v in items:
        res += [(a + w, b + v) for a, b in res if a + w <= W]
    return res


def solve_mitm(items, W):
    """Meet in the middle: enumerate both halves, Pareto-prune, bisect."""
    n = len(items)
    half = n // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    right.sort()
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            t = v + rv[i]
            if t > ans:
                ans = t
    return ans


def solve_pareto(items, W):
    """Fallback exact method: frontier of non-dominated (weight, value)
    pairs, built item by item. Used only if no bound above applies."""
    frontier = [(0, 0)]
    for w, v in items:
        cand = [(a + w, b + v) for a, b in frontier if a + w <= W]
        merged = sorted(frontier + cand)
        new = []
        best = -1
        for a, b in merged:
            if b > best:
                best = b
                new.append((a, b))
        frontier = new
    return frontier[-1][1] if frontier else 0


def solve_case(items, W):
    """items: usable (weight <= W, value > 0) items. Exact optimum."""
    n = len(items)
    if n == 0 or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    c_cap = n * W
    c_val = n * total_v
    if n <= 30:
        # MITM cost ~ 2**(n/2) subset pairs; compare with the DP costs.
        c_mitm = (1 << (n // 2 + 1)) + (1 << (n - n // 2 + 1))
        if c_mitm <= c_cap and c_mitm <= c_val:
            return solve_mitm(items, W)
    if c_cap <= 2000000 and c_cap <= c_val:
        return solve_cap(items, W)
    if c_val <= 2000000:
        return solve_val(items, W, total_v)
    if c_cap <= 2000000:
        return solve_cap(items, W)
    if n <= 34:
        return solve_mitm(items, W)
    return solve_pareto(items, W)


def main(argv):
    if len(argv) > 2:
        in_path, out_path = argv[1], argv[2]
    else:
        in_path = "/input/" + listdir("/input")[0]
        out_path = "/output/" + in_path.rsplit("/", 1)[-1][:-3] + ".out"
        makedirs("/output", exist_ok=True)
    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))
    idx = 0
    t = nums[0]
    idx = 1
    out = []
    append = out.append
    for _ in range(t):
        n_in = nums[idx]
        W = nums[idx + 1]
        idx += 2
        items = []
        for _ in range(n_in):
            w = nums[idx]
            v = nums[idx + 1]
            idx += 2
            if w <= W and v > 0:
                items.append((w, v))
        append(str(solve_case(items, W)))
    with open(out_path, "w") as f:
        f.write("\n".join(out))
        f.write("\n")


if __name__ == "__main__":
    main(sys.argv)
