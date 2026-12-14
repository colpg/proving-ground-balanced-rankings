# Search notes: add one label or rebuild three

A candidate is small (162 digits), but prior searches are substantial.
[Gentle and Wanless, §3](https://arxiv.org/abs/2202.01960) describe, among
other attempts, searches from 51,448 and 1,992,709 classes on eight labels.
These were special collections, not a classification. Our much smaller pilot
is a test of the tools; it may overlap that work.

## An exact insertion test for a fixed table

Start with 18 balanced rows on k labels, where 3 ≤ k ≤ 8. Add X without
changing any old order. Instead of trying every insertion slot independently
in every row, [extend.py](tools/extend.py) uses a set of row numbers for each
old label a:

* A(a) is the set of rows in which a will precede X. It has size 9.
* B(a,b) is the set in which a already precedes b. It also has size 9.
* Exactly 6 rows in B(a,b) must belong to A(a), for the two orders abX and aXb.
  Try each of the 48,620 possible nine-row sets, checking this against every b.
* In each row, the old labels before X form a prefix. Thus on B(a,b),
  membership in A(b) implies membership in A(a). Enforce this in both directions
  as each label's mask is chosen.

These tests suffice. In B(a,b), 3 rows have b before X because 6 of A(b)'s
9 rows have b before a. Those 3 rows give abX. The other 3 with a before X
give aXb. The remaining 3 give Xab. Exchange a and b for the other three
orders. The prefix property determines X's slot in every row. A separate
subsequence counter checks each produced table.

Pass 18 space-separated permutations of 12345678 to `python3 tools/extend.py`.
The default demonstration removes 8 and recovers an eighth label, then tries
to add a ninth to two published examples. Neither extends as given.

## Can we move two of the old labels as well?

[rebuild.py](tools/rebuild.py) keeps six of the eight labels and renames
them 1–6. Enumerate **all** ways to add one new label. These are vertices.
For two added labels X and Y to coexist, each old a must come before both
of them in exactly six rows (aXY and aYX). Join two vertices if they meet
this test for every a. No vertex can be reused: its overlap with itself is 9.

Three new labels therefore require a triangle. For each triangle, try all
successive insertions consistent with its three profiles, including the
possible orders of new labels sharing a slot. We can name the new labels in
any fixed order. A triangle by itself does not certify that they fit.

| Original table | Six-label choices | Vertices | Edges | Triangles | Full extensions |
| --- | ---: | ---: | ---: | ---: | ---: |
| Na–Jedwab–Li, Prop. 4.6(iii) | 28 | 2,097 | 2,798 | 0 | 0 |
| Gentle–Wanless, Thm. 3.2, labels shifted by one | 28 | 2,753 | 2,272 | 4 | 0 |

These are totals across choices, **not** counts up to isomorphism. The four
triangles all come from keeping 1,2,3,4,7,8 in the second table. Positive
controls reconstruct eight-label completions from five fixed labels and
three known profiles in both examples. Runtime was about five seconds on a
local CPU. The pilot is not a machine-checked nonexistence proof.

## A different start

Every solution, restricted to labels 1,2,3, has exactly three rows for each
of the six permutations. Start there: group those rows in order, then
successively grow balanced tables, taking care to identify equivalent rows
and relabellings. Or try new six-label tables and look for compatible triangles.
The graph test is necessary, not sufficient. Don't make the two published
examples, a row-pairing rule or a symmetry hypothesis part of the target.
