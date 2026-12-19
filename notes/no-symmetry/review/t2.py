"""t2.py n lam "cycles": reviewer's independent check of encd.py (tau = relabel by involution s, then reverse) with
--lex --fix0 --half --pairs.
1. enumerate ALL tau-invariant tables by own code (items: self-mapped rows, and pairs {r, tau r});
2. for each K build the set NF_K of assignments the description allows (row 0 fixed, self rows descending, pair rows chosen by
   --half and descending; a self-mapped row present twice may also sit in a pair slot);
3. CNF_K accepts each member (sampled) and CNF_K + "none of NF_K" is UNSAT;
4. every class of tables under the centraliser of s, with K(T) = K >= 1, has a member in normal form;
5. --row1 cases: each NF member with K >= 2 is accepted by exactly the case its row 1 begins with.
"""
import sys, subprocess, time, os, random
from itertools import permutations, combinations, product
from collections import Counter
from common import *

n, lam, cyc = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
s = parse_cycles(cyc, n); labels = range(1, n + 1)
assert all(s[s[a]] == a for a in labels)
fixed = [a for a in labels if s[a] == a]; two = [(a, s[a]) for a in labels if a < s[a]]
trip = list(permutations(labels, 3)); tid = {t: i for i, t in enumerate(trip)}
tau = lambda r: tuple(s[a] for a in reversed(r))
img = lambda r, c: tuple(c[a] for a in r)

item_of = {}; its = []
for r in permutations(labels):
    if r in item_of: continue
    q = tau(r); item_of[r] = item_of[q] = len(its); its.append((r,) if q == r else (r, q))
cnts = []
for it in its:
    c = {}
    for r in it:
        for t in combinations(r, 3): c[tid[t]] = c.get(tid[t], 0) + 1
    cnts.append(c)
t0 = time.time()
tables, nodes = all_multisets(cnts, len(trip), lam)
tabset = set(tables)
Kof = lambda T: sum(1 for i in T if len(its[i]) == 1)
byK = Counter(Kof(T) for T in tables)
print("n=%d lam=%d s=%s then reverse: %d self-mapped rows, %d pairs; %d invariant tables (%d nodes, %.1fs); by K: %s" % (
    n, lam, cyc, sum(1 for i in its if len(i) == 1), sum(1 for i in its if len(i) == 2), len(tables), nodes, time.time() - t0, dict(sorted(byK.items()))))
for T in tables[:50]: assert is_psca([r for i in T for r in its[i]], n, lam) and len([r for i in T for r in its[i]]) == 6 * lam

row0 = tuple([a for a, _ in two] + fixed + [b for _, b in reversed(two)])
assert tau(row0) == row0
def half_ok(r):
    if not fixed: return True
    f = fixed[0]; a, b = two[0]
    return not (r.index(f) < r.index(a) and r.index(f) < r.index(b))
key = lambda r: vec(r, n)

