"""encd.py: CNF for a balanced array (every ordered triple of distinct labels a subsequence of exactly lam rows; 6*lam rows of
n labels) that is mapped to itself by tau = "relabel by the involution s, then reverse every row", when tau may map a row TO ITSELF.

enc.py cannot do this case: it takes the symmetry to move every row, which is true for a pure relabelling and for plain reversal,
and false here. A row is its own image exactly when it reads x1 x2 .. xh [f] s(xh) .. s(x2) s(x1): one label of each 2-cycle in
the first half, the fixed label f (n odd) in the middle, the partners mirrored. So s must be a product of floor(n/2) 2-cycles.

Unknowns: K rows that are their own image (base rows 0..K-1), and F = (6*lam - K)/2 pairs {r, tau r} (base rows K..K+F-1,
one row of each pair). Nothing forbids a pair row from being its own image; it then stands for two equal rows. So the formula
for K accepts every array with exactly K self-mapped rows, and some with more: the safe direction for a refutation, and the
reason why "satisfiable for K" means "at least K, in steps of two". tau maps the ordered triple (a,b,c) to (s c, s b, s a), and row r holds t exactly when tau r holds tau t.
Count for a triple t with tau t != t:   sum over self-mapped rows [t in r]  +  sum over pairs ([t in r] + [tau t in r])  =  lam.
Count for a triple t with tau t  = t:   sum over self-mapped rows [t in r]  +  2 * sum over pairs [t in r]              =  lam.

usage: encd.py n lam "cycles" K out.cnf [--lex] [--fix0] [--half] [--pairs] [--row1=a,b,..]
  --lex    the self-mapped rows in descending order of their pair vectors, and the pair rows likewise (two separate chains)
  --fix0   self-mapped row 0 is the row l1 l2 .. lh [f] s(lh) .. s(l1), li the least label of the i-th 2-cycle: the relabellings
           that commute with s carry any self-mapped row to this one, and they keep the whole set-up (needs K >= 1). Row 0 is
           then left out of the chain.
  --half   (n odd) of each pair, take the row in which the fixed label f is not before both labels of the first 2-cycle: if f
           is before both in r it is after both in tau r.
  --pairs  the implied pair counts: every ordered pair in exactly half the rows.
  --row1=  a case split, not a normalisation: self-mapped row 1 begins with these labels (needs K >= 2).
"""
import sys, json
from itertools import combinations, permutations
from enc import parse


