"""t6.py n lam "cycles" [force]: reviewer's own exhaustive count of tau-invariant tables (tau = relabel by s, then reverse) that
contain the row l1 l2 .. [f] .. s(l2) s(l1) at least once (force=1), or of all of them (force=0). No solver, none of the reviewed code.
Prints the numbers of tables by K = number of self-mapped rows."""
import sys, time
import numpy as np
from itertools import permutations, combinations
from collections import Counter
from common import parse_cycles
sys.setrecursionlimit(10000)
n, lam, cyc = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; force = int(sys.argv[4]) if len(sys.argv) > 4 else 1
s = parse_cycles(cyc, n); labels = range(1, n + 1)
fixed = [a for a in labels if s[a] == a]; two = [(a, s[a]) for a in labels if a < s[a]]
trip = list(permutations(labels, 3)); tid = {t: i for i, t in enumerate(trip)}
tau = lambda r: tuple(s[a] for a in reversed(r))
its = []; seen = set(); item_of = {}
for r in permutations(labels):
    if r in seen: continue
    q = tau(r); seen.update((r, q)); item_of[r] = len(its); its.append((r,) if q == r else (r, q))
M = np.zeros((len(its), len(trip)), dtype=np.int16); selfm = np.array([len(i) == 1 for i in its])
for i, it in enumerate(its):
    for r in it:
        for t in combinations(r, 3): M[i, tid[t]] += 1
row0 = tuple([a for a, _ in two] + fixed + [b for _, b in reversed(two)]); assert tau(row0) == row0
forb = np.zeros(len(its), dtype=bool); found = Counter(); nodes = [0]; t0 = time.time(); LIMIT = float(sys.argv[5]) if len(sys.argv) > 5 else 1e9
BIG = 10 ** 6

def rec(count, K):
    nodes[0] += 1
    if nodes[0] % 20000 == 0 and time.time() - t0 > LIMIT: raise TimeoutError
    cap = lam - count
    if not cap.any(): found[K] += 1; return
    feas = (~forb) & (M <= cap).all(axis=1)
    if not feas.any(): return
    per = (M[feas] > 0).sum(axis=0)
    vals = np.where(cap > 0, per, BIG); t = int(vals.argmin())
    if vals[t] == 0: return
    idx = np.nonzero(feas & (M[:, t] > 0))[0]
    newly = []
    for i in idx:
        rec(count + M[i], K + (1 if selfm[i] else 0))
        forb[i] = True; newly.append(i)
    for i in newly: forb[i] = False

try:
    if force:
        i0 = item_of[row0]; rec(M[i0].copy(), 1)
    else:
        rec(np.zeros(len(trip), dtype=np.int16), 0)
    done = "complete"
except TimeoutError:
    done = "STOPPED at the time limit (incomplete)"
print("n=%d lam=%d s=%s then reverse, %s: tables by K = %s; %d nodes, %.1fs; search %s" % (
    n, lam, cyc, "tables containing %s" % "".join(map(str, row0)) if force else "all tables", dict(sorted(found.items())), nodes[0], time.time() - t0, done))
