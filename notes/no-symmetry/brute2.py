"""brute2.py n lam "cycles": an independent exhaustive search, no SAT solver and none of the encoder's code. tau = relabel by the
involution s, then reverse. Lists, for every number K of rows that are their own image, whether a balanced array of 6*lam rows
exists that tau maps to itself with exactly K such rows (counted with repetition). Depth-first over rows and pairs of rows."""
import sys
from itertools import permutations, combinations
n, lam, cycles = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
s = {i: i for i in range(1, n + 1)}
if cycles != "id":
    for c in cycles.strip("()").split(")("):
        c = [int(ch) for ch in c]
        for i, a in enumerate(c): s[a] = c[(i + 1) % len(c)]
trip = list(permutations(range(1, n + 1), 3)); tid = {t: i for i, t in enumerate(trip)}
items = []; seen = set()           # (weight in rows, is self-mapped, tuple of (triple id, count))
for r in permutations(range(1, n + 1)):
    if r in seen: continue
    img = tuple(s[a] for a in r[::-1]); seen.update((r, img))
    cnt = {}
    for row in {r, img}:
        for t in combinations(row, 3): cnt[tid[t]] = cnt.get(tid[t], 0) + 1
    items.append((1 if img == r else 2, img == r, tuple(sorted(cnt.items()))))
cover = [[] for _ in trip]
for i, (_, _, cnt) in enumerate(items):
    for t, _ in cnt: cover[t].append(i)
rows = 6 * lam; found = set(); count = [0] * len(trip); nodes = [0]


def dfs(left, K):
    nodes[0] += 1
    if left == 0:
        if all(c == lam for c in count): found.add(K)
        return
    best = None
    for t in range(len(trip)):
        if count[t] < lam and (best is None or len(cover[t]) < len(cover[best])): best = t
    if best is None: return
    for i in cover[best]:
        w, selfm, cnt = items[i]
        if w > left or any(count[u] + k > lam for u, k in cnt): continue
        for u, k in cnt: count[u] += k
        dfs(left - w, K + (1 if selfm else 0))
        for u, k in cnt: count[u] -= k


dfs(rows, 0)
print("n=%d lam=%d %s then reverse: %d self-mapped rows, %d pairs; numbers K of self-mapped rows for which an array exists: %s (%d nodes)" % (n, lam, cycles, sum(1 for it in items if it[1]), sum(1 for it in items if not it[1]), sorted(found), nodes[0]))