def main():
    n, lam, cycles, K, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5]
    flags = set(sys.argv[6:]); s = parse(cycles, n)
    assert all(s[s[a]] == a for a in s), "s must be an involution"
    fixed_labels = [a for a in s if s[a] == a]; two = [(a, s[a]) for a in s if a < s[a]]
    assert len(fixed_labels) == n % 2 and len(two) == n // 2, "a row can be its own image only if s is a product of floor(n/2) 2-cycles"
    rows = 6 * lam; assert 0 <= K <= rows and (rows - K) % 2 == 0, "K must have the parity of the number of rows"
    F = (rows - K) // 2; m = K + F
    tau = lambda t: (s[t[2]], s[t[1]], s[t[0]])
    trip = list(permutations(range(1, n + 1), 3))
    nv = [0]; cl = []

    def new():
        nv[0] += 1; return nv[0]
    x = {(r, a, b): new() for r in range(m) for a, b in combinations(range(1, n + 1), 2)}

    def before(r, a, b): return x[(r, a, b)] if a < b else -x[(r, b, a)]
    for r in range(m):
        for a, b, c in combinations(range(1, n + 1), 3):
            cl.append([-x[(r, a, b)], -x[(r, b, c)], x[(r, a, c)]]); cl.append([x[(r, a, b)], x[(r, b, c)], -x[(r, a, c)]])
    # a self-mapped row: a before b exactly when s(b) before s(a)
    for r in range(K):
        for a, b in permutations(range(1, n + 1), 2):
            u, v = before(r, a, b), before(r, s[b], s[a])
            if u != v:
                assert u != -v, "the pair (a, s a) would have to be in both orders"
                cl.append([-u, v]); cl.append([u, -v])
    y = {}
    for r in range(m):
        for t in trip:
            v = new(); y[(r, t)] = v; l1, l2 = before(r, t[0], t[1]), before(r, t[1], t[2])
            cl.append([-v, l1]); cl.append([-v, l2]); cl.append([v, -l1, -l2])

    def exactly(lits, k):
        """Sequential counter over a list of literals (a literal listed twice counts twice)."""
        S = [True] + [False] * (k + 1)
        for l in lits:
            T = [True]
            for j in range(1, k + 2):
                A, B = S[j], S[j - 1]
                if A is False and B is False: T.append(False)
                elif A is False and B is True: T.append(l)
                elif A is False:
                    q = new(); cl.append([-q, B]); cl.append([-q, l]); cl.append([q, -B, -l]); T.append(q)
                elif B is True:
                    q = new(); cl.append([-A, q]); cl.append([-l, q]); cl.append([-q, A, l]); T.append(q)
                else:
                    q = new(); cl.append([-A, q]); cl.append([-B, -l, q]); cl.append([-q, A, B]); cl.append([-q, A, l]); T.append(q)
            S = T
        if S[k] is False: cl.append([]); return          # fewer literals than wanted: no array
        if S[k] is not True: cl.append([S[k]])
        if S[k + 1] is not False: cl.append([-S[k + 1]])
    seen = set(); nself = 0
    for t in trip:
        if t in seen: continue
        u = tau(t); seen.update((t, u))
        if u == t:
            nself += 1
            exactly([y[(r, t)] for r in range(K)] + [y[(r, t)] for r in range(K, m) for _ in (0, 1)], lam)
        else:
            exactly([y[(r, t)] for r in range(K)] + [y[(r, w)] for r in range(K, m) for w in (t, u)], lam)
    pairs = list(combinations(range(1, n + 1), 2))
    if "--pairs" in flags:
        seenp = set()
        for a, b in permutations(range(1, n + 1), 2):
            if (a, b) in seenp: continue
            c, d = s[b], s[a]; seenp.update(((a, b), (c, d)))
            if (c, d) == (a, b): exactly([before(r, a, b) for r in range(K)] + [before(r, a, b) for r in range(K, m) for _ in (0, 1)], 3 * lam)
            else: exactly([before(r, a, b) for r in range(K)] + [before(r, e, f) for r in range(K, m) for e, f in ((a, b), (c, d))], 3 * lam)
    if "--fix0" in flags:
        assert K >= 1
        row0 = [a for a, _ in two] + fixed_labels + [b for _, b in reversed(two)]
        assert sorted(row0) == list(range(1, n + 1)) and [s[a] for a in reversed(row0)] == row0
        for a, b in pairs: cl.append([x[(0, a, b)] if row0.index(a) < row0.index(b) else -x[(0, a, b)]])
    for fl in flags:
        if fl.startswith("--row1="):
            # a case split, not a normalisation: self-mapped row 1 begins with these labels in this order
            assert K >= 2; pre = [int(t) for t in fl.split("=")[1].split(",") if t]
            for i, u in enumerate(pre):
                for v in range(1, n + 1):
                    if v not in pre[:i + 1]: cl.append([before(1, u, v)])
    if "--half" in flags and fixed_labels:
        f = fixed_labels[0]; a, b = two[0]
        for r in range(K, m): cl.append([before(r, a, f), before(r, b, f)])
    if "--lex" in flags:
        def chain(lo, hi):
            for r in range(lo, hi - 1):
                e = None
                for a, b in pairs:
                    u, v = x[(r, a, b)], x[(r + 1, a, b)]
                    cl.append(([-e] if e else []) + [u, -v])
                    ne = new()
                    cl.append(([-e] if e else []) + [-u, -v, ne]); cl.append(([-e] if e else []) + [u, v, ne])
                    if e: cl.append([-ne, e])
                    cl.append([-ne, -u, v]); cl.append([-ne, u, -v])
                    e = ne
        chain(1 if "--fix0" in flags else 0, K); chain(K, m)
    with open(out, "w") as fh:
        fh.write("p cnf %d %d\n" % (nv[0], len(cl)))
        for c in cl: fh.write(" ".join(map(str, c)) + " 0\n")
    json.dump({"mode": "selfmapped", "n": n, "lam": lam, "cycles": cycles, "K": K, "F": F, "x": [[r, a, b, v] for (r, a, b), v in x.items()]}, open(out + ".map", "w"))
    print("n=%d lam=%d relabel by %s then reverse | %d self-mapped rows, %d pairs | %d triples mapped to themselves | vars %d clauses %d" % (n, lam, cycles, K, F, nself, nv[0], len(cl)))


if __name__ == "__main__":
    main()
