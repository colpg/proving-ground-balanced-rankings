"""t1.py n lam "cycles" [PREFIXLEN]: reviewer's independent check of enc.py with --rep --p0 --lex --pairs for a pure relabelling g.
1. enumerate ALL g-invariant tables (multisets of rows) by own code;
2. build, from the README's description of the normal form, the set NF of all (row 0, sorted rest) assignments;
3. CNF accepts every member of NF (one solver call each), and CNF + "not any member of NF" is UNSAT (one call): CNF == description;
4. every class of invariant tables under the normaliser of <g> has a member with a normal form (no class lost);
5. optionally the same with --prefix cases of length PREFIXLEN: every NF member is accepted by exactly the case its row 0 begins with.
"""
import sys, subprocess, time
from itertools import permutations, combinations
from common import *

n, lam, cyc = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
L = int(sys.argv[4]) if len(sys.argv) > 4 else 0
g = parse_cycles(cyc, n); cycs = cycles_of(g, n); p = max(len(c) for c in cycs)
full = [c for c in cycs if len(c) == p]
labels = range(1, n + 1)
trip = list(permutations(labels, 3)); tid = {t: i for i, t in enumerate(trip)}
img = lambda r, c: tuple(c[a] for a in r)

# 1. orbits of rows under g
orb_of = {}; orbs = []
for r in permutations(labels):
    if r in orb_of: continue
    o = [r]; q = img(r, g)
    while q != r: o.append(q); q = img(q, g)
    assert len(o) == p
    for q in o: orb_of[q] = len(orbs)
    orbs.append(o)
items = []
for o in orbs:
    c = {}
    for r in o:
        for t in combinations(r, 3): c[tid[t]] = c.get(tid[t], 0) + 1
    items.append(c)
t0 = time.time()
tables, nodes = all_multisets(items, len(trip), lam)
print("n=%d lam=%d g=%s p=%d: %d orbits of rows, %d invariant tables (%d nodes, %.1fs)" % (n, lam, cyc, p, len(orbs), len(tables), nodes, time.time() - t0))
for T in tables[:50]:
    assert is_psca([r for i in T for r in orbs[i]], n, lam)
tabset = set(tables); assert len(tabset) == len(tables)
if not tables:
    # the CNF must then be unsatisfiable
    out = SC + "/t1_%d_%d.cnf" % (n, lam)
    subprocess.run([sys.executable, BR + "/enc.py", str(n), str(lam), cyc, "0", out, "--lex", "--pairs", "--rep", "--p0"], check=True, stdout=subprocess.DEVNULL, cwd=BR)
    nv, body = read_cnf(out); print("no table; normalised CNF verdict:", solve(nv, body, [])); sys.exit(0)

# 2. the normal form, from the README's words
C1 = next(c for c in cycs if 1 in c)
def base_row(o):                                    # --rep: the row with 1 before the rest of its cycle
    b = [r for r in o if all(r.index(1) < r.index(x) for x in C1 if x != 1)]
    assert len(b) == 1
    return b[0]
def p0_ok(R):
    if R[0] != 1: return False
    pos = {a: i for i, a in enumerate(R)}
    others = [c for c in cycs if len(c) == p and 1 not in c]
    for c in others:
        if min(c, key=lambda a: pos[a]) != min(c): return False
    least = sorted(min(c) for c in others)
    if any(pos[least[i]] > pos[least[i + 1]] for i in range(len(least) - 1)): return False
    if p == 3 and pos[g[1]] > pos[g[g[1]]]: return False
    return True
def normal_forms(T):
    B = [base_row(orbs[i]) for i in T]
    out = set()
    for R in set(B):
        if p0_ok(R):
            rest = list(B); rest.remove(R); rest.sort(key=lambda r: vec(r, n), reverse=True)
            out.add((R,) + tuple(rest))
    return out
NF = set(); good = set()
for T in tables:
    f = normal_forms(T)
    if f: good.add(T); NF |= f
print("tables with a normal form: %d of %d; normal-form assignments: %d" % (len(good), len(tables), len(NF)))

