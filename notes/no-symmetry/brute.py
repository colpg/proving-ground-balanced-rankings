"""Independent of enc.py: by plain enumeration, is there a PSCA(n,3,lam) made of whole orbits of a symmetry (relabelling g, with or
without reversal)? Base rows are chosen with repetition, in non-decreasing order, by depth-first search over count vectors.
usage: brute.py n lam cycles rev"""
import sys
from itertools import permutations, combinations
from enc import parse
n, lam, cycles, rev = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
g = parse(cycles, n); labels = list(range(1, n + 1))
trip = list(permutations(labels, 3)); idx = {t: i for i, t in enumerate(trip)}


def image(row): return tuple(g[a] for a in (row[::-1] if rev else row))


def orbit(row):
    out = [row]; r = image(row)
    while r != row: out.append(r); r = image(r)
    return out
p = max(len(orbit(r)) for r in permutations(labels))
orbs = {}
for r in permutations(labels):
    o = orbit(r)
    if len(o) != p: print("an orbit of rows is shorter than", p, ": not handled"); sys.exit(4)
    orbs[min(o)] = o
vecs = []
for rep, o in sorted(orbs.items()):
    v = [0] * len(trip)
    for r in o:
        for t in combinations(r, 3): v[idx[t]] += 1
    if max(v) <= lam: vecs.append((rep, v))
m = 6 * lam // p; found = []; nodes = [0]


def dfs(start, left, cur, chosen):
    nodes[0] += 1
    if left == 0:
        if all(c == lam for c in cur): found.append(list(chosen)); return True
        return False
    for i in range(start, len(vecs)):
        v = vecs[i][1]
        if all(c + d <= lam for c, d in zip(cur, v)):
            chosen.append(vecs[i][0])
            if dfs(i, left - 1, [c + d for c, d in zip(cur, v)], chosen): return True
            chosen.pop()
    return False
ok = dfs(0, m, [0] * len(trip), [])
print("n=%d lam=%d %s%s: order %d, %d base rows from %d orbits, %d nodes:" % (n, lam, cycles, " reversed" if rev else "", p, m, len(vecs), nodes[0]), "EXISTS " + str(found[0]) if ok else "NONE")
