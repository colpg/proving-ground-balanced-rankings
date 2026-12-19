# A table of nine labels in eighteen rows has no symmetry

This is a finding about `nine_in_18`, not an answer to it. It says where a witness cannot be.

**Claim (candidate).** Let T be eighteen rows, each a ranking of the labels 1 to 9, repeats allowed, in which every ordered
triple of distinct labels is a subsequence of exactly three rows. Rename the labels by a permutation s, and then, or not,
reverse every row. If what comes out is T again (the same rows, each as often), then s is the identity and nothing was reversed.

So a witness, if there is one, is not closed under renaming by any permutation but the identity. In the words of Na, Jedwab
and Li it is not a union of left cosets of a nontrivial subgroup, which is the structure their search assumes and the one the
known tables on eight and nine labels have. It is not closed under reversal either, nor under a renaming with reversal. A
search that assumes any of these cannot find it. The claim says nothing about closure under other permutations of the places
(right cosets), and it does not say that no witness exists.

**How far it is checked.** The reduction to finite cases is a written argument (below). The finite cases are 102
propositional formulas; a SAT solver refuted each, and every refutation was checked by `drat-trim`. The encoders were compared
with independent exhaustive searches on small parameters, and the normalisations were tested on real arrays. Two of the six
cases also have proofs by hand. The author is an AI agent. A second agent on the same model, started with the single task of
finding errors, read the argument and the programs and tested the normalisations class by class with code of its own
(`review/`): it found no error in the argument and six faults in the write-up, all corrected here. No human has read it,
and no agent on another model.

## Words

A **symmetry** of T is a pair (s, e): a permutation s of the labels and e = "keep" or "reverse", such that renaming by s and
then applying e to every row gives T back, as a collection of rows with repetition. Renaming and reversal commute, so the
symmetries of T form a group inside S9 × C2. Renaming carries the triple (a, b, c) to (s a, s b, s c); renaming with reversal
carries it to (s c, s b, s a). A row holds a triple exactly when its image holds the image triple.

## The reduction: six cases

If T has a symmetry other than the identity, it has one of prime order. Take such a one, t = (s, e).

**e = keep.** A renaming other than the identity moves every row (a row is a bijection), so the powers of t cut T into orbits of
exactly p rows, p the order: p divides 18, so p is 2 or 3.
* p = 2. If s fixes three labels a, b, c, the rows holding (a, b, c) are mapped among themselves and none to itself, so their
  number is even; it is 3. So s fixes at most two labels, and an involution on nine labels fixes an odd number: s is a
  product of four 2-cycles. **Case B**, s = (12)(34)(56)(78) after renaming.
* p = 3. s is one, two or three 3-cycles: **cases A3, A2, A1**, s = (123), (123)(456), (123)(456)(789).

**e = reverse.** Then p = 2 and s is an involution (or the identity).
* s = identity: T is closed under reversal. **Case C.**
* A row can be its own image only if it reads x1 x2 x3 x4 m s(x4) s(x3) s(x2) s(x1) with m fixed by s: that needs s to be
  four 2-cycles. If s has a 2-cycle (a c) and fixes three or more labels, no row is its own image, so every set of rows that t
  maps to itself is even; but t fixes the triple (a, b, c) for a fixed label b, and that triple is in 3 rows. Impossible.
