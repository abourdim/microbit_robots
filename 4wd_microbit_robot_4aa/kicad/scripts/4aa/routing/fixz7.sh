python3 -u rip4.py e_m.kicad_pcb e_n.kicad_pcb 118.5,142.5,126,150 2>&1 | grep ripped
F=e_n.kicad_pcb
python3 -u copynet.py $F $F b_g.kicad_pcb /XSHUT_C | grep added
R(){ echo "== $1"; SPAN=1 EC=0.42 G=$2 TW=$3 CLR=0.2 NMAX=40000000 timeout 1200 python3 lroute.py $F $F "$1" ${4:-12} 2>&1 | grep -v "leak\|Debug\|explored\|^iter\|routed"; }
for n in $(cat rip4_nets.txt); do [ "$n" = "/XSHUT_C" ] && continue; case $n in /BAT*|VSYS) R $n 0.1 0.5 12;; +3V3) R $n 0.05 0.3 12;; *) R "$n" 0.05 0.2 15;; esac; done
G=0.05 TW=0.2 CLR=0.2 timeout 900 python3 lroute.py $F $F GND 10 2>&1 | grep -v "leak\|explored\|Debug\|^iter\|routed"
python3 cleanup.py $F $F 2>&1 | grep -v "leak\|Debug"
cp $F 4wd_microbit_robot_4aa.kicad_pcb
kicad-cli pcb drc --schematic-parity -o e9.rpt 4wd_microbit_robot_4aa.kicad_pcb >/dev/null 2>&1; grep -E "^\[" e9.rpt | grep -v "lib_foot\|silk_overlap\|silk_over_copper\|silk_edge" | cut -c1-70 | sort | uniq -c
awk '/^\[unconnected_items/{f=1;next} /^\[/{f=0} f&&/@/' e9.rpt | sed 's/^ *//' | paste - - | cut -c1-170
