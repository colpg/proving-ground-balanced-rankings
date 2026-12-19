"""t5.py: small exhaustive checks of the facts the two hand proofs lean on (reviewer's own search).
usage: t5.py plain n lam   -> number of tables (multisets of rows) with every ordered triple in exactly lam rows
       t5.py rev n lam     -> number of such tables closed under reversal
"""
import sys, time
from itertools import permutations, combinations
from common import *
mode, n, lam = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
labels = range(1, n + 1); trip = list(permutations(labels, 3)); tid = {t: i for i, t in enumerate(trip)}
its = []; seen = set()
for r in permutations(labels):
    if r in seen: continue
    grp = (r,) if mode == "plain" else (r, r[::-1])
    seen.update(grp); its.append(grp)
cnts = []
for it in its:
    c = {}
    for r in it:
        for t in combinations(r, 3): c[tid[t]] = c.get(tid[t], 0) + 1
    cnts.append(c)
t0 = time.time(); sols, nodes = all_multisets(cnts, len(trip), lam)
for T in sols[:20]: assert is_psca([r for i in T for r in its[i]], n, lam)
print("%s n=%d lam=%d: %d tables (%d nodes, %.1fs)" % (mode, n, lam, len(sols), nodes, time.time() - t0))
