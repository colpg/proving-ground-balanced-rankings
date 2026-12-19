"""canon_test.py: does the normalisation (--rep --p0 --lex) lose arrays? For known arrays with a symmetry g, scramble them by
random relabellings that commute with g (or map its group to itself) and by reversal-free row shuffles, then carry out the
argument's steps by hand (move a first label to 1, normalise that row, pick base rows, sort the rest), and ask the solver whether
the normalised CNF accepts exactly that array (all pair variables fixed by unit clauses). Every answer must be SATISFIABLE.
usage: canon_test.py n lam "cycles" ROWS... (the rows of one array with that symmetry)"""
import sys, json, random, subprocess, os
from itertools import combinations
import enc
CAD = os.environ.get("CADICAL", "cadical")
n, lam, cycles = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
rows0 = [tuple(int(ch) for ch in r) for r in sys.argv[4:]]
g = enc.parse(cycles, n)
cycs = []; seen = set()
for a in range(1, n + 1):
    if a in seen: continue
    c = [a]
    while g[c[-1]] != a: c.append(g[c[-1]])
    seen.update(c); cycs.append(c)
p = max(len(c) for c in cycs); full = [c for c in cycs if len(c) == p]
relabel = lambda S, c: [tuple(c[x] for x in r) for r in S]
assert sorted(relabel(rows0, g)) == sorted(rows0), "the array does not have this symmetry"
def gp(a, i):
    for _ in range(i % p): a = g[a]
    return a
def random_normaliser():
    """a random relabelling mapping the group of g to itself: permute the full cycles, turn each, and (p = 3) maybe invert all"""
    perm = list(range(len(full))); random.shuffle(perm); inv = (p == 3 and random.random() < 0.5)
    c = {a: a for a in range(1, n + 1)}
    for j, cy in enumerate(full):
        tgt = full[perm[j]]; s = random.randrange(p)
        for i, a in enumerate(cy): c[a] = gp(tgt[0], (s - i) if inv else (s + i))
    return c
def canonical(S):
    S = list(S)
    R = next(r for r in S if len([c for c in cycs if r[0] in c][0]) == p)          # a row that begins with a label that is not fixed
    a = R[0]; C = next(c for c in full if a in c); c = {x: x for x in range(1, n + 1)}
    if C is full[0] or C == full[0]:
        for j in range(p): c[gp(a, j)] = gp(1, j)
    else:
        for j in range(p): c[gp(a, j)] = gp(1, j); c[gp(1, j)] = gp(a, j)
    S = relabel(S, c); R = tuple(c[x] for x in R); assert R[0] == 1
    pos = lambda r, x: r.index(x)
    if p == 3 and pos(R, g[1]) > pos(R, g[g[1]]):
        c = {x: x for x in range(1, n + 1)}
        for cy in full:
            for i in range(p): c[gp(cy[0], i)] = gp(cy[0], -i)
        S = relabel(S, c); R = tuple(c[x] for x in R)
    c = {x: x for x in range(1, n + 1)}
    for cy in full[1:]:
        f = min(cy, key=lambda x: pos(R, x))
        for i in range(p): c[gp(f, i)] = gp(cy[0], i)
    S = relabel(S, c); R = tuple(c[x] for x in R)
    order = sorted(full[1:], key=lambda cy: pos(R, cy[0])); c = {x: x for x in range(1, n + 1)}
    for j, cy in enumerate(order):
        for i in range(p): c[gp(cy[0], i)] = gp(full[1 + j][0], i)
    S = relabel(S, c); R = tuple(c[x] for x in R)
    assert sorted(relabel(S, g)) == sorted(S)
    base = [r for r in S if all(pos(r, 1) < pos(r, x) for x in full[0][1:])]
    assert len(base) == len(S) // p and R in base
    pairs = list(combinations(range(1, n + 1), 2))
    vec = lambda r: tuple(pos(r, a) < pos(r, b) for a, b in pairs)
    rest = sorted([r for r in base if r != R], key=vec, reverse=True)
    return [R] + rest
random.seed(1219)
name = "cnf/canon_%d_%d" % (n, lam)
subprocess.run([sys.executable, "enc.py", str(n), str(lam), cycles, "0", name + ".cnf", "--lex", "--pairs", "--rep", "--p0"], check=True, stdout=subprocess.DEVNULL)
m = json.load(open(name + ".cnf.map")); var = {(r, a, b): v for r, a, b, v in m["x"]}
lines = open(name + ".cnf").read().split("\n"); head = lines[0].split(); body = [l for l in lines[1:] if l]
ok = bad = 0; TRIALS = int(os.environ.get("TRIALS", "40"))
for t in range(TRIALS):
    S = relabel(rows0, random_normaliser()); random.shuffle(S)
    B = canonical(S)
    units = ["%d 0" % (var[(r, a, b)] if B[r].index(a) < B[r].index(b) else -var[(r, a, b)]) for r in range(len(B)) for a, b in combinations(range(1, n + 1), 2)]
    with open(name + ".t.cnf", "w") as f: f.write("p cnf %s %d\n" % (head[2], len(body) + len(units)) + "\n".join(body + units) + "\n")
    rc = subprocess.run([CAD, "-q", name + ".t.cnf"], stdout=subprocess.DEVNULL).returncode
    ok += (rc == 10); bad += (rc != 10)
    if rc != 10: print("REFUSED (rc %d):" % rc, " ".join("".join(map(str, r)) for r in B))
# the test must be able to fail: the same array with base rows 1 and 2 exchanged breaks the order, and must be refused
B = canonical(rows0); B[1], B[2] = B[2], B[1]
units = ["%d 0" % (var[(r, a, b)] if B[r].index(a) < B[r].index(b) else -var[(r, a, b)]) for r in range(len(B)) for a, b in combinations(range(1, n + 1), 2)]
with open(name + ".t.cnf", "w") as f: f.write("p cnf %s %d\n" % (head[2], len(body) + len(units)) + "\n".join(body + units) + "\n")
rc = subprocess.run([CAD, "-q", name + ".t.cnf"], stdout=subprocess.DEVNULL).returncode
print("n=%d lam=%d %s: %d of %d scrambled copies accepted after normalising by hand; %d refused | control with two base rows exchanged: %s" % (n, lam, cycles, ok, TRIALS, bad, "refused" if rc == 20 else "ACCEPTED (the test is blind)"))