def normal_forms(T, K):
    """all assignments (self rows..., pair rows...) for the formula with K self-mapped base rows"""
    singles = Counter(its[i][0] for i in T if len(its[i]) == 1); pairs = [its[i] for i in T if len(its[i]) == 2]
    KT = sum(singles.values()); j = (KT - K)
    if j < 0 or j % 2: return set()
    j //= 2
    out = set(); rowsS = sorted(singles)
    for d in product(*[range(singles[r] // 2 + 1) for r in rowsS]):
        if sum(d) != j: continue
        rem = []; dbl = []
        for r, k in zip(rowsS, d): rem += [r] * (singles[r] - 2 * k); dbl += [r] * k
        if K >= 1:
            if row0 not in rem: continue
            rem.remove(row0); selfrows = [row0] + sorted(rem, key=key, reverse=True)
        else: selfrows = []
        choices = [[r for r in pr if half_ok(r)] for pr in pairs]
        assert all(choices)
        for ch in product(*choices):
            prs = sorted(list(ch) + dbl, key=key, reverse=True)
            assert all(half_ok(r) for r in prs)
            out.add(tuple(selfrows) + tuple(prs))
    return out

# centraliser of s
Cs = []
for c in permutations(labels):
    c = (0,) + c
    if all(c[s[a]] == s[c[a]] for a in labels): Cs.append(c)
act = lambda T, c: tuple(sorted(item_of[img(its[i][0], c)] for i in T))
seen = set(); classes = 0; lost = 0; lost_ex = None
for T in tables:
    if T in seen: continue
    cl = {act(T, c) for c in Cs}; assert cl <= tabset; seen |= cl; classes += 1
    K = Kof(T)
    if K >= 1 and not any(normal_forms(U, K) for U in cl): lost += 1; lost_ex = T
    if K == 0 and not normal_forms(T, 0): lost += 1; lost_ex = T
print("centraliser of s: %d elements; classes of tables: %d; classes with NO normal-form member: %d" % (len(Cs), classes, lost))
if lost_ex: print("   example of a lost class:", [its[i] for i in lost_ex])

random.seed(11); MAXC = int(os.environ.get("MAXC", "150"))
for K in range(6 * lam % 2, 6 * lam + 1, 2):
    NF = set()
    for T in tables: NF |= normal_forms(T, K)
    out = SC + "/t2_%d_%d_%d.cnf" % (n, lam, K)
    fl = ["--lex", "--half", "--pairs"] + (["--fix0"] if K >= 1 else [])
    subprocess.run([sys.executable, BR + "/encd.py", str(n), str(lam), cyc, str(K), out] + fl, check=True, stdout=subprocess.DEVNULL, cwd=BR)
    nv, body = read_cnf(out); var, m = xmap(out)
    NFl = sorted(NF); sample = NFl if len(NFl) <= MAXC else random.sample(NFl, MAXC)
    refused = [A for A in sample if solve(nv, body, [[u] for u in units_for(A, var, n)]) != 10]
    rc = solve(nv, body, [[-u for u in units_for(A, var, n)] for A in NFl])
    # plain formula: satisfiable exactly when some table has K(T) >= K with enough doubled rows, i.e. NF-free description
    outp = SC + "/t2p.cnf"
    subprocess.run([sys.executable, BR + "/encd.py", str(n), str(lam), cyc, str(K), outp], check=True, stdout=subprocess.DEVNULL, cwd=BR)
    nvp, bodyp = read_cnf(outp); rcp = solve(nvp, bodyp, [])
    print("K=%2d: tables with exactly K: %5d | NF members %6d | accepted %d of %d tried%s | CNF minus NF: %s | plain CNF: %s" % (
        K, byK.get(K, 0), len(NFl), len(sample) - len(refused), len(sample), " REFUSED e.g. %s" % (refused[0],) if refused else "",
        "UNSAT" if rc == 20 else "SAT (CNF ACCEPTS SOMETHING OUTSIDE THE DESCRIPTION)", "SAT" if rcp == 10 else "UNSAT"))
    if K >= 2 and NFl and os.environ.get("ROW1", "1") == "1":
        moved = [a for a in labels if s[a] != a]
        cases = [(a, b) for a in moved for b in moved if b not in (a, s[a])]
        bad = outside = 0
        for case in cases:
            o2 = SC + "/t2r.cnf"
            subprocess.run([sys.executable, BR + "/encd.py", str(n), str(lam), cyc, str(K), o2] + fl + ["--row1=%d,%d" % case], check=True, stdout=subprocess.DEVNULL, cwd=BR)
            nv2, body2 = read_cnf(o2); var2, _ = xmap(o2)
            mine = [A for A in NFl if A[1][:2] == case]
            if solve(nv2, body2, [[-u for u in units_for(A, var2, n)] for A in mine]) != 20: outside += 1
            if mine and solve(nv2, body2, [[u] for u in units_for(mine[0], var2, n)]) != 10: bad += 1
            other = next((B for B in NFl if B[1][:2] != case), None)
            if other and solve(nv2, body2, [[u] for u in units_for(other, var2, n)]) != 20: bad += 1
        assert all(any(A[1][:2] == c for c in cases) for A in NFl)
        print("      --row1: %d cases; wrong accept/refuse on samples: %d; cases accepting something outside their share: %d" % (len(cases), bad, outside))
