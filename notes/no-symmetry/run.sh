#!/bin/bash
# run.sh NAME SECONDS n lam cycles rev [flags]: encode, solve with CaDiCaL under a time limit, decode and check by direct count.
cd "$(dirname "$(readlink -f "$0")")" || exit 9
mkdir -p cnf
name=$1; secs=$2; n=$3; lam=$4; cyc=$5; rev=$6; shift 6
python3 enc.py "$n" "$lam" "$cyc" "$rev" "cnf/$name.cnf" "$@" > "cnf/$name.enc.txt" || { cat "cnf/$name.enc.txt"; exit 3; }
cat "cnf/$name.enc.txt"
/usr/bin/time -f "solver wall %e s, max %M KiB" "${CADICAL:-cadical}" ${CADICAL_OPTS:--q} -t "$secs" "cnf/$name.cnf" > "cnf/$name.out" 2> "cnf/$name.time"
tail -1 "cnf/$name.time"
python3 dec.py "cnf/$name.cnf" "cnf/$name.out"; echo "decode rc=$? ($name)"
