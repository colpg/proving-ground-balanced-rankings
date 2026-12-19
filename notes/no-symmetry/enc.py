"""CNF for: is there a perfect sequence covering array PSCA(n,3,lam) (6*lam rows) that is mapped to itself by a given symmetry?

A symmetry is a relabelling g of 1..n, with or without reading every row backwards (rev). The array is a union of orbits of the
cyclic group it generates; every orbit is taken to have full size p (the order). That holds when the symmetry moves every row:
always without reversal, and with reversal unless g is an involution with at most one fixed label, in which case a row can be
its own image. This file refuses that case; encd.py writes it (see README.md). One base row stands for each orbit.

usage: enc.py n lam "cycles" rev out.cnf [--fix-first] [--orient] [--lex] [--pairs] [--first1] [--rep] [--p0] [--prefix=a,b,..] [--second=d]
  cycles like "(123)(456)(789)" or "id"; rev 0 or 1.
  --fix-first: base row 0 is 1,2,...,n (sound only when every relabelling commutes with the symmetry: g = id).
  --orient: in every base row label 1 comes before label 2 (sound when rev = 1 and g = id: a base row may be replaced by its reverse).
  --lex: base rows in descending order of their pair-order vectors, ties allowed (always sound: rows come in no order).
  --rep, --p0: see the comments beside them and p0_constraints below. --prefix, --second: case splits, not normalisations.
Variables are printed to out.cnf.map as JSON for decoding.
"""
import json, sys
from itertools import permutations, combinations


def parse(cycles, n):
    g = {i: i for i in range(1, n + 1)}
    if cycles != "id":
        for c in cycles.strip("()").split(")("):
            c = [int(ch) for ch in c]
            for i, a in enumerate(c): g[a] = c[(i + 1) % len(c)]
    return g


