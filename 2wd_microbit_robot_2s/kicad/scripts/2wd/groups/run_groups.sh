# run_groups.sh in.kicad_pcb out.kicad_pcb schematic workdir : annotation check, update from the schematic, place, route, ground (KPY = python with pcbnew)
S=$(cd "$(dirname "$0")"; pwd); KPY=${KPY:-/opt/kpy}; T=$4; mkdir -p $T; q(){ "$@" 2>&1 | grep -v 'memory leak'; }
g++ -O3 -march=native -o $T/router $S/router.cpp
kicad-cli sch export netlist -o $T/n.net $3 >/dev/null; q $KPY $S/../update_pcb.py $1 $T/n.net $T/u.kicad_pcb
q $KPY $S/place_groups.py $T/u.kicad_pcb $T/a.kicad_pcb; q $KPY $S/rio.py dump $T/a.kicad_pcb $T/a.txt; $T/router $T/a.txt $T/b.txt 100
q $KPY $S/rio.py load $T/a.kicad_pcb $T/b.txt $T/b.kicad_pcb; cp $T/b.kicad_pcb $2
