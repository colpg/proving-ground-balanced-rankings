#!/bin/bash
# cubes3.sh TAG "cycles" LENGTH SECONDS PARALLEL: every case of how base row 0 begins, each solved on its own; one line per case in sum_TAG.txt
cd "$(dirname "$(readlink -f "$0")")" || exit 9
tag=$1; cyc=$2; len=$3; secs=$4; par=$5
python3 cubes2.py 9 "$cyc" "$len" 2>/dev/null > "cases_$tag.txt"
: > "sum_$tag.txt"
export tag cyc secs
xargs -a "cases_$tag.txt" -P "$par" -I{} bash -c 'name="c3_${tag}_$(echo {} | tr -d ,)"; out=$(nice -n 10 ./run.sh "$name" "$secs" 9 3 "$cyc" 0 --lex --pairs --rep --p0 "--prefix={}" 2>&1 | grep -E "solver wall|SATIS|NO VERD|decode|BALANCED" | tr "\n" " "); echo "{} | $out" >> "sum_$tag.txt"'
echo "done $(date -u +%T)" >> "sum_$tag.txt"
