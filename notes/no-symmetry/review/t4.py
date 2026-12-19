"""t4.py: at n = 9, read the CNFs the encoders write and interpret, row by row, every clause that mentions only pair variables of
ONE base row (other than the ranking clauses). The set of rankings such clauses allow must be exactly what the write-up says.
Also lists the clauses that mention pair variables of two rows and nothing else (must be only the first step of a lex chain)."""
import sys, subprocess
from itertools import permutations, combinations
from common import *
n = 9; labels = range(1, n + 1); PAIRS = list(combinations(labels, 2))
ALL = list(permutations(labels))
POS = None

def single_row_clauses(path):
    nv, body = read_cnf(path); var, m = xmap(path)
    inv = {v: k for k, v in var.items()}
    per = {}; cross = {};
    for l in body:
        c = [int(t) for t in l.split()[:-1]]
        if not all(abs(t) in inv for t in c): continue
        rows = {inv[abs(t)][0] for t in c}
        if len(rows) == 1:
            r = rows.pop()
            if len(c) == 3 and len({inv[abs(t)][1] for t in c} | {inv[abs(t)][2] for t in c}) == 3 and sorted(x > 0 for x in c) in ([False, False, True], [False, True, True]):
                continue                                   # a ranking (transitivity) clause
            per.setdefault(r, []).append([(inv[abs(t)][1], inv[abs(t)][2], t > 0) for t in c])
        else:
            cross.setdefault(tuple(sorted(rows)), []).append([(inv[abs(t)], t > 0) for t in c])
    return per, cross, m

def allowed(clauses):
    out = []
    for R in ALL:
        pos = [0] * (n + 1)
        for i, a in enumerate(R): pos[a] = i
        ok = True
        for c in clauses:
            if not any((pos[a] < pos[b]) == sign for a, b, sign in c): ok = False; break
        if ok: out.append(R)
    return set(out)

def desc_p0(R, g, cycs, p):
    if R[0] != 1: return False
    pos = {a: i for i, a in enumerate(R)}
    others = [c for c in cycs if len(c) == p and 1 not in c]
    for c in others:
        if min(c, key=lambda a: pos[a]) != min(c): return False
    least = sorted(min(c) for c in others)
    if any(pos[least[i]] > pos[least[i + 1]] for i in range(len(least) - 1)): return False
    if p == 3 and pos[g[1]] > pos[g[g[1]]]: return False
    return True

def enc(args, out):
    subprocess.run([sys.executable, BR + "/" + args[0]] + args[1:-1] + [out] + args[-1], check=True, stdout=subprocess.DEVNULL, cwd=BR)

for name, cyc, pre in (("A1", "(123)(456)(789)", (4, 7, 9)), ("B", "(12)(34)(56)(78)", (3, 9, 5))):
    g = parse_cycles(cyc, n); cycs = cycles_of(g, n); p = max(len(c) for c in cycs); C1 = next(c for c in cycs if 1 in c)
    out = SC + "/t4.cnf"
    subprocess.run([sys.executable, BR + "/enc.py", "9", "3", cyc, "0", out, "--lex", "--pairs", "--rep", "--p0", "--prefix=" + ",".join(map(str, pre))], check=True, stdout=subprocess.DEVNULL, cwd=BR)
    per, cross, m = single_row_clauses(out)
    want0 = {R for R in ALL if desc_p0(R, g, cycs, p) and R[1:1 + len(pre)] == pre}
    wantr = {R for R in ALL if all(R.index(1) < R.index(x) for x in C1 if x != 1)}
    res = [allowed(per.get(0, [])) == want0] + [allowed(per.get(r, [])) == wantr for r in (1, m["m"] - 1)]
    same = all(sorted(map(str, per.get(r, []))) == sorted(map(str, per.get(1, []))) for r in range(1, m["m"]))
    print("%s prefix %s: base rows %d; row 0 allowed set as described: %s (%d rows); rows 1 and last as described (1 before its cycle): %s %s; rows 1.. carry identical clauses: %s" % (
        name, pre, m["m"], res[0], len(want0), res[1], res[2], same))
    print("   two-row pure pair clauses: on row pairs %s, each %s" % (sorted(cross), sorted({str(sorted(c)) for cs in cross.values() for c in [[(k[1:], sg) for k, sg in cl] for cl in cs]})))

cyc = "(12)(34)(56)(78)"; s = parse_cycles(cyc, n); tau = lambda r: tuple(s[a] for a in reversed(r))
out = SC + "/t4.cnf"
subprocess.run([sys.executable, BR + "/encd.py", "9", "3", cyc, "4", out, "--lex", "--fix0", "--half", "--pairs", "--row1=6,3"], check=True, stdout=subprocess.DEVNULL, cwd=BR)
per, cross, m = single_row_clauses(out); K = m["K"]; mm = K + m["F"]
selfm = {R for R in ALL if tau(R) == R}
half = {R for R in ALL if not (R.index(9) < R.index(1) and R.index(9) < R.index(2))}
print("D K=4 row1=6,3: self-mapped rows (direct, all 9! rows walked): %d" % len(selfm))
print("   row 0 allowed = {135798642}: %s; row 1 allowed = self-mapped beginning 6,3: %s; rows 2,3 allowed = all self-mapped: %s %s; pair rows %d..%d allowed = '9 not before both 1 and 2': %s (first), %s (last)" % (
    allowed(per[0]) == {(1, 3, 5, 7, 9, 8, 6, 4, 2)}, allowed(per[1]) == {R for R in selfm if R[:2] == (6, 3)}, allowed(per[2]) == selfm, allowed(per[3]) == selfm,
    K, mm - 1, allowed(per[K]) == half, allowed(per[mm - 1]) == half))
print("   two-row pure pair clauses on row pairs %s" % sorted(cross))
