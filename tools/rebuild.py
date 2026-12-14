"""Delete two old labels, then test for three new ones using compatible profiles."""
from itertools import combinations
from extend import extensions, EIGHT, OTHER


def project(rows, label, anchors="123456"):
    return tuple(sum(1 << i for i, row in enumerate(rows) if row.index(a) < row.index(label))
                 for a in anchors)


def complete(one, second, third):
    # Each triangle is unordered: by renaming we may add the labels in this order.
    anchors = "123456"[:len(one[0]) - 1]
    for two in extensions(one)[1]:
        if project(two, str(len(two[0])), anchors) != second:
            continue
        for three in extensions(two)[1]:
            if project(three, str(len(three[0])), anchors) == third:
                return three
    return None


def screen(rows):
    # A compatible pair has 6 common rows before both for every anchor a:
    # the orders aXY and aYX each occur exactly three times.
    tables = list(extensions(rows)[1])
    options = [project(table, "7") for table in tables]
    earlier = []
    edges = triangles = 0
    for i, v in enumerate(options):
        adjacent = {j for j in range(i) if all((x & y).bit_count() == 6
                    for x, y in zip(v, options[j]))}
        edges += len(adjacent)
        for j in adjacent:
            for k in adjacent & earlier[j]:
                triangles += 1
                result = complete(tables[i], options[j], options[k])
                if result is not None:
                    print("Witness:", *result)
                    raise SystemExit(0)
        earlier.append(adjacent)
    if not edges:
        raise RuntimeError("the deleted pair should yield at least one edge")
    return len(options), edges, triangles


if __name__ == "__main__":
    for name, table in (("Na–Jedwab–Li", EIGHT), ("Gentle–Wanless", OTHER)):
        # Positive control: five fixed labels and three profiles known to coexist.
        six = ["".join(a for a in row if a <= "6") for row in table]
        if complete(six, project(table, "7", "12345"), project(table, "8", "12345")) is None:
            raise RuntimeError("failed to reconstruct an eight-label table")
        totals = [0, 0, 0]
        for keep in combinations("12345678", 6):
            labels = dict(zip(keep, "123456"))
            rows = ["".join(labels[a] for a in r if a in labels) for r in table]
            counts = screen(rows)
            print(name, "".join(keep), *counts)
            totals = [x + y for x, y in zip(totals, counts)]
        print(name, "total: options, edges, triangles:", *totals, flush=True)
        expected = [2097, 2798, 0] if table == EIGHT else [2753, 2272, 4]
        if totals != expected:
            raise RuntimeError("pilot counts changed")
    print("None of the 56 six-label restrictions extends to nine.")