def main():
    n, lam, cycles, rev, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5]
    flags = set(sys.argv[6:]); g = parse(cycles, n)
    moved = [a for a in g if g[a] != a]
    if rev and moved and all(g[g[a]] == a for a in g) and n - len(moved) <= 1:
        sys.exit("refused: with reversal and this involution a row can be its own image, so orbits need not have full size; use encd.py")

    def act(t):
        a, b, c = t
        return (g[c], g[b], g[a]) if rev else (g[a], g[b], g[c])

    # order of the symmetry on ordered triples and on rows: least p with sigma^p = identity as a map on rows
    def power_is_identity(k):
        h = {i: i for i in g}
        for _ in range(k): h = {i: g[h[i]] for i in h}
        return all(h[i] == i for i in h) and (not rev or k % 2 == 0)
    p = next(k for k in range(1, 100) if power_is_identity(k))
    rows = 6 * lam; assert rows % p == 0, "the order must divide the number of rows"
    m = rows // p
    trip = list(permutations(range(1, n + 1), 3))
    seen = set(); classes = []
    for t in trip:
        if t in seen: continue
        orb = [t]; u = act(t)
        while u != t: orb.append(u); u = act(u)
        seen.update(orb); assert p % len(orb) == 0
        mult = p // len(orb)
        if lam % mult:
            print("IMPOSSIBLE by count: the ordered triple", t, "is in an orbit of size", len(orb), "so its count is a multiple of", mult); sys.exit(3)
        classes.append((orb, lam // mult))
    nv = [0]; cl = []

    def new():
        nv[0] += 1; return nv[0]
    x = {(r, a, b): new() for r in range(m) for a, b in combinations(range(1, n + 1), 2)}

    def before(r, a, b): return x[(r, a, b)] if a < b else -x[(r, b, a)]
    for r in range(m):
        for a, b, c in combinations(range(1, n + 1), 3):
            cl.append([-x[(r, a, b)], -x[(r, b, c)], x[(r, a, c)]]); cl.append([x[(r, a, b)], x[(r, b, c)], -x[(r, a, c)]])
    y = {}
    for r in range(m):
        for t in trip:
            v = new(); y[(r, t)] = v; l1, l2 = before(r, t[0], t[1]), before(r, t[1], t[2])
            cl.append([-v, l1]); cl.append([-v, l2]); cl.append([v, -l1, -l2])

    def exactly(lits, k):
        """Sequential counter. S[j] is True, False or a literal meaning: at least j of the literals read so far are true."""
        S = [True] + [False] * (k + 1)
        for l in lits:
            T = [True]
            for j in range(1, k + 2):
                A, B = S[j], S[j - 1]
                if A is False and B is False: T.append(False)
                elif A is False and B is True: T.append(l)
                elif A is False:
                    s = new(); cl.append([-s, B]); cl.append([-s, l]); cl.append([s, -B, -l]); T.append(s)
                elif B is True:
                    s = new(); cl.append([-A, s]); cl.append([-l, s]); cl.append([-s, A, l]); T.append(s)
                else:
                    assert A is not True and B is not False
                    s = new(); cl.append([-A, s]); cl.append([-B, -l, s]); cl.append([-s, A, B]); cl.append([-s, A, l]); T.append(s)
            S = T
        assert S[k] is not False, "more wanted than there are literals"
        if S[k] is not True: cl.append([S[k]])
        if S[k + 1] is not False: cl.append([-S[k + 1]])
    for orb, k in classes:
        exactly([y[(r, t)] for r in range(m) for t in orb], k)
    pairs = list(combinations(range(1, n + 1), 2))
    if "--pairs" in flags:
        # implied by the triple counts (for n >= 3): every ordered pair a, b has a before b in exactly half the rows
        seenp = set()
        for a0, b0 in permutations(range(1, n + 1), 2):
            if (a0, b0) in seenp: continue
            orb = [(a0, b0)]; f = lambda t: (g[t[1]], g[t[0]]) if rev else (g[t[0]], g[t[1]]); u = f((a0, b0))
            while u != (a0, b0): orb.append(u); u = f(u)
            seenp.update(orb); mult = p // len(orb); assert (3 * lam) % mult == 0
            exactly([before(r, c, d) for r in range(m) for c, d in orb], 3 * lam // mult)
    if "--first1" in flags:
        # sound with --lex when the relabellings that commute with the symmetry can move some first label to 1 (see README.md)
        assert "--lex" in flags
        for b0 in range(2, n + 1): cl.append([x[(0, 1, b0)]])
    for fl in flags:
        if fl.startswith("--second="):
            # a case split, not a normalisation: base row 0 has label d in its second place (after label 1)
            assert "--first1" in flags; d = int(fl.split("=")[1]); assert 2 <= d <= n
            for b0 in range(2, n + 1):
                if b0 != d: cl.append([before(0, d, b0)])
    if "--rep" in flags:
        # a normalisation of the choice of base rows, for a pure relabelling of prime order p whose cycle through label 1 has length p:
        # in the p rows of one orbit the first of that cycle's labels to appear is carried round the cycle, so exactly one row of
        # the orbit has label 1 before the cycle's other labels. Take that row as the base row.
        assert not rev and all(p % q for q in range(2, p)), "--rep is for a pure relabelling of prime order"
        cyc = [1]
        while g[cyc[-1]] != 1: cyc.append(g[cyc[-1]])
        assert len(cyc) == p
        for r in range(m):
            for b0 in cyc[1:]: cl.append([before(r, 1, b0)])
    if "--p0" in flags:
        # Base row 0 is chosen and normalised; it is then left out of the lexicographic chain (see p0_constraints below and README.md).
        assert "--rep" in flags and "--first1" not in flags
        for u, v in p0_constraints(g, p, n): cl.append([before(0, u, v)])
    for fl in flags:
        if fl.startswith("--prefix="):
            # a case split, not a normalisation: base row 0 begins 1, then these labels in this order
            assert "--p0" in flags; pre = [1] + [int(t) for t in fl.split("=")[1].split(",") if t]
            assert len(set(pre)) == len(pre) and all(1 <= t <= n for t in pre)
            for i, u in enumerate(pre):
                for v in range(1, n + 1):
                    if v not in pre[:i + 1]: cl.append([before(0, u, v)])
    if "--fix-first" in flags:
        assert cycles == "id"
        for a, b in pairs: cl.append([x[(0, a, b)]])
    if "--orient" in flags:
        assert cycles == "id" and rev
        for r in range(m): cl.append([x[(r, 1, 2)]])
    if "--lex" in flags:
        first = 1 if ("--fix-first" in flags or "--p0" in flags) else 0
        for r in range(first, m - 1):
            # vector of row r <= vector of row r+1, true counted above false: e_i = "equal on the first i places"
            e = None
            for a, b in pairs:
                u, v = x[(r, a, b)], x[(r + 1, a, b)]
                # while equal so far: not (u false and v true) in the order where true comes first, that is u or not v
                cl.append(([-e] if e else []) + [u, -v])
                ne = new()                               # ne <- e and (u == v); only this direction is needed for soundness of the chain
                cl.append(([-e] if e else []) + [-u, -v, ne]); cl.append(([-e] if e else []) + [u, v, ne])
                # and ne -> e, ne -> (u == v), so that ne is never true by accident
                if e: cl.append([-ne, e])
                cl.append([-ne, -u, v]); cl.append([-ne, u, -v])
                e = ne
    with open(out, "w") as f:
        f.write("p cnf %d %d\n" % (nv[0], len(cl)))
        for c in cl: f.write(" ".join(map(str, c)) + " 0\n")
    json.dump({"n": n, "lam": lam, "cycles": cycles, "rev": rev, "p": p, "m": m, "x": [[r, a, b, v] for (r, a, b), v in x.items()]}, open(out + ".map", "w"))
    print("n=%d lam=%d symmetry %s%s order %d base rows %d | classes %d | vars %d clauses %d" % (n, lam, cycles, " reversed" if rev else "", p, m, len(classes), nv[0], len(cl)))


def p0_constraints(g, p, n):
    """Pairs (u, v) meaning: label u is before label v in base row 0. For a pure relabelling g of prime order p with at most one
    fixed label. Why some array in every class has such a row: some row begins with a label a that is not fixed (a fixed label
    cannot begin every row, since it is before any other label in only half the rows). The relabellings that commute with g
    carry a to 1, so take a row that begins with 1; it is its orbit's base row under --rep. The relabellings that fix 1 and map
    the group of g to itself turn each other cycle, permute the other cycles, and (p = 3) invert every cycle at once; each keeps
    'label 1 before the rest of its cycle' in every row, so the base rows stay base rows. Use them on that row to make:
    the least label of each other cycle the first of its cycle; those least labels in increasing order; and for p = 3, g(1) before g(g(1))."""
    cycs = []; seen = set()
    for a in range(1, n + 1):
        if a in seen: continue
        c = [a]
        while g[c[-1]] != a: c.append(g[c[-1]])
        seen.update(c); cycs.append(c)
    full = [c for c in cycs if len(c) == p]; fixed = [c for c in cycs if len(c) == 1]
    assert len(full) + len(fixed) == len(cycs) and len(fixed) <= 1 and full[0][0] == 1 and p in (2, 3)
    out = [(1, v) for v in range(2, n + 1)]
    for c in full[1:]: out += [(c[0], v) for v in c[1:]]
    out += [(full[i][0], full[i + 1][0]) for i in range(1, len(full) - 1)]
    if p == 3: out.append((full[0][1], full[0][2]))
    return out


if __name__ == "__main__":
    main()
