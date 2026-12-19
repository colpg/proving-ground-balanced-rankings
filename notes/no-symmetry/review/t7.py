"""t7.py n lam "cycles" K NSEEDS: sampled check of encd.py's normalisations where full enumeration is too big.
Take tables from the PLAIN formula (different solver seeds), decode by own code, scramble by a random renaming that commutes with s,
move each self-mapped row in turn to row 0 by the renaming that commutes with s, choose pair rows by the --half rule, sort, and ask
whether the normalised formula accepts exactly that. Then controls that must be refused."""
import sys, subprocess, random
from itertools import permutations, combinations
from common import *
n, lam, cyc, K, NS = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
s = parse_cycles(cyc, n); labels = range(1, n + 1)
fixed = [a for a in labels if s[a] == a]; two = [(a, s[a]) for a in labels if a < s[a]]
tau = lambda r: tuple(s[a] for a in reversed(r)); img = lambda r, c: tuple(c[a] for a in r)
row0 = tuple([a for a, _ in two] + fixed + [b for _, b in reversed(two)])
def half_ok(r):
    if not fixed: return True
    f = fixed[0]; a, b = two[0]
    return not (r.index(f) < r.index(a) and r.index(f) < r.index(b))
key = lambda r: vec(r, n)
Cs = []
for c in permutations(labels):
    c = (0,) + c
    if all(c[s[a]] == s[c[a]] for a in labels): Cs.append(c)

plain = SC + "/t7_plain.cnf"
subprocess.run([sys.executable, BR + "/encd.py", str(n), str(lam), cyc, str(K), plain], check=True, stdout=subprocess.DEVNULL, cwd=BR)
var, m = xmap(plain); F = m["F"]
tables = set()
nvp, bodyp = read_cnf(plain); random.seed(99); xs = sorted(var.values())
for seed in range(NS):
    extra = [[random.choice(xs) * random.choice((1, -1))] for _ in range(4 if seed else 0)]
    q = SC + "/t7_q.cnf"
    with open(q, "w") as fh:
        fh.write("p cnf %d %d\n" % (nvp, len(bodyp) + len(extra)) + "\n".join(bodyp) + "\n" + "".join("%d 0\n" % e[0] for e in extra))
    r = subprocess.run(["nice", "-n", "15", CAD, "-q", "--seed=%d" % seed, "--phase=%d" % (seed % 2), "-t", "20", q], capture_output=True, text=True)
    if r.returncode != 10: continue
    val = set()
    for line in r.stdout.splitlines():
        if line.startswith("v "): val.update(int(t) for t in line[2:].split() if int(t) > 0)
    rows = []
    for b in range(K + F):
        wins = {a: sum(1 for c in labels if c != a and ((var[(b, a, c)] in val) if a < c else (var[(b, c, a)] not in val))) for a in labels}
        row = tuple(sorted(labels, key=lambda a: -wins[a])); assert sorted(wins.values()) == list(range(n))
        rows += [row] if b < K else [row, tau(row)]
    assert is_psca(rows, n, lam) and sorted(map(tau, rows)) == sorted(rows)
    tables.add(tuple(sorted(rows)))
print("n=%d lam=%d %s K=%d: %d distinct tables from %d seeds" % (n, lam, cyc, K, len(tables), NS))

norm = SC + "/t7_norm.cnf"
flags = ["--lex", "--half", "--pairs"] + (["--fix0"] if K >= 1 else [])
subprocess.run([sys.executable, BR + "/encd.py", str(n), str(lam), cyc, str(K), norm] + flags, check=True, stdout=subprocess.DEVNULL, cwd=BR)
nv, body = read_cnf(norm); varn, _ = xmap(norm)
random.seed(5); acc = tried = 0; ctl_bad = 0; ctl = 0; r1ok = r1tried = 0; skipped = 0
moved = [a for a in labels if s[a] != a]; cases = [(a, b) for a in moved for b in moved if b not in (a, s[a])]
for T in sorted(tables):
    c1 = random.choice(Cs); T1 = [img(r, c1) for r in T]
    selfrows = sorted({r for r in T1 if tau(r) == r})
    if sum(1 for r in T1 if tau(r) == r) != K: skipped += 1; continue      # the plain formula also takes tables with more self-mapped rows
    for R in (selfrows if K >= 1 else [None]):
        if R is not None:
            c = next(c for c in Cs if img(R, c) == row0); T2 = [img(r, c) for r in T1]
        else: T2 = list(T1)
        S = [r for r in T2 if tau(r) == r]; rest = list(T2)
        for r in S: rest.remove(r)
        prs = []
        while rest:
            r = rest[0]; rest.remove(r); rest.remove(tau(r))
            prs.append(random.choice([q for q in (r, tau(r)) if half_ok(q)]))
        if K >= 1: S.remove(row0); S = [row0] + sorted(S, key=key, reverse=True)
        prs.sort(key=key, reverse=True); A = S + prs
        tried += 1; ok = solve(nv, body, [[u] for u in units_for(A, varn, n)]) == 10; acc += ok
        if not ok: print("REFUSED:", A)
        # controls
        bad_half = [i for i, r in enumerate(prs) if half_ok(tau(r)) is False]
        if bad_half:
            B = list(A); B[K + bad_half[0]] = tau(prs[bad_half[0]]); B[K:] = sorted(B[K:], key=key, reverse=True)
            ctl += 1; ctl_bad += solve(nv, body, [[u] for u in units_for(B, varn, n)]) != 20
        if len(prs) >= 2 and prs[0] != prs[1]:
            B = list(A); B[K], B[K + 1] = B[K + 1], B[K]; ctl += 1; ctl_bad += solve(nv, body, [[u] for u in units_for(B, varn, n)]) != 20
        if K >= 3 and A[1] != A[2]:
            B = list(A); B[1], B[2] = B[2], B[1]; ctl += 1; ctl_bad += solve(nv, body, [[u] for u in units_for(B, varn, n)]) != 20
        if K >= 2 and A[1] != row0:
            B = list(A); B[0], B[1] = B[1], B[0]; ctl += 1; ctl_bad += solve(nv, body, [[u] for u in units_for(B, varn, n)]) != 20
        if K >= 2 and tried <= 6:
            for case, want in ((A[1][:2], 10), (random.choice([c for c in cases if c != A[1][:2]]), 20)):
                o2 = SC + "/t7_r1.cnf"
                subprocess.run([sys.executable, BR + "/encd.py", str(n), str(lam), cyc, str(K), o2] + flags + ["--row1=%d,%d" % case], check=True, stdout=subprocess.DEVNULL, cwd=BR)
                nv2, body2 = read_cnf(o2); var2, _ = xmap(o2); r1tried += 1
                r1ok += solve(nv2, body2, [[u] for u in units_for(A, var2, n)]) == want
print("normalised formula accepted %d of %d hand-normalised tables (%d tables skipped: more self-mapped rows than K); controls wrongly accepted: %d of %d; --row1 verdicts as expected: %d of %d" % (acc, tried, skipped, ctl_bad, ctl, r1ok, r1tried))
