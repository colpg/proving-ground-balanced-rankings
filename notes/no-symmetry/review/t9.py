"""t9.py n lam "cycles": reviewer's own count of tables invariant under the pure renaming g (no solver, no reviewed code)."""
import sys, time
from itertools import permutations, combinations
from common import *
n, lam, cyc = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
g = parse_cycles(cyc, n); labels = range(1, n + 1)
trip = list(permutations(labels, 3)); tid = {t: i for i, t in enumerate(trip)}
img = lambda r, c: tuple(c[a] for a in r)
seen = set(); orbs = []
for r in permutations(labels):
    if r in seen: continue
    o = [r]; q = img(r, g)
    while q != r: o.append(q); q = img(q, g)
    seen.update(o); orbs.append(o)
items = []
for o in orbs:
    c = {}
    for r in o:
        for t in combinations(r, 3): c[tid[t]] = c.get(tid[t], 0) + 1
    items.append(c)
keep = [i for i, c in enumerate(items) if max(c.values()) <= lam]
t0 = time.time(); tables, nodes = all_multisets([items[i] for i in keep], len(trip), lam)
for T in tables[:20]: assert is_psca([r for i in T for r in orbs[keep[i]]], n, lam)
print("n=%d lam=%d g=%s: %d orbits of rows (%d usable); invariant tables: %d (%d nodes, %.1fs)" % (n, lam, cyc, len(orbs), len(keep), len(tables), nodes, time.time() - t0))
