"""t3.py: n = 9 checks that need no tables, by reviewer's own code.
A. For A1 and B: the renamings that fix 1 and map <g> to itself (N_1) act on the rows that begin with 1; every orbit must contain
   exactly one row meeting the README's description of base row 0. Also: every member of N_1 maps the cycle of 1 to itself.
B. The case lists cases_A1.txt, cases_B.txt, cases_D4.txt equal the lists derived here.
C. For D: the renamings that commute with s act regularly on the self-mapped rows, and fix the label 9.
"""
from itertools import permutations
from common import *
n = 9; labels = range(1, n + 1)

def desc_ok(R, g, cycs, p):
    if R[0] != 1: return False
    pos = {a: i for i, a in enumerate(R)}
    others = [c for c in cycs if len(c) == p and 1 not in c]
    for c in others:
        if min(c, key=lambda a: pos[a]) != min(c): return False
    least = sorted(min(c) for c in others)
    if any(pos[least[i]] > pos[least[i + 1]] for i in range(len(least) - 1)): return False
    if p == 3 and pos[g[1]] > pos[g[g[1]]]: return False
    return True

for name, cyc, fname in (("A1", "(123)(456)(789)", "cases_A1.txt"), ("B", "(12)(34)(56)(78)", "cases_B.txt")):
    g = parse_cycles(cyc, n); cycs = cycles_of(g, n); p = max(len(c) for c in cycs)
    powers = []; h = tuple(range(n + 1))
    for _ in range(p): powers.append(h); h = tuple(g[h[a]] for a in range(n + 1))
    C1 = set(next(c for c in cycs if 1 in c))
    N1 = []
    for rest in permutations(range(2, n + 1)):
        c = (0, 1) + rest; ci = [0] * (n + 1)
        for a in labels: ci[c[a]] = a
        if tuple(c[g[ci[a]]] for a in range(n + 1)) in powers: N1.append(c)
    assert all({c[a] for a in C1} == C1 for c in N1)
    good = [(1,) + r for r in permutations(range(2, n + 1)) if desc_ok((1,) + r, g, cycs, p)]
    goodset = set(good); covered = set(); clash = 0
    for R in good:
        orb = {tuple(c[a] for a in R) for c in N1}
        if len(orb) != len(N1): clash += 1
        if len(orb & goodset) != 1: clash += 1
        if orb & covered: clash += 1
        covered |= orb
    listed = [tuple(int(t) for t in l.split(",")) for l in open(BR + "/" + fname) if l.strip()]
    derived = sorted({R[1:4] for R in good})
    print("%s: |N_1| = %d; rows beginning with 1 that meet the description: %d; their N_1-orbits cover %d of %d rows beginning with 1; "
          "orbits that are short, overlap, or hold a second such row: %d | case list: file %d, derived %d, equal: %s" % (
              name, len(N1), len(good), len(covered), 40320, clash, len(listed), len(derived), sorted(listed) == derived))

# C / D
s = parse_cycles("(12)(34)(56)(78)", n)
tau = lambda r: tuple(s[a] for a in reversed(r))
selfrows = []
for half in permutations(range(1, 9), 4):
    if len({min(a, s[a]) for a in half}) == 4:
        r = half + (9,) + tuple(s[a] for a in reversed(half)); assert tau(r) == r; selfrows.append(r)
# all self-mapped rows by brute force over the middle: any row with tau r = r must have this shape (checked on a sample of all rows with 9 in the middle is too big; shape is proved by hand)
Cs = []
for c in permutations(labels):
    c = (0,) + c
    if all(c[s[a]] == s[c[a]] for a in labels): Cs.append(c)
row0 = (1, 3, 5, 7, 9, 8, 6, 4, 2)
imgs = {tuple(c[a] for a in row0) for c in Cs}
listed = sorted(tuple(int(t) for t in l.split(",")) for l in open(BR + "/cases_D4.txt") if l.strip())
derived = sorted({r[:2] for r in selfrows})
print("D: self-mapped rows %d; centraliser of s %d elements, all fix 9: %s; images of 135798642 under it: %d, equal to the set of self-mapped rows: %s | case list: file %d, derived %d, equal: %s" % (
    len(selfrows), len(Cs), all(c[9] == 9 for c in Cs), len(imgs), imgs == set(selfrows), len(listed), len(derived), listed == derived))
