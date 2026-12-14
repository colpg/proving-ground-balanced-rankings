"""Exact extension test for ONE balanced table of 18 rows; no third-party packages."""
import argparse
from itertools import combinations
from rankings import check, EIGHT, OTHER

HALVES = [sum(1 << i for i in selection) for selection in combinations(range(18), 9)]


def extensions(rows):
    if not rows or not 3 <= len(rows[0]) <= 8:
        raise ValueError("expected 3 to 8 old labels")
    n = len(rows[0])
    check(rows, n, 3)
    labels = sorted(rows[0])
    new = str(n + 1)
    # Bit i of before[a,b] says a precedes b in row i.
    before = {(a, b): sum(1 << i for i, r in enumerate(rows) if r.index(a) < r.index(b))
              for a in labels for b in labels if a != b}
    # A choice for a is the mask of rows where a will precede the new label.
    options = {}
    for a in labels:
        groups = [before[a, b] for b in labels if b != a]
        options[a] = [m for m in HALVES if all((m & g).bit_count() == 6 for g in groups)]
    chosen = {}

    def visit(todo):
        if not todo:
            out = []
            for i, row in enumerate(rows):
                k = sum((m >> i) & 1 for m in chosen.values())
                out.append(row[:k] + new + row[k:])
            check(out, n + 1, 3)
            yield out
            return
        a = min(todo, key=lambda b: len(todo[b]))
        for m in todo[a]:
            # In each row, labels before the new one have to form a prefix.
            left = {}
            for b, masks in todo.items():
                if a == b:
                    continue
                left[b] = [q for q in masks if not (before[a, b] & q & ~m)
                           and not (before[b, a] & m & ~q)]
                if not left[b]:
                    break
            else:
                chosen[a] = m
                yield from visit(left)
                del chosen[a]

    return [len(options[a]) for a in labels], visit(options)


def extend(rows):
    sizes, choices = extensions(rows)
    return sizes, next(choices, None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rows", nargs="*", help="18 rows on 1..n, for 3 <= n <= 8")
    args = parser.parse_args()
    if args.rows:
        try:
            sizes, answer = extend(args.rows)
        except ValueError as exc:
            parser.error(str(exc))
        print("Options per label:", sizes)
        print(" ".join(answer) if answer else "No extension of this input.")
    else:
        for name, table in (("Na–Jedwab–Li", EIGHT), ("Gentle–Wanless", OTHER)):
            for k in (7, 8):
                rows = [row.replace("8", "") for row in table] if k == 7 else table
                sizes, answer = extend(rows)
                print(name, k, "to", k+1, "options:", sizes, "extends:", answer is not None)
                if k == 7 and answer is None:
                    raise RuntimeError("failed to recover an eight-label example")