# 4. classes under the normaliser of <g>
powers = []; h = tuple(range(n + 1))
for _ in range(p): powers.append(h); h = tuple(g[h[a]] for a in range(n + 1))
N = []
for c in permutations(labels):
    c = (0,) + c; ci = [0] * (n + 1)
    for a in labels: ci[c[a]] = a
    conj = tuple(c[g[ci[a]]] for a in range(n + 1))
    if conj in powers: N.append(c)
def act(T, c):
    return tuple(sorted(orb_of[img(orbs[i][0], c)] for i in T))
seen = set(); classes = lost = 0; lost_ex = None
for T in tables:
    if T in seen: continue
    cl = {act(T, c) for c in N}; assert cl <= tabset
    seen |= cl; classes += 1
    if not (cl & good): lost += 1; lost_ex = T
print("normaliser of <g>: %d elements; classes of tables: %d; classes with NO normal-form member: %d" % (len(N), classes, lost))
if lost_ex: print("   example of a lost class:", [orbs[i][0] for i in lost_ex])

# 3. the CNF
out = SC + "/t1_%d_%d.cnf" % (n, lam)
subprocess.run([sys.executable, BR + "/enc.py", str(n), str(lam), cyc, "0", out, "--lex", "--pairs", "--rep", "--p0"], check=True, stdout=subprocess.DEVNULL, cwd=BR)
nv, body = read_cnf(out); var, m = xmap(out)
NFl = sorted(NF); MAXC = int(__import__("os").environ.get("MAXC", "400"))
import random; random.seed(7)
sample = NFl if len(NFl) <= MAXC else random.sample(NFl, MAXC)
refused = [A for A in sample if solve(nv, body, [[u] for u in units_for(A, var, n)]) != 10]
print("CNF accepts NF members: %d of %d tried (of %d)" % (len(sample) - len(refused), len(sample), len(NFl)))
if refused: print("   REFUSED example:", refused[0])
block = [[-u for u in units_for(A, var, n)] for A in NFl]
rc = solve(nv, body, block)
print("CNF with every NF member forbidden:", "UNSAT (CNF has nothing outside NF)" if rc == 20 else "SAT: THE CNF ACCEPTS SOMETHING OUTSIDE THE DESCRIPTION rc=%d" % rc)

# 5. prefix cases
if L:
    cases = sorted({A[0][1:1 + L] for A in NFl})
    listed = subprocess.run([sys.executable, BR + "/cubes2.py", str(n), cyc, str(L)], capture_output=True, text=True, cwd=BR).stdout.split()
    listed = [tuple(int(x) for x in l.split(",")) for l in listed]
    print("prefix cases listed by cubes2.py: %d; prefixes that occur in NF: %d; occurring but not listed: %s" % (len(listed), len(cases), sorted(set(cases) - set(listed))))
    bad = 0; outside = 0
    for case in listed:
        o2 = SC + "/t1p.cnf"
        subprocess.run([sys.executable, BR + "/enc.py", str(n), str(lam), cyc, "0", o2, "--lex", "--pairs", "--rep", "--p0", "--prefix=" + ",".join(map(str, case))], check=True, stdout=subprocess.DEVNULL, cwd=BR)
        nv2, body2 = read_cnf(o2); var2, _ = xmap(o2)
        mine = [A for A in NFl if A[0][1:1 + L] == case]
        rc = solve(nv2, body2, [[-u for u in units_for(A, var2, n)] for A in mine])
        if rc != 20: outside += 1
        if mine:
            A = mine[0]
            if solve(nv2, body2, [[u] for u in units_for(A, var2, n)]) != 10: bad += 1
            Bm = next((B for B in NFl if B[0][1:1 + L] != case), None)
            if Bm and solve(nv2, body2, [[u] for u in units_for(Bm, var2, n)]) != 20: bad += 1
        else:
            if solve(nv2, body2, []) != 20: outside += 1
    print("prefix cases: %d with a wrong accept/refuse on a sample; %d accepting something outside their own share of NF" % (bad, outside))
