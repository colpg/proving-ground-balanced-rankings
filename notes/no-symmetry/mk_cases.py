"""mk_cases.py: gather every formula of the nine-label argument with its flags, hash, proof size and the checker's verdict into
CASES.txt, and print the results table for the notes. Refuses (exit 1) unless every formula is listed once, was
refuted, and has a VERIFIED proof. Reads only files the runs wrote.
  mk_cases.py --regen   write every formula again from its recipe and compare it, byte for byte, with the stored one in cnf/
  mk_cases.py --write   for a replay from a fresh copy: write every formula from its recipe into cnf/ and compare its SHA-256
                        with the one in CASES.txt (then ./prove.sh NAME solves and checks one of them)"""
import sys, re, hashlib, os
CASES = "CASES.txt" if os.path.exists("CASES.txt") else "../notes/CASES.txt"
proved = {}
for f in ("proved_1.txt", "proved_2.txt", "proved_3.txt"):
    if not os.path.exists(f): continue
    for l in open(f):
        p = [t.strip() for t in l.split("|")]
        if len(p) >= 6: proved[p[0]] = p
def cases(path): return [l.strip() for l in open(path) if l.strip()]
fam = []   # (case label, how it is closed, names, flags as run)
fam.append(("C: reversal alone", "by hand (parity); also 1 formula", ["n9_C"], 'run.sh .. 9 3 "id" 1 --fix-first --orient --lex'))
fam.append(("A3: s = (123)", "by hand (strike out 1, 2, 3); also 1 formula", ["n9_A3"], 'run.sh .. 9 3 "(123)" 0 --lex'))
fam.append(("A2: s = (123)(456)", "1 formula", ["n9_A2"], 'run.sh .. 9 3 "(123)(456)" 0 --lex'))
fam.append(("A1: s = (123)(456)(789)", "%d formulas, one per beginning of base row 0", ["c3_A1_" + c.replace(",", "") for c in cases("cases_A1.txt")], 'run.sh .. 9 3 "(123)(456)(789)" 0 --lex --pairs --rep --p0 --prefix=CASE'))
fam.append(("B: s = (12)(34)(56)(78)", "%d formulas, one per beginning of base row 0", ["c3_B_" + c.replace(",", "") for c in cases("cases_B.txt")], 'run.sh .. 9 3 "(12)(34)(56)(78)" 0 --lex --pairs --rep --p0 --prefix=CASE'))
fam.append(("D: s = (12)(34)(56)(78) with reversal, K other than 4", "%d formulas, K = 0, 2, 6, 8, .., 18", ["n9_D_%d" % k for k in (0, 2, 6, 8, 10, 12, 14, 16, 18)], 'rund.sh .. 9 3 "(12)(34)(56)(78)" K --lex [--fix0] --half --pairs'))
fam.append(("D with K = 4", "%d formulas, one per beginning of self-mapped row 1", ["c2_D4_" + c.replace(",", "") for c in cases("cases_D4.txt")], 'rund.sh .. 9 3 "(12)(34)(56)(78)" 4 --lex --fix0 --half --pairs --row1=CASE'))
def argv_for(nm):
    """the exact encoder call that made cnf/NAME.cnf (checked with --regen: the formula is written again and compared)"""
    if nm == "n9_C": return ["enc.py", "9", "3", "id", "1", "OUT", "--fix-first", "--orient", "--lex"]
    if nm == "n9_A3": return ["enc.py", "9", "3", "(123)", "0", "OUT", "--lex"]
    if nm == "n9_A2": return ["enc.py", "9", "3", "(123)(456)", "0", "OUT", "--lex"]
    kind, tail = nm.rsplit("_", 1)
    if kind in ("c3_A1", "c3_B"):
        cyc = "(123)(456)(789)" if kind == "c3_A1" else "(12)(34)(56)(78)"
        return ["enc.py", "9", "3", cyc, "0", "OUT", "--lex", "--pairs", "--rep", "--p0", "--prefix=" + ",".join(tail)]
    if kind == "n9_D":
        return ["encd.py", "9", "3", "(12)(34)(56)(78)", tail, "OUT", "--lex"] + (["--fix0"] if int(tail) >= 1 else []) + ["--half", "--pairs"]
    if kind == "c2_D4":
        return ["encd.py", "9", "3", "(12)(34)(56)(78)", "4", "OUT", "--lex", "--fix0", "--half", "--pairs", "--row1=" + ",".join(tail)]
    raise SystemExit("no recipe for " + nm)
