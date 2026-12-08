import os
import sys
from bisect import bisect_right

INF = 1 << 62


def dp_capacity(items, W):
    """Max value with capacity W. items: list of (weight, value).
    Invariant after each item: dp[w] is the best value with total
    weight at most w, for every w <= W. The entries above the running
    weight sum are stale, so their don't-take base is the best value
    so far (prev_best), not the stale dp[w]."""
    dp = [0] * (W + 1)
    limit = 0
    for wt, v in items:
        prev_best = dp[limit]
        nl = limit + wt
        if nl > W:
            nl = W
        # Gap (limit, wt): this item does not fit, so the best value
        # with weight at most w stays prev_best. Without this fill the
        # stale dp[w] (0 from init) would be read as the don't-take base
        # by a later round's loop and lose value.
        for w in range(min(wt, nl), limit, -1):
            dp[w] = prev_best
        # w above the old limit: don't-take base is prev_best.
        # Lower bound also keeps w >= wt so w - wt never goes negative.
        for w in range(nl, max(limit, wt - 1), -1):
            nv = dp[w - wt] + v
            dp[w] = nv if nv > prev_best else prev_best
        # w within the old limit: dp[w] is current, standard update.
        for w in range(limit, wt - 1, -1):
            nv = dp[w - wt] + v
            if nv > dp[w]:
                dp[w] = nv
        limit = nl
    return dp[W]


def dp_value(items, total_v, W):
    """Min weight to reach each value; answer is the largest value with
    weight <= W. items: list of (weight, value), values > 0."""
    big = INF
    dp = [big] * (total_v + 1)
    dp[0] = 0
    cur = 0
    for wt, v in items:
        nc = cur + v
        if nc > total_v:
            nc = total_v
        for x in range(nc, v - 1, -1):
            nw = dp[x - v] + wt
            if nw < dp[x]:
                dp[x] = nw
        cur = nc
    for x in range(total_v, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def _enum_half(part, W):
    """All (weight, value) subset sums of part with weight <= W,
    pruned to non-dominated pairs sorted by weight."""
    pairs = [(0, 0)]
    for wt, v in part:
        add = [(w + wt, val + v) for (w, val) in pairs if w + wt <= W]
        pairs = pairs + add
    pairs.sort()
    pruned = []
    best = -1
    for w, val in pairs:
        if val > best:
            pruned.append((w, val))
            best = val
    return pruned


def mitm(items, W):
    n = len(items)
    half = n // 2
    left = _enum_half(items[:half], W)
    right = _enum_half(items[half:], W)
    rweights = [w for w, _ in right]
    rvalues = [val for _, val in right]
    best = 0
    for w, val in left:
        rem = W - w
        i = bisect_right(rweights, rem) - 1
        if i >= 0:
            tot = val + rvalues[i]
            if tot > best:
                best = tot
    return best


def pareto(items, W):
    """Fallback: keep the non-dominated (weight, value) frontier.
    Always correct, no size bounds assumed."""
    frontier = [(0, 0)]
    for wt, v in items:
        add = [(w + wt, val + v) for (w, val) in frontier if w + wt <= W]
        merged = sorted(frontier + add)
        pruned = []
        best = -1
        for w, val in merged:
            if val > best:
                pruned.append((w, val))
                best = val
        frontier = pruned
    return frontier[-1][1] if frontier else 0


def solve_case(items, W):
    # Usable items only; zero-value items never raise the max.
    usable = [(w, v) for (w, v) in items if w <= W and v > 0]
    if not usable:
        return 0
    n = len(usable)
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    # Cheapest applicable exact method wins. Bounds the task guarantees:
    # (1) n*W <= 2,000,000, (2) n*total_v <= 2,000,000, (3) n <= 30,
    # (4) total_w <= W (handled above). Pareto is the safety net.
    c_cap = n * W if W <= 2000000 else INF
    c_val = n * total_v if total_v <= 2000000 else INF
    c_mitm = (1 << (n // 2)) + (1 << (n - n // 2)) if n <= 34 else INF
    m = c_cap
    method = 0
    if c_val < m:
        m = c_val
        method = 1
    if c_mitm < m:
        m = c_mitm
        method = 2
    if m >= INF:
        return pareto(usable, W)
    if method == 0:
        return dp_capacity(usable, W)
    if method == 1:
        return dp_value(usable, total_v, W)
    return mitm(usable, W)


def main():
    # The grader mounts the batch under /input and collects answers from
    # /output; locally (grade-local --driver process) those are passed as
    # MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR instead. Same contract either
    # way: read the only .in file, write <id>.out.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    in_path = os.path.join(in_dir, names[0])
    stem = names[0]
    if stem.endswith(".in"):
        stem = stem[:-3]
    out_path = os.path.join(out_dir, stem + ".out")
    with open(in_path, "rb") as f:
        data = list(map(int, f.read().split()))
    it = iter(data)
    t = next(it, 0)
    answers = []
    for _ in range(t):
        try:
            n = next(it)
        except StopIteration:
            break
        W = next(it)
        items = [(next(it), next(it)) for _ in range(n)]
        answers.append(str(solve_case(items, W)))
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w") as f:
        f.write("\n".join(answers))
        if answers:
            f.write("\n")


if __name__ == "__main__":
    main()
