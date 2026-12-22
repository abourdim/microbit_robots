# run_gnd.sh board.kicad_pcb workdir : ground vias, then route the pads the pour cannot reach (repeat until none is left)
S=$(cd "$(dirname "$0")"; pwd); KPY=${KPY:-/opt/kpy}; T=$2; q(){ "$@" 2>&1 | grep -v 'memory leak'; }
q $KPY $S/gnd.py $1 $T/c.kicad_pcb $T/glue.txt; q $KPY $S/rio.py dump $T/c.kicad_pcb $T/c.txt; cat $T/glue.txt >> $T/c.txt
LOG=1 $T/router $T/c.txt $T/d.txt 60 | tail -12; q $KPY $S/rio.py load $T/c.kicad_pcb $T/d.txt $1