if "--write" in sys.argv:
    import subprocess
    os.makedirs("cnf", exist_ok=True); n = 0
    want = dict(re.findall(r"^(\S+) +refuted .* sha256 ([0-9a-f]{64})$", open(CASES).read(), re.M))
    for _, _, names, _ in fam:
        for nm in names:
            out = "cnf/%s.cnf" % nm
            subprocess.run([sys.executable] + [out if t == "OUT" else t for t in argv_for(nm)], check=True, stdout=subprocess.DEVNULL)
            if want.get(nm) != hashlib.sha256(open(out, "rb").read()).hexdigest(): print("HASH DIFFERS from CASES.txt:", nm); sys.exit(1)
            n += 1
    print("wrote %d formulas into cnf/: every SHA-256 equals the one in CASES.txt" % n); sys.exit(0)
if "--regen" in sys.argv:
    import subprocess, tempfile
    tmp = os.path.join(tempfile.mkdtemp(), "t.cnf"); n = 0
    for _, _, names, _ in fam:
        for nm in names:
            av = [tmp if t == "OUT" else t for t in argv_for(nm)]
            subprocess.run([sys.executable] + av, check=True, stdout=subprocess.DEVNULL)
            if open(tmp, "rb").read() != open("cnf/%s.cnf" % nm, "rb").read(): print("DIFFERS from its recipe:", nm); sys.exit(1)
            n += 1
    print("regenerated %d formulas from their recipes with the encoders as they are now: every one is byte for byte the stored formula" % n)
out = []; table = ["| Case | Closed by | Formulas | Proof bytes in all | Longest check |", "| --- | --- | ---: | ---: | ---: |"]; total = 0; bad = []
for label, how, names, flags in fam:
    assert len(set(names)) == len(names)
    out.append("## %s\n# as run: %s" % (label, flags)); size = 0; longest = 0.0
    for nm in names:
        p = proved.get(nm)
        if not p or p[1] != "solver rc=20" or p[3] != "s VERIFIED": bad.append(nm); continue
        sha = hashlib.sha256(open("cnf/%s.cnf" % nm, "rb").read()).hexdigest()
        if not p[5].endswith(sha): bad.append(nm + " (the formula changed after its proof)"); continue
        b = int(re.search(r"proof (\d+) bytes", p[2]).group(1)); s = float(p[4].split()[0]); size += b; longest = max(longest, s)
        enc = open("cnf/%s.enc.txt" % nm).read().strip().split("|")[-1].strip()
        out.append("%-14s  %s" % (nm, " ".join(argv_for(nm)).replace(" OUT", " cnf/%s.cnf" % nm)))
        out.append("%-14s refuted  proof %11d bytes  drat-trim VERIFIED in %8.1f s  %s  sha256 %s" % (nm, b, s, enc, sha))
    table.append("| %s | %s | %d | %s | %.1f s |" % (label, (how % len(names)) if "%d" in how else how, len(names), format(size, ","), longest)); total += len(names)
if bad:
    print("NOT COMPLETE: %d formulas without a verified refutation: %s" % (len(bad), " ".join(bad[:12]))); sys.exit(1)
open(CASES, "w").write("\n".join(out) + "\n")
table.append("| **All** | | **%d** | | |" % total)
print("\n".join(table)); print("TOTAL", total)
