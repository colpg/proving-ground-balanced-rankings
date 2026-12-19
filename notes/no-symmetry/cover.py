"""cover.py n "cycles" CASES_FILE: do the listed beginnings cover every first base row the normalisation allows?
Walks all (n-1)! rows that begin with 1, keeps those that meet the normalisation of base row 0, and looks each one's beginning up."""
import sys
from itertools import permutations
import enc
n, cycles, path = int(sys.argv[1]), sys.argv[2], sys.argv[3]
g = enc.parse(cycles, n); h = dict(g); p = 1
while any(h[i] != i for i in h): h = {i: g[h[i]] for i in h}; p += 1
cons = enc.p0_constraints(g, p, n)
cases = [tuple(int(t) for t in l.split(",")) for l in open(path) if l.strip()]
L = len(cases[0]); assert all(len(c) == L for c in cases) and len(set(cases)) == len(cases)
allowed = hit = 0; used = set()
for rest in permutations(range(2, n + 1)):
    row = (1,) + rest; pos = {x: i for i, x in enumerate(row)}
    if all(pos[u] < pos[v] for u, v in cons):
        allowed += 1
        if rest[:L] in cases: hit += 1; used.add(rest[:L])
print("%s: %d rows begin with 1; %d meet the normalisation; %d of those begin with a listed case; %d of %d cases used" % (cycles, len(list(permutations(range(2, n + 1)))), allowed, hit, len(used), len(cases)))
assert allowed == hit and len(used) == len(cases)
