"""Reviewer's own helpers. Nothing here imports the code under review.
BR: the directory of the encoders under review (the parent of this one). SC: a scratch directory for formulas (SCRATCH, or a
new temporary one). CAD: the solver (CADICAL, default "cadical")."""
import re, subprocess, json, os, tempfile
from itertools import permutations, combinations

BR = os.environ.get("ENCODERS") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SC = os.environ.get("SCRATCH") or tempfile.mkdtemp(prefix="review_")
CAD = os.environ.get("CADICAL", "cadical")


def parse_cycles(txt, n):
    g = list(range(n + 1))
    if txt != "id":
        for c in re.findall(r"\(([0-9]+)\)", txt):
            c = [int(ch) for ch in c]
            for i, a in enumerate(c): g[a] = c[(i + 1) % len(c)]
    return g


def cycles_of(g, n):
    seen = set(); out = []
    for a in range(1, n + 1):
        if a in seen: continue
        c = [a]; b = g[a]
        while b != a: c.append(b); b = g[b]
        seen.update(c); out.append(c)
    return out


def all_multisets(items, ntrip, lam):
    """items: list of dicts triple_index -> count. Every multiset of items whose counts sum to lam on every triple, each once,
    as a sorted tuple of item indices."""
    cover = [[] for _ in range(ntrip)]
    for i, c in enumerate(items):
        for t in c: cover[t].append(i)
    itl = [list(c.items()) for c in items]
    count = [0] * ntrip; forb = [0] * len(items); sols = []; chosen = []; nodes = [0]

    def rec():
        nodes[0] += 1
        best = None
        for t in range(ntrip):
            if count[t] < lam:
                k = len(cover[t])
                if best is None or k < bk: best, bk = t, k
        if best is None:
            sols.append(tuple(sorted(chosen))); return
        newly = []
        for i in cover[best]:
            if forb[i]: continue
            if any(count[u] + k > lam for u, k in itl[i]): continue
            for u, k in itl[i]: count[u] += k
            chosen.append(i); rec(); chosen.pop()
            for u, k in itl[i]: count[u] -= k
            forb[i] += 1; newly.append(i)
        for i in newly: forb[i] -= 1
    rec()
    return sols, nodes[0]


def is_psca(rows, n, lam):
    from collections import Counter
    c = Counter(t for r in rows for t in combinations(r, 3))
    return len(rows) == 6 * lam and all(c[t] == lam for t in permutations(range(1, n + 1), 3))


def read_cnf(path):
    lines = open(path).read().split("\n"); head = lines[0].split(); body = [l for l in lines[1:] if l]
    return int(head[2]), body


def solve(nvars, body, extra, tag="q"):
    """extra: list of clauses (lists of ints). returns 10 or 20"""
    p = SC + "/%s.cnf" % tag
    with open(p, "w") as f:
        f.write("p cnf %d %d\n" % (nvars, len(body) + len(extra)))
        f.write("\n".join(body)); f.write("\n")
        for c in extra: f.write(" ".join(map(str, c)) + " 0\n")
    return subprocess.run(["nice", "-n", "15", CAD, "-q", p], stdout=subprocess.DEVNULL).returncode


def xmap(path):
    m = json.load(open(path + ".map"))
    return {(r, a, b): v for r, a, b, v in m["x"]}, m


def units_for(rows, var, n):
    """unit literals fixing base row r to rows[r]"""
    out = []
    for r, row in enumerate(rows):
        pos = {a: i for i, a in enumerate(row)}
        for a, b in combinations(range(1, n + 1), 2):
            out.append(var[(r, a, b)] if pos[a] < pos[b] else -var[(r, a, b)])
    return out


def vec(row, n):
    pos = {a: i for i, a in enumerate(row)}
    return tuple(pos[a] < pos[b] for a, b in combinations(range(1, n + 1), 2))
