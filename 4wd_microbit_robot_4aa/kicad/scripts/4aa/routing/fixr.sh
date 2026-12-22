python3 zfix.py c_a.kicad_pcb c_b.kicad_pcb 2>&1 | grep -v "leak\|Debug"
echo "== BAT_RAW"; SPAN=1 EC=0.42 G=0.2 TW=0.8 NMAX=5000000 timeout 1200 python3 lroute.py c_b.kicad_pcb c_b.kicad_pcb /BAT_RAW 6 2>&1 | grep -v leak | grep -v Debug
echo "== PWR_G"; SPAN=1 EC=0.42 G=0.1 TW=0.3 NMAX=5000000 timeout 1200 python3 lroute.py c_b.kicad_pcb c_b.kicad_pcb /PWR_G 6 2>&1 | grep -v leak | grep -v Debug
cp c_b.kicad_pcb 4wd_microbit_robot_4aa.kicad_pcb
kicad-cli pcb drc --severity-error -o /tmp/d.rpt 4wd_microbit_robot_4aa.kicad_pcb >/dev/null; grep -E "^\[" /tmp/d.rpt | cut -c1-70 | sort | uniq -c
