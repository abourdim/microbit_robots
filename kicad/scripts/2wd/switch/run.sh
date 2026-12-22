# run.sh board.kicad_pcb project_dir out.kicad_pcb workdir : slide switch instead of the power button, from the compact board of f70b3d3
# first, once: python3 schsw.py <1S schematic of f70b3d3> <2WD 2S schematic, for the switch symbol> swids.json
S=$(cd "$(dirname "$0")"; pwd); C=$S/../compact; KPY=${KPY:-/opt/kpy}; T=$4; mkdir -p $T; q(){ "$@" 2>&1 | grep -vE 'memory leak|assert|image handler'; }
sch=$(ls $2/*.kicad_sch | head -1); kicad-cli sch export netlist -o $T/n.net $sch >/dev/null; g++ -O3 -march=native -o $T/router $C/router.cpp
q $KPY $S/switch_place.py $1 $sch $T/n.net $S/swids.json $T/r.kicad_pcb
for i in 1 2; do q $KPY $C/rio.py dump $T/r.kicad_pcb $T/a.txt; $T/router $T/a.txt $T/a.out 150; q $KPY $C/rio.py load $T/r.kicad_pcb $T/a.out $T/r.kicad_pcb; done
q $KPY $S/polish_switch.py $T/r.kicad_pcb $T/q.kicad_pcb
for i in 1 2; do
  q $KPY $C/gnd.py $T/q.kicad_pcb $T/g.kicad_pcb $T/glue.txt; q $KPY $C/rio.py dump $T/g.kicad_pcb $T/g.txt; cat $T/glue.txt >> $T/g.txt
  $T/router $T/g.txt $T/g.out 60; q $KPY $C/rio.py load $T/g.kicad_pcb $T/g.out $T/q.kicad_pcb
done
q $KPY $C/last_gnd.py $T/q.kicad_pcb $3
