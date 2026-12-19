"""t8.py n lam "cycles" NSEEDS [ROWS...]: sampled check of enc.py --rep --p0 --lex --pairs where full enumeration is too big.
Tables come from the PLAIN formula (random extra unit clauses for variety) or from ROWS given on the command line. For each table:
scramble by a random member of the normaliser of <g>; then for EVERY row R that begins with a label g moves, and EVERY renaming c
in the normaliser with c(R) meeting the README's description of base row 0, build (c(R), other base rows sorted) and ask the
normalised formula. All must be accepted. Controls: two unequal base rows exchanged; a base row replaced by another row of its orbit."""
import sys, subprocess, random
from itertools import permutations, combinations
from common import *
n, lam, cyc, NS = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]); given = sys.argv[5:]
g = parse_cycles(cyc, n); cycs = cycles_of(g, n); p = max(len(c) for c in cycs); labels = range(1, n + 1)
img = lambda r, c: tuple(c[a] for a in r); C1 = next(c for c in cycs if 1 in c); movedl = {a for a in labels if g[a] != a}
powers = []; h = tuple(range(n + 1))
for _ in range(p): powers.append(h); h = tuple(g[h[a]] for a in range(n + 1))
N = []
for c in permutations(labels):
    c = (0,) + c; ci = [0] * (n + 1)
    for a in labels: ci[c[a]] = a
    if tuple(c[g[ci[a]]] for a in range(n + 1)) in powers: N.append(c)
def desc_p0(R):
    if R[0] != 1: return False
    pos = {a: i for i, a in enumerate(R)}
    others = [c for c in cycs if len(c) == p and 1 not in c]
    for c in others:
        if min(c, key=lambda a: pos[a]) != min(c): return False
    least = sorted(min(c) for c in others)
    if any(pos[least[i]] > pos[least[i + 1]] for i in range(len(least) - 1)): return False
    if p == 3 and pos[g[1]] > pos[g[g[1]]]: return False
    return True
tables = set()
if given: tables.add(tuple(sorted(tuple(int(ch) for ch in r) for r in given)))
else:
    plain = SC + "/t8_plain.cnf"
    subprocess.run([sys.executable, BR + "/enc.py", str(n), str(lam), cyc, "0", plain], check=True, stdout=subprocess.DEVNULL, cwd=BR)
    var, m = xmap(plain); nvp, bodyp = read_cnf(plain); random.seed(3); xs = sorted(var.values())
    for seed in range(NS):
        extra = [random.choice(xs) * random.choice((1, -1)) for _ in range(4 if seed else 0)]
        q = SC + "/t8_q.cnf"
        with open(q, "w") as fh:
            fh.write("p cnf %d %d\n" % (nvp, len(bodyp) + len(extra)) + "\n".join(bodyp) + "\n" + "".join("%d 0\n" % e for e in extra))
        r = subprocess.run(["nice", "-n", "15", CAD, "-q", "--seed=%d" % seed, "-t", "20", q], capture_output=True, text=True)
        if r.returncode != 10: continue
        val = set()
        for line in r.stdout.splitlines():
            if line.startswith("v "): val.update(int(t) for t in line[2:].split() if int(t) > 0)
        rows = []
        for b in range(m["m"]):
            wins = {a: sum(1 for c in labels if c != a and ((var[(b, a, c)] in val) if a < c else (var[(b, c, a)] not in val))) for a in labels}
            row = tuple(sorted(labels, key=lambda a: -wins[a])); assert sorted(wins.values()) == list(range(n))
            for _ in range(p): rows.append(row); row = img(row, g)
        tables.add(tuple(sorted(rows)))
for T in tables: assert is_psca(list(T), n, lam) and sorted(img(r, g) for r in T) == sorted(T)
print("n=%d lam=%d %s: %d distinct tables; normaliser of <g> has %d members" % (n, lam, cyc, len(tables), len(N)))
norm = SC + "/t8_norm.cnf"
subprocess.run([sys.executable, BR + "/enc.py", str(n), str(lam), cyc, "0", norm, "--lex", "--pairs", "--rep", "--p0"], check=True, stdout=subprocess.DEVNULL, cwd=BR)
nv, body = read_cnf(norm); varn, _ = xmap(norm); key = lambda r: vec(r, n)
random.seed(8); acc = tried = 0; ctl = ctl_bad = 0; noform = 0; MAXR = int(__import__("os").environ.get("MAXR", "1000"))
for T in sorted(tables):
    c1 = random.choice(N); T1 = [img(r, c1) for r in T]
    starts = sorted({r for r in T1 if r[0] in movedl})
    assert starts
    random.shuffle(starts)
    for R in starts[:MAXR]:
        cs = [c for c in N if desc_p0(img(R, c))]
        if not cs: noform += 1; print("NO RENAMING normalises the row", R); continue
        for c in cs:
            T2 = [img(r, c) for r in T1]; R2 = img(R, c)
            base = [r for r in T2 if all(r.index(1) < r.index(x) for x in C1 if x != 1)]
            assert len(base) == len(T2) // p and R2 in base
            base.remove(R2); A = [R2] + sorted(base, key=key, reverse=True)
            tried += 1; ok = solve(nv, body, [[u] for u in units_for(A, varn, n)]) == 10; acc += ok
            if not ok: print("REFUSED:", A)
            if tried % 7 == 1:
                if len(A) >= 3 and A[1] != A[2]:
                    B = list(A); B[1], B[2] = B[2], B[1]; ctl += 1; ctl_bad += solve(nv, body, [[u] for u in units_for(B, varn, n)]) != 20
                B = list(A); B[-1] = img(B[-1], g); ctl += 1; ctl_bad += solve(nv, body, [[u] for u in units_for(B, varn, n)]) != 20
                B = list(A); B[0], B[1] = B[1], B[0]
                if not desc_p0(B[0]) or sorted(B[1:], key=key, reverse=True) != B[1:]:
                    ctl += 1; ctl_bad += solve(nv, body, [[u] for u in units_for(B, varn, n)]) != 20
print("normalised formula accepted %d of %d (table, start row, renaming) triples; start rows that could not be normalised: %d; controls wrongly accepted: %d of %d" % (acc, tried, noform, ctl_bad, ctl))
