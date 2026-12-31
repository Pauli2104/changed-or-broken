# q regressed scenarios, scenarios rerun, runs for each, repetitions
for a in "security 2 4 6 60" "security 1 4 6 60" "security 3 4 6 60" "security 2 2 12 60" "security 2 6 4 60"; do set -- $a; py -X utf8 rq4_allocation.py $a > results/rq4_$1_q$2_top$3.txt & done; wait
for a in "coding 15 50 5 100" "coding 8 50 5 100" "coding 8 25 10 100"; do set -- $a; py -X utf8 rq4_allocation.py $a > results/rq4_$1_q$2_top$3.txt & done; wait
