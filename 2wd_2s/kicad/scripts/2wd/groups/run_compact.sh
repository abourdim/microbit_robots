# run_compact.sh grouped.kicad_pcb out.kicad_pcb workdir : compact placement, then route the front again; follow with run_gnd.sh and tidy.py
S=$(cd "$(dirname "$0")"; pwd); KPY=${KPY:-/opt/kpy}; T=$3; mkdir -p $T; q(){ "$@" 2>&1 | grep -v 'memory leak'; }
g++ -O3 -march=native -o $T/router $S/router.cpp
q $KPY $S/compact.py $1 $T/a.kicad_pcb; q $KPY $S/rio.py dump $T/a.kicad_pcb $T/a.txt; LOG=1 $T/router $T/a.txt $T/b.txt 100 | tail -15
q $KPY $S/rio.py load $T/a.kicad_pcb $T/b.txt $2
