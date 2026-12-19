"""coverD.py CASES_FILE: do the listed beginnings (two labels) cover every self-mapped row of case D, each exactly once?
A self-mapped row for s = (12)(34)(56)(78) with reversal reads x1 x2 x3 x4 9 s(x4) s(x3) s(x2) s(x1). All 384 are walked.
Exit 0 only if every row begins with exactly one listed case and every case is the beginning of some row."""
import sys
from itertools import permutations, product
s = {1: 2, 2: 1, 3: 4, 4: 3, 5: 6, 6: 5, 7: 8, 8: 7, 9: 9}
cases = [tuple(int(t) for t in l.split(",")) for l in open(sys.argv[1]) if l.strip()]
assert len(set(cases)) == len(cases), "a case is listed twice"
rows = []
for order in permutations([(1, 2), (3, 4), (5, 6), (7, 8)]):
    for pick in product((0, 1), repeat=4):
        half = [c[b] for c, b in zip(order, pick)]
        row = half + [9] + [s[x] for x in reversed(half)]
        assert sorted(row) == list(range(1, 10)) and [s[x] for x in reversed(row)] == row
        rows.append(tuple(row))
assert len(set(rows)) == 384
used = {c: 0 for c in cases}; bad = 0
for r in rows:
    hit = [c for c in cases if r[:len(c)] == c]
    if len(hit) != 1: bad += 1
    for c in hit: used[c] += 1
unused = [c for c in cases if used[c] == 0]
print("self-mapped rows: %d | cases listed: %d | rows not in exactly one case: %d | cases that begin no row: %d" % (len(rows), len(cases), bad, len(unused)))
sys.exit(0 if bad == 0 and not unused else 1)
