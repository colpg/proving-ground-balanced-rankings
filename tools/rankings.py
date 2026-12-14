"""Test a proposed ranking table by directly counting ordered subsequences."""
import argparse
from collections import Counter
from itertools import combinations, permutations

# Na, Jedwab and Li, arXiv:2202.01948, Proposition 4.6 (iii), (iv).
EIGHT = "12345678 85672341 15468237 82731564 17624385 84357612 27561843 54238176 28461573 51738246 31864275 68137542 32654187 65327814 37461528 64738251 47218653 74581326".split()
NINE = "123456897 258714936 473165892 519627384 649572381 768241935 154372968 217865349 461327958 526941873 675914823 742856319 198426537 239754186 498175632 583617294 683542791 739261485 318697425 348592176 829436751 879135264 953784612 963281547".split()
# Gentle and Wanless, arXiv:2202.01960, Theorem 3.2, relabelled 0..7 to 1..8.
OTHER = "15823674 16783452 17543268 18462573 27658314 28564137 28741356 36587412 37862154 38521476 42637185 45786213 48317265 53462178 57162438 61324587 64875312 72345186".split()


def check(rows, n=9, copies=3):
    labels = "123456789"[:n]
    if len(rows) != 6 * copies:
        raise ValueError(f"expected {6 * copies} rows")
    for i, row in enumerate(rows, 1):
        if "".join(sorted(row)) != labels:
            raise ValueError(f"row {i} is not a permutation of {labels}")
    counts = Counter(t for row in rows for t in combinations(row, 3))
    for t in permutations(labels, 3):
        if counts[t] != copies:
            raise ValueError(f"{''.join(t)} occurs {counts[t]} times; expected {copies}")


def test():
    if not __debug__:
        raise RuntimeError("run without -O")
    check(EIGHT, 8, 3)
    check(OTHER, 8, 3)
    check(NINE, 9, 4)
    check(EIGHT * 2, 8, 6)  # repeated rows are legal
    for rows in (NINE, NINE[:18], [NINE[0]] * 18,
                 ["123456788"] + NINE[1:18], ["012345678"] + NINE[1:18]):
        try:
            check(rows)
        except ValueError:
            continue
        raise AssertionError("accepted invalid table")
    print("Both published eight-label examples and the nine-label example pass; negative controls rejected.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("rows", nargs="*", help="18 nine-digit rows, each in reading order")
    args = parser.parse_args()
    if args.test and not args.rows:
        test()
    else:
        try:
            check(args.rows)
        except ValueError as exc:
            parser.error(str(exc))
        print("All 504 ordered triples occur exactly three times. Lean witness:")
        print("[" + ",\n ".join("[" + ", ".join(r) + "]" for r in args.rows) + "]")
