#!/bin/sh
# B3e step 4: the Freerouting alternatives, one after the other. e1 = FR 2.6.0 over the partial board, e2 = FR installed (control), e3 = FR 2.6.0 from the reference + fan-out
cd "$(dirname "$0")"
K="C:/Program Files/KiCad/10.0/bin/python.exe"
J="C:/Users/julia/AppData/Local/freerouting-2.6.0/freerouting-2.6.0.jar"
REF="$(pwd -W)/kicad/ref_b3e.kicad_pcb"
SRC="$(pwd -W)/kicad/b3e/limpa.kicad_pcb"
export DRU_C=1
for t in e1 e2 e3; do
  s=$(date +%s)
  case $t in
    e1) "$K" fr_b3d.py e1 --soft --src="$SRC" --fix="$REF" --jar="$J" --passes=30 > build/alt_e1.log 2>&1 ;;
    e2) "$K" fr_b3d.py e2 --soft --src="$SRC" --fix="$REF" --passes=30 > build/alt_e2.log 2>&1 ;;
    e3) FAN_SRC="$REF" FAN_DST=fan_e python fanout_b3d.py > build/alt_fan_e.log 2>&1
        "$K" fr_b3d.py e3 --src="$(pwd -W)/kicad/b3b/fan_e.kicad_pcb" --jar="$J" --passes=40 > build/alt_e3.log 2>&1 ;;
  esac
  echo "$t codigo $? $(($(date +%s)-s)) s"
  python drc_b3b.py kicad/b3b/fr_$t.kicad_pcb build/drc_fr_$t.json
done
