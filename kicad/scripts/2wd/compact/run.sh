# run.sh grouped.kicad_pcb out.kicad_pcb workdir : pack, route, ground and label the 2WD 1S board (KPY = python with KiCad 9's pcbnew)
# grouped.kicad_pcb is the full-size board of the main branch, commit 7dda3ab
S=$(cd "$(dirname "$0")"; pwd); KPY=${KPY:-/opt/kpy}; T=$3; mkdir -p $T; q(){ "$@" 2>&1 | grep -vE 'memory leak|assert|image handler'; }
g++ -O3 -march=native -o $T/router $S/router.cpp
q $KPY $S/compact_place.py $1 $S/power.json $T/p.kicad_pcb
q $KPY $S/rio.py dump $T/p.kicad_pcb $T/p.txt; $T/router $T/p.txt $T/p.out 200; q $KPY $S/rio.py load $T/p.kicad_pcb $T/p.out $T/r.kicad_pcb
q $KPY $S/polish.py $T/r.kicad_pcb $T/q.kicad_pcb
for i in 1 2; do  # ground vias, then route the ground pads that the pours cannot reach
  q $KPY $S/gnd.py $T/q.kicad_pcb $T/g.kicad_pcb $T/glue.txt; q $KPY $S/rio.py dump $T/g.kicad_pcb $T/g.txt; cat $T/glue.txt >> $T/g.txt
  $T/router $T/g.txt $T/g.out 60; q $KPY $S/rio.py load $T/g.kicad_pcb $T/g.out $T/q.kicad_pcb
done
q $KPY $S/last_gnd.py $T/q.kicad_pcb $T/v.kicad_pcb; q $KPY $S/conlbl.py $T/v.kicad_pcb $T/w.kicad_pcb; q $KPY $S/labels_1s.py $T/w.kicad_pcb $2
