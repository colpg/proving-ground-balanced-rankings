"""Decode a CaDiCaL answer for a CNF made by enc.py, rebuild the whole array from the base rows and the symmetry, and CHECK it by
direct counting. usage: dec.py out.cnf solver_output.txt"""
import json, sys
from itertools import combinations, permutations
from collections import Counter
from enc import parse

m = json.load(open(sys.argv[1] + ".map")); txt = open(sys.argv[2]).read()
if "s UNSATISFIABLE" in txt: print("UNSATISFIABLE"); sys.exit(20)
if "s SATISFIABLE" not in txt: print("NO VERDICT"); sys.exit(1)
val = set()
for line in txt.splitlines():
    if line.startswith("v "): val.update(int(t) for t in line[2:].split() if int(t) > 0)
n, lam, p = m["n"], m["lam"], m["p"]; g = parse(m["cycles"], n); base = {}
for r, a, b, v in m["x"]: base.setdefault(r, {})[(a, b)] = v in val
rows = []
for r in sorted(base):
    wins = {a: sum(1 for b in range(1, n + 1) if b != a and (base[r][(a, b)] if a < b else not base[r][(b, a)])) for a in range(1, n + 1)}
    row = sorted(range(1, n + 1), key=lambda a: -wins[a]); assert sorted(wins.values()) == list(range(n)), "not a total order"
    cur = row
    for _ in range(p):
        rows.append("".join(map(str, cur)))
        cur = [g[a] for a in (cur[::-1] if m["rev"] else cur)]
    assert cur == row
c = Counter(t for r in rows for t in combinations(r, 3)); labels = "123456789"[:n]
ok = len(rows) == 6 * lam and all(sorted(r) == list(labels) for r in rows) and all(c[t] == lam for t in permutations(labels, 3))
print("SATISFIABLE; array of %d rows; direct count says:" % len(rows), "BALANCED" if ok else "NOT BALANCED (encoder fault)")
print(" ".join(rows)); sys.exit(10 if ok else 2)
