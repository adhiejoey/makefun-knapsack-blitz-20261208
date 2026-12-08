"""0/1 Knapsack Blitz: exact solver, fastest path per case.

Reads the batch from /input/<id>.in (the only file in /input) and writes
one optimal total value per case to /output/<id>.out. No stdin/stdout use.

Per case the cheapest exact method is picked from the case's own sizes:
  * every usable item fits  -> sum of values
  * n <= 30                 -> meet in the middle
  * otherwise               -> Pareto frontier of (weight, value) pairs,
                               aborted to a plain DP (over capacity or over
                               value, whichever is smaller) if the frontier
                               ever grows past FRONTIER_CAP.
Every case in the bounty meets one of the four bounds in RULES.txt, so one
of these paths is always fast.
"""

import os
from bisect import bisect_right

FRONTIER_CAP = 20000


def pareto(items, W):
    """Max value via the nondominated (weight, value) frontier.

    ws/vs are parallel lists, weights ascending, values strictly increasing.
    Returns None if the frontier grows past FRONTIER_CAP (caller falls back
    to a DP), else the optimal value.
    """
    ws = [0]
    vs = [0]
    for w, v in items:
        k = bisect_right(ws, W - w)
        if k == 0:
            continue
        cw = [x + w for x in ws[:k]]
        cv = [x + v for x in vs[:k]]
        pairs = sorted([*zip(ws, vs), *zip(cw, cv)])
        nws = []
        nvs = []
        best = -1
        apw = nws.append
        apv = nvs.append
        for pw, pv in pairs:
            if nws and pw == nws[-1]:
                # Same weight as the last kept pair: keep the larger value
                # (pairs are sorted by (weight, value), so this one wins).
                nvs[-1] = pv
                best = pv
            elif pv > best:
                apw(pw)
                apv(pv)
                best = pv
        if len(nws) > FRONTIER_CAP:
            return None
        ws = nws
        vs = nvs
    return vs[-1]


def dp_capacity(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        if w > W:
            continue
        shifted = [x + v for x in dp[:W + 1 - w]]
        dp[w:] = [a if a >= b else b for a, b in zip(dp[w:], shifted)]
    return dp[W]


def dp_value(items, W, sum_v):
    INF = W + 1
    dp = [INF] * (sum_v + 1)
    dp[0] = 0
    for w, v in items:
        if v == 0:
            continue
        shifted = [x + w for x in dp[:sum_v + 1 - v]]
        dp[v:] = [a if a <= b else b for a, b in zip(dp[v:], shifted)]
    ans = 0
    for val in range(sum_v, -1, -1):
        if dp[val] <= W:
            ans = val
            break
    return ans


def meet_in_middle(items, W):
    half = len(items) // 2
    left = items[:half]
    right = items[half:]

    def subsets(part):
        res = [(0, 0)]
        for w, v in part:
            res += [(sw + w, sv + v) for sw, sv in res if sw + w <= W]
        return res

    a = subsets(left)
    b = subsets(right)
    b.sort()
    bw = []
    bv = []
    best = -1
    for w, v in b:
        if v > best:
            bw.append(w)
            bv.append(v)
            best = v
    ans = 0
    for w, v in a:
        i = bisect_right(bw, W - w) - 1
        if i >= 0:
            tot = v + bv[i]
            if tot > ans:
                ans = tot
    return ans


def solve_case(items, W):
    # Keep only usable items; value-0 items can never improve the answer.
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    n = len(usable)
    if n == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    # Exact reduction: at most W//w items of weight w can ever fit, so per
    # weight class only the W//w largest values can appear in an optimum.
    # This collapses e.g. 20,000 items with W=60 to a few hundred.
    by_w = {}
    for w, v in usable:
        lst = by_w.get(w)
        if lst is None:
            by_w[w] = [v]
        else:
            lst.append(v)
    items = []
    apit = items.append
    for w, vs in by_w.items():
        k = W // w
        if len(vs) > k:
            vs.sort(reverse=True)
            vs = vs[:k]
        for v in vs:
            apit((w, v))
    n = len(items)
    sum_v = 0
    for _, v in items:
        sum_v += v
    if n <= 30:
        return meet_in_middle(items, W)
    ans = pareto(items, W)
    if ans is not None:
        return ans
    # Frontier exploded: fall back to the cheaper plain DP. The bounty
    # guarantees n*W <= 2_000_000 or n*sum_v <= 2_000_000 here.
    if n * W <= n * sum_v:
        return dp_capacity(items, W)
    return dp_value(items, W, sum_v)


def main():
    names = [n for n in os.listdir("/input") if n.endswith(".in")]
    in_name = names[0]
    in_path = "/input/" + in_name
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out = []
    ap = out.append
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        apit = items.append
        for _ in range(n):
            apit((nums[pos], nums[pos + 1]))
            pos += 2
        ap(str(solve_case(items, W)))
    os.makedirs("/output", exist_ok=True)
    out_path = "/output/" + os.path.splitext(in_name)[0] + ".out"
    with open(out_path, "wb") as f:
        f.write(("\n".join(out) + "\n").encode())


if __name__ == "__main__":
    main()
