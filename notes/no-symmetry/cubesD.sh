#!/bin/bash
# cubesD.sh SECONDS PARALLEL: the sub-case with 4 self-mapped rows, split by how self-mapped row 1 begins; one line per case in sum_D4.txt
cd "$(dirname "$(readlink -f "$0")")" || exit 9
secs=$1; par=$2; : > sum_D4.txt; export secs
xargs -a cases_D4.txt -P "$par" -I{} bash -c 'name="c2_D4_$(echo {} | tr -d ,)"; out=$(nice -n 10 ./rund.sh "$name" "$secs" 9 3 "(12)(34)(56)(78)" 4 --lex --fix0 --half --pairs "--row1={}" 2>&1 | grep -E "solver wall|SATIS|NO VERD|decode|BALANCED" | tr "\n" " "); echo "{} | $out" >> sum_D4.txt'
echo "done $(date -u +%T)" >> sum_D4.txt