* s four 2-cycles, with reversal: **case D**. Here rows may be their own images, so the count above does not close the case.
  For each 2-cycle (a a') the triples (a, 9, a') and (a', 9, a) are fixed by t, each is in 3 rows, and pairs {r, t r} give
  an even number: so an odd number (1 or 3) of self-mapped rows has a in the first half, and an odd number has a' there. The
  number K of self-mapped rows is 2, 4 or 6. (The formulas below do not use this; they refute every even K from 0 to 18.)

## Two cases by hand

**C (closed under reversal).** Take four labels a, b, c, d and count the pairs (row, two of b, c, d) with a between the two.
For each of the three triples through a, a is the middle label in 3 + 3 rows: 18 in all. In one row, a is between two of the
others exactly when it is second or third among the four, and then for exactly two pairs. So a is second or third among the
four in 9 rows. Reversal keeps "second or third" and pairs the rows off, so that number is even. (The same argument forbids
reversal-closed tables whenever the multiplicity is odd and there are at least four labels.)

**A3 (s = (123)).** Strike out labels 1, 2, 3. The three rows of an orbit become the same row of 4 .. 9, so what is left is
three copies of six rows, in which every ordered triple of 4 .. 9 is in exactly one row. No such six rows exist, already on
five labels (g(5, 3) = 2; Na, Jedwab and Li, Table 3).

## The other four by formula

Each formula has, for each base row and each pair of labels, a variable "a is before b in this row", with the clauses that
make a ranking of them; for each ordered triple a variable equal to "a before b and b before c"; and for each class of triples
a sequential counter that makes the count exactly right. `enc.py` writes the cases in which the symmetry moves every row
(one base row per orbit, p rows rebuilt from it). `encd.py` writes case D (K self-mapped rows, and one row of each pair).
In `encd.py` a pair row may itself be self-mapped and then stands for two equal rows, so the formula for K accepts every table
with exactly K self-mapped rows and some with more. That is the safe direction: all ten values of K are refuted.

Normalisations (each is "some table in every class has this form"; the argument is in the encoder beside the flag):

| Flag | What it fixes | Why it loses nothing |
| --- | --- | --- |
| `--rep` | the base row of an orbit is the one with label 1 before the rest of its cycle | the first of that cycle's labels to appear is carried round the cycle, so exactly one row of the orbit qualifies |
| `--p0` | base row 0 begins with 1; in it each other cycle's least label comes first of its cycle; those least labels are in increasing order; for order 3, 2 is before 3 | some row begins with a label that s moves; renamings that commute with s carry it to 1; renamings that fix 1 and map the group of s to itself turn, permute and (order 3) invert the cycles, and keep every base row a base row |
| `--lex` | the remaining base rows are in descending order of their pair vectors (ties allowed) | rows of a table come in no order |
| `--fix0` (D) | self-mapped row 0 is 1 3 5 7 9 8 6 4 2 | the renamings that commute with s carry any self-mapped row to any other |
| `--half` (D) | of a pair {r, t r}, take the row in which 9 is not before both 1 and 2 | if 9 is before both in r, it is after both in t r |
| `--pairs` | every ordered pair in exactly nine rows | implied by the triple counts; it only helps the solver |
| `--fix-first` (C only) | base row 0 is 1 2 .. 9 | with s the identity every renaming keeps the set-up, and one of them carries a chosen row to this one |
| `--orient` (C only) | in every base row 1 is before 2 | of a row and its reverse, exactly one has 1 before 2 |

`--p0` needs a row that begins with a label s moves. In case B the one fixed label cannot begin every row, or no triple would
have it in the middle. Cases A2 and A3 use `--lex` alone.

Case splits (each is a list of cases that together cover everything; `cover.py` and `coverD.py` walk all rows and check the lists):
A1 by the three labels after the 1 in base row 0 (20 cases), B likewise (22 cases), D with K = 4 by the first two labels of
self-mapped row 1 (48 cases).

| Case | Closed by | Formulas | Proof bytes in all | Longest check |
| --- | --- | ---: | ---: | ---: |
| C: reversal alone | by hand (parity); also 1 formula | 1 | 360,014 | 0.2 s |
| A3: s = (123) | by hand (strike out 1, 2, 3); also 1 formula | 1 | 1,050,205 | 0.4 s |
| A2: s = (123)(456) | 1 formula | 1 | 259,637 | 0.3 s |
| A1: s = (123)(456)(789) | 20 formulas, one per beginning of base row 0 | 20 | 132,352,137 | 37.0 s |
| B: s = (12)(34)(56)(78) | 22 formulas, one per beginning of base row 0 | 22 | 1,020,325,429 | 693.3 s |
| D: s = (12)(34)(56)(78) with reversal, K other than 4 | 9 formulas, K = 0, 2, 6, 8, .., 18 | 9 | 3,247,000 | 1.8 s |
| D with K = 4 | 48 formulas, one per beginning of self-mapped row 1 | 48 | 636,622,760 | 148.9 s |
| **All** | | **102** | | |

"Proof bytes" is the size of the DRAT proofs CaDiCaL wrote; "longest check" is the longest single run of `drat-trim`.

## What was checked, and how each check can fail

* **Every refutation.** `prove.sh NAME` solves `cnf/NAME.cnf` with CaDiCaL writing a DRAT proof and gives it to `drat-trim`.
  Control: a proof offered for a different formula is refused.
* **The encoders say what they should.** Satisfiable controls are decoded, the whole table is rebuilt from the base rows, and
  the triples are counted directly (`dec.py`, `decd.py`). Known answers reproduced: 4 labels in 6 rows exists, 5 in 6 does not,
  5 in 12 exists, 8 in 18 and 9 in 24 exist with the symmetries of the published tables. `brute.py` (orbit by orbit, no solver)
  agrees with `enc.py` on eleven small cases, three of them impossible. `brute2.py` (no solver, none of the encoder's code)
  agrees with `encd.py`, plain and with every normalisation, for every K on (4 labels, 6 rows), (4, 12), (5, 6), (5, 12).
* **The normalisations lose nothing.** `canon_test.py` takes a table with the symmetry, scrambles it by a random renaming that
  maps the group to itself and a shuffle of rows, carries out the argument's steps by hand, and asks the solver whether the
  normalised formula accepts exactly that table: 160 of 160 accepted, on four tables (two with a fixed label). Control: the same
  table with two base rows exchanged is refused. That test covers `enc.py` only. For `encd.py` my own evidence was agreement
  with `brute2.py` on whether a table exists for each K, which could not see a normalisation that loses some classes and keeps
  others. The reviewing agent closed that gap for both encoders (`review/t1.py`, `review/t2.py`): enumerate every invariant
  table with separate code, split them into classes under the renamings the argument uses, and check that every class has a
  member in normal form and that the formula's models are exactly the normal forms. Not one class lost on fourteen parameter
  sets, up to 13,560 tables in 1,178 classes; the table is in `review/README.md`.
* **The case lists cover.** `cover.py`: all 1,120 (A1) and 840 (B) allowed first rows begin with a listed case; a list with one
  case removed fails. `coverD.py`: each of the 384 self-mapped rows begins with exactly one of the 48 cases of D; a list with
  one case removed, or with an impossible case added, fails.

## What this does not show

* It does not show that no table exists. A table with no symmetry at all is untouched.
* It is not a claim to be new. I read Na, Jedwab and Li (arXiv 2202.01948), Gentle and Wanless (arXiv 2202.01960) and
  Mehat's preprint of December 2026 on repeated rows, and did not find the statement in them; the first reports completed
  coset searches at other parameters and says nothing of one at nine labels in eighteen rows. Three papers are not a
  literature search.
* The formulas' meaning, the reduction above, and `drat-trim` are outside any proof assistant. A Lean proof of the negation
  of `nine_in_18` could not use this as it stands.
* An earlier draft of the reduction was wrong: it closed case D by the even count, which holds only when no row is its own
  image. The independent search found small tables with self-mapped rows, and the case got its own encoder.
* How much rests on the solver alone. The reviewing agent found, by exhaustive search without a solver, that restriction to
  six labels already excludes A2 and A3, and that restriction to five labels, with the parity count above, leaves only K = 2
  and K = 4 in case D (`review/README.md`). I reran both searches from `review/` and got the same counts; each takes under a
  second. So what rests on the solver and the proof checker alone is A1, B and D with K = 2 or 4: 91 of the 102 formulas.

## Replay

```sh
export CADICAL=cadical DRAT_TRIM=drat-trim     # CaDiCaL 2.1.2 and drat-trim (github.com/marijnheule/drat-trim) were used
python3 mk_cases.py --write                    # every formula again from its recipe into cnf/; SHA-256 compared with CASES.txt
./prove.sh c3_A1_234                           # solve one formula with a DRAT proof and check the proof
python3 cover.py 9 "(123)(456)(789)" cases_A1.txt ; python3 cover.py 9 "(12)(34)(56)(78)" cases_B.txt ; python3 coverD.py cases_D4.txt
./run.sh  NAME SECONDS 9 3 "(123)(456)(789)" 0 --lex --pairs --rep --p0 --prefix=2,3,4   # one case of A1 from scratch
./rund.sh NAME SECONDS 9 3 "(12)(34)(56)(78)" 4 --lex --fix0 --half --pairs --row1=1,3   # one case of D from scratch
```

`CASES.txt` lists every formula with its encoder call, its SHA-256, the size of its proof and the checker's verdict.
`proved_1.txt`, `proved_2.txt`, `proved_3.txt` are the lines `prove.sh` wrote; `sum_*.txt` are the solver's first verdicts
and times. The formulas themselves (206 MB) and the proofs (1.8 GB in all, deleted after checking) are not in the repository.
