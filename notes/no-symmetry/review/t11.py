"""t11.py n lam "cycles" rev: reviewer's own count of tables invariant under (rename by s, then reverse if rev). Any s."""
import sys, time
from itertools import permutations, combinations
from common import *
n, lam, cyc, rev = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
s = parse_cycles(cyc, n); labels = range(1, n + 1)
trip = list(permutations(labels, 3)); tid = {t: i for i, t in enumerate(trip)}
f = (lambda r: tuple(s[a] for a in reversed(r))) if rev else (lambda r: tuple(s[a] for a in r))
seen = set(); orbs = []
for r in permutations(labels):
    if r in seen: continue
    o = [r]; q = f(r)
    while q != r: o.append(q); q = f(q)
    seen.update(o); orbs.append(o)
items = []
for o in orbs:
    c = {}
    for r in o:
        for t in combinations(r, 3): c[tid[t]] = c.get(tid[t], 0) + 1
    items.append(c)
keep = [i for i, c in enumerate(items) if max(c.values()) <= lam]
t0 = time.time(); tables, nodes = all_multisets([items[i] for i in keep], len(trip), lam)
print("n=%d lam=%d s=%s%s: orbits of rows by size %s; invariant tables: %d (%d nodes, %.1fs)" % (
    n, lam, cyc, " then reverse" if rev else "", {k: sum(1 for o in orbs if len(o) == k) for k in sorted({len(o) for o in orbs})}, len(tables), nodes, time.time() - t0))
