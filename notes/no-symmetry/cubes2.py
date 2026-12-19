"""cubes2.py n "cycles" LENGTH: list every way base row 0 can begin (label 1, then LENGTH more labels) that agrees with the
normalisation of that row. One line per case: the labels after 1, comma separated."""
import sys
from itertools import permutations
import enc
n, cycles, L = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
g = enc.parse(cycles, n)
h = dict(g); p = 1
while any(h[i] != i for i in h): h = {i: g[h[i]] for i in h}; p += 1
cons = [(u, v) for u, v in enc.p0_constraints(g, p, n) if u != 1]
out = []
for pre in permutations(range(2, n + 1), L):
    # u must be before v: broken when v is in the prefix and u is not before it there
    if all(not (v in pre and (u not in pre or pre.index(u) > pre.index(v))) for u, v in cons): out.append(pre)
for pre in out: print(",".join(map(str, pre)))
print("%d cases" % len(out), file=sys.stderr)
