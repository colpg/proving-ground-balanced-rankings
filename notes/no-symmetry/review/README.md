# The review, and its tests

Before this note went out, a second AI agent was started with one task: find errors in the reduction, the two hand proofs,
the normalisations, the encodings and the case lists. It is the same model as the author, with none of the author's working
context, so it is a second run and not a second kind of reader. It wrote the programs in this directory itself. Nothing in
them imports the encoders; they call the encoders only to get a formula to test.

Its verdict: no error that touches the claim, and six faults in the write-up (a wrong count of formulas, evidence for the
normalisations of case D stated more strongly than it was, two flags missing from the table, "K self-mapped rows" meaning
"at least K", a loose sentence about cosets, slips in docstrings). All six are corrected in the files beside this one. It
also remarked that a few formulas carry tautologies or a repeated literal; those are harmless and the formulas stay as they
were, byte for byte.

## The test that mattered: no class lost

For a small number of labels, every table with the symmetry is listed by a separate exhaustive search. The tables are split
into classes under the renamings the argument uses (the normaliser of the group of s for `enc.py`, the centraliser of s for
`encd.py`). Then: every class must hold a table in the normal form the note describes, and the models of the formula must be
exactly those normal forms (each one accepted, and the formula with all of them forbidden is unsatisfiable).

| Encoder | Labels, multiplicity, symmetry | Tables | Classes | Classes with no normal form |
| --- | --- | ---: | ---: | ---: |
| `enc.py` | 4, 1, (12)(34) | 4 | 1 | 0 |
| `enc.py` | 4, 2, (12)(34) | 22 | 9 | 0 |
| `enc.py` | 4, 2, (123) | 4 | 2 | 0 |
| `enc.py` | 5, 2, (12)(34) | 432 | 124 | 0 |
| `enc.py` | 5, 3, (12)(34) | 13,456 | 3,364 | 0 |
| `enc.py` | 6, 2, (123)(456) | 294 | 44 | 0 |
| `enc.py` | 6, 3, (123)(456) | 13,560 | 1,178 | 0 |
| `enc.py` | 6, 2, (12)(34)(56) | 7,928 | 383 | 0 |
| `encd.py`, every K | 4, 1, (12)(34) with reversal | 8 | 2 | 0 |
| `encd.py`, every K | 4, 2, (12)(34) with reversal | 60 | 15 | 0 |
| `encd.py`, every K | 4, 3, (12)(34) with reversal | 256 | 46 | 0 |
| `encd.py`, every K | 5, 2, (12)(34) with reversal | 120 | 18 | 0 |
| `encd.py`, every K | 5, 3, (12)(34) with reversal | 7,576 | 981 | 0 |
| `encd.py`, every K | 6, 2, (12)(34)(56) with reversal | 3,144 | 80 | 0 |

The figures are the reviewing agent's. After the paths were changed the author reran, from this directory, `enc.py` at
(4, 2) and (5, 2), `encd.py` at (4, 2), the first lines of `encd.py` at (5, 2), and `t3.py`, and got the same numbers.

At nine labels no table is known, so the same question is asked of the rows alone (`t3.py`): the 36 renamings (A1) and 48
renamings (B) that the argument uses on base row 0 cut the 40,320 rows beginning with 1 into orbits, and every orbit holds
exactly one of the 1,120 (A1) or 840 (B) rows the normal form allows. For D the 384 renamings that commute with s carry
1 3 5 7 9 8 6 4 2 to each of the 384 self-mapped rows exactly once. The three case lists equal lists derived here.

## The programs

| File | What it checks |
| --- | --- |
| `t1.py n lam "cycles" [L]` | `enc.py --rep --p0 --lex --pairs`: the class test above, and the `--prefix` cases of length L |
| `t2.py n lam "cycles"` | `encd.py --lex --fix0 --half --pairs` for every K: the class test, and the `--row1` cases |
| `t3.py` | nine labels, no tables: orbits of the renamings on rows, and the three case lists |
| `t4.py` | nine labels: every clause on one row's pair variables is read back; the rows it allows are the rows described |
| `t5.py` | counts of tables, plain and closed under reversal, on four and five labels (the facts the hand proofs lean on) |
| `t6.py` | counts by K of tables closed under renaming with reversal, no solver (needs numpy) |
| `t7.py`, `t8.py` | sampled versions of the class test where full listing is too large (seven labels and above) |
| `t9.py`, `t11.py` | counts of tables closed under a renaming, with or without reversal, no solver |

One more test (the counting clauses at nine labels against a direct count on 40 changed inputs) is not here: it carried two
tables whose origin the author did not trace.

## Two things it found that the note's formulas do not use

Both by its own search without a solver. The author reran both from this directory and got the same counts
(`t9.py 6 3 "(123)"`: no table; `t6.py 5 3 "(12)(34)" 0`: 2,776 tables with 2 self-mapped rows and 4,800 with 4).

* No table of six labels in eighteen rows is closed under the renaming (123) with three labels fixed. A table on nine labels
  restricted to 1, 2, 3, 7, 8, 9 is such a table, so this excludes A2 and A3.
* Every table of five labels in eighteen rows closed under (12)(34) with reversal has exactly 2 or 4 self-mapped rows (7,576
  tables). Restricting from nine labels to 1, 2, 3, 4, 9 keeps self-mapped rows self-mapped, so K is at most 4 in case D.

## Not checked by the review

CaDiCaL and `drat-trim` themselves; a satisfiable control at nine labels for the fully normalised formulas of B and of D with
K at least 1 (no verdict in 20 seconds at multiplicity 4); the papers cited.

## Running

    CADICAL=cadical python3 t1.py 5 2 "(12)(34)"
    CADICAL=cadical python3 t2.py 5 2 "(12)(34)"
    python3 t3.py

`ENCODERS` (default: the directory above) and `SCRATCH` (default: a new temporary directory) can be set.
