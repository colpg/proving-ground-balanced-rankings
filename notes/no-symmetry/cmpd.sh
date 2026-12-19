#!/bin/bash
# cmpd.sh n lam cycles: for every K, the encoder's verdict plain and with all normalisations, in one line
cd "$(dirname "$(readlink -f "$0")")" || exit 9
n=$1; lam=$2; cyc=$3; line1=""; line2=""
for K in $(seq 0 2 $((6 * lam))); do
  a=$(./rund.sh "cmpd_${n}_${lam}_${K}_plain" 100 $n $lam "$cyc" $K 2>&1 | grep -o "BALANCED\|UNSATISFIABLE\|NOT BALANCED\|NO VERDICT\|Error" | head -1)
  if [ "$K" -ge 1 ]; then fl="--lex --fix0 --half --pairs"; else fl="--lex --half --pairs"; fi
  b=$(./rund.sh "cmpd_${n}_${lam}_${K}_norm" 100 $n $lam "$cyc" $K $fl 2>&1 | grep -o "BALANCED\|UNSATISFIABLE\|NOT BALANCED\|NO VERDICT\|Error" | head -1)
  [ "$a" = "BALANCED" ] && line1="$line1 $K"; [ "$b" = "BALANCED" ] && line2="$line2 $K"
  [ "$a" = "BALANCED" ] || [ "$a" = "UNSATISFIABLE" ] || echo "K=$K plain: $a"; [ "$b" = "BALANCED" ] || [ "$b" = "UNSATISFIABLE" ] || echo "K=$K normalised: $b"
done
echo "n=$n lam=$lam $cyc then reverse | encoder plain: K with an array =$line1 | with normalisations: K with an array =$line2"
