#!/bin/bash
# prove.sh NAME: solve cnf/NAME.cnf again with CaDiCaL writing a DRAT proof, then check the proof with drat-trim.
# One line to stdout: NAME | solver exit | proof bytes | checker verdict | checker seconds. The proof file is removed after a VERIFIED verdict
# unless KEEP=1 (the CNF and the solver's version reproduce it).
cd "$(dirname "$(readlink -f "$0")")" || exit 9
name=$1; mkdir -p proofs
CAD="${CADICAL:-cadical}"
nice -n 10 "$CAD" -q "cnf/$name.cnf" "proofs/$name.drat" > /dev/null; rc=$?
if [ "$rc" != 20 ]; then echo "$name | solver rc=$rc | no proof to check"; exit 1; fi
bytes=$(stat -c %s "proofs/$name.drat")
out=$(nice -n 10 "${DRAT_TRIM:-drat-trim}" "cnf/$name.cnf" "proofs/$name.drat" -t 40000 2>&1)
verdict=$(echo "$out" | tr "\r" "\n" | grep -E "^s " | head -1); secs=$(echo "$out" | grep "verification time" | grep -o "[0-9.]* seconds")
sha=$(sha256sum "cnf/$name.cnf" | cut -c1-64)
echo "$name | solver rc=$rc | proof $bytes bytes | $verdict | $secs | cnf sha256 $sha"
if [ "$verdict" = "s VERIFIED" ] && [ -z "$KEEP" ]; then rm -f "proofs/$name.drat"; fi
