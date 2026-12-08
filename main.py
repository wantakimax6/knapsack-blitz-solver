"""0/1 Knapsack Blitz: exact solver, fastest method per case.

Reads the batch from /input/<id>.in and writes one answer line per case
to /output/<id>.out (same <id>). Standard input is closed and standard
output is not read, so all I/O goes through those files.

For every case the solver picks the cheapest exact method among:
  * all-fit shortcut -- every usable item fits, answer is the total value;
  * DP over capacity -- when n * W is small;
  * DP over value -- when n * total value is small;
  * meet-in-the-middle -- when few items remain;
  * a Pareto-frontier fallback -- only for a case outside the promised
    bounds, so a malformed case degrades instead of crashing the batch.
Before choosing, items are reduced: value-0 items never change the answer,
and of the items sharing one weight only the top cap // weight most valuable
ones can ever be used (a feasible solution holds at most that many of them).
Both reductions preserve the exact optimum.

Python 3.13, standard library only, no network, deterministic.
"""

import os
from bisect import bisect_right

INF = 1 << 62


def dp_capacity(items, cap):
    """Max value with total weight <= cap; items are (weight, value)."""
    dp = [0] * (cap + 1)
    lim = 0
    for w, v in items:
        # dp[c] must hold the max value with weight <= c for every c the
        # update below reads. States past the running reachable weight lim
        # all share dp[lim], so carry that value forward first (at most w
        # entries); without this, dp[c] past lim would wrongly read 0.
        new_lim = lim + w
        if new_lim > cap:
            new_lim = cap
        hi = new_lim + 1
        if lim < hi - 1:
            dp[lim + 1:hi] = [dp[lim]] * (hi - 1 - lim)
        dp[w:hi] = list(map(max, dp[w:hi], [x + v for x in dp[:hi - w]]))
        lim = new_lim
    return dp[lim]


def dp_value(items, cap, total_v):
    """Max value with total weight <= cap, via min-weight-per-value DP."""
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    lim = 0
    for w, v in items:
        lim += v
        if lim > total_v:
            lim = total_v
        hi = lim + 1
        dp[v:hi] = list(map(min, dp[v:hi], [x + w for x in dp[:hi - v]]))
    for x in range(total_v, -1, -1):
        if dp[x] <= cap:
            return x
    return 0


def meet_in_middle(items, cap):
    """Exact optimum by splitting the items in two halves."""
    half = len(items) // 2
    left = items[:half]
    right = items[half:]

    a = [(0, 0)]
    for w, v in left:
        a += [(pw + w, pv + v) for pw, pv in a if pw + w <= cap]
    b = [(0, 0)]
    for w, v in right:
        b += [(pw + w, pv + v) for pw, pv in b if pw + w <= cap]

    b.sort()
    bw = []
    bv = []
    best = -1
    for w, v in b:
        if v > best:
            best = v
            bw.append(w)
            bv.append(v)

    ans = 0
    for w, v in a:
        i = bisect_right(bw, cap - w) - 1
        if i >= 0:
            s = v + bv[i]
            if s > ans:
                ans = s
    return ans


def frontier_solve(items, cap):
    """Exact optimum via the Pareto frontier of (weight, value) pairs.

    Fallback for a case whose cheapest DP / meet-in-the-middle cost is
    absurdly large (the rules guarantee every case meets one of the four
    bounds, so this should never trigger on a valid test; it exists so a
    malformed case degrades instead of crashing the whole batch).
    """
    frontier = [(0, 0)]
    for w, v in items:
        cand = [(pw + w, pv + v) for pw, pv in frontier if pw + w <= cap]
        merged = sorted(frontier + cand)
        new = []
        best = -1
        for pw, pv in merged:
            if pv > best:
                best = pv
                new.append((pw, pv))
        frontier = new
    return frontier[-1][1] if frontier else 0


def solve_case(usable, tot_w, tot_v, cap):
    """usable: (weight, value) pairs with 0 < weight <= cap, value > 0."""
    if not usable:
        return 0
    if tot_w <= cap:
        return tot_v

    # Valid reduction: a feasible solution holds at most cap // w items of
    # weight w, and they might as well be the most valuable ones of that
    # weight. (Pairwise "dominance" pruning is NOT valid for 0/1 knapsack:
    # a dominating item may already be used in the optimum alongside the
    # dominated one, e.g. (4,40) + (6,30) with W=10.)
    by_w = {}
    for w, v in usable:
        if w in by_w:
            by_w[w].append(v)
        else:
            by_w[w] = [v]
    items = []
    tw = 0
    tv = 0
    for w, vals in by_w.items():
        k = cap // w
        if len(vals) > k:
            vals.sort(reverse=True)
            vals = vals[:k]
        for v in vals:
            items.append((w, v))
            tw += w
            tv += v

    n = len(items)
    w_eff = cap if cap < tw else tw
    cost_cap = n * w_eff
    cost_val = n * tv
    if n <= 40:
        # ~2^(n/2) subsets per half, plus sort + bisect work.
        cost_mitm = (1 << (n // 2)) * (n + 16)
    else:
        cost_mitm = 1 << 62

    # Every valid case meets one of the four bounds, so one of the costs
    # above is at most ~2,000,000. Anything far above that is outside the
    # promised bounds: fall back to the frontier method rather than
    # allocating a giant DP array and crashing the whole batch.
    if min(cost_cap, cost_val, cost_mitm) > 5_000_000:
        return frontier_solve(items, cap)
    if cost_cap <= cost_val and cost_cap <= cost_mitm:
        return dp_capacity(items, w_eff)
    if cost_val <= cost_mitm:
        return dp_value(items, cap, tv)
    return meet_in_middle(items, cap)


def main():
    in_dir = "/input"
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    for name in os.listdir(in_dir):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(in_dir, name), "rb") as fh:
            nums = list(map(int, fh.read().split()))
        t = nums[0]
        i = 1
        out = []
        for _ in range(t):
            n = nums[i]
            cap = nums[i + 1]
            i += 2
            usable = []
            tot_w = 0
            tot_v = 0
            for _ in range(n):
                w = nums[i]
                v = nums[i + 1]
                i += 2
                if w <= cap and v > 0:
                    usable.append((w, v))
                    tot_w += w
                    tot_v += v
            out.append(str(solve_case(usable, tot_w, tot_v, cap)))
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
            fh.write("\n".join(out))
            fh.write("\n")


if __name__ == "__main__":
    main()
