cp c_b.kicad_pcb c_c.kicad_pcb
python3 cleanup.py c_c.kicad_pcb c_c.kicad_pcb
python3 stitch.py c_c.kicad_pcb c_c.kicad_pcb 3
python3 cleanup2.py c_c.kicad_pcb c_c.kicad_pcb
G=0.05 TW=0.2 timeout 600 python3 lroute.py c_c.kicad_pcb c_c.kicad_pcb GND 6 2>&1 | grep -v explored
python3 cleanup.py c_c.kicad_pcb c_c.kicad_pcb
cp c_c.kicad_pcb 4wd_microbit_robot_4aa.kicad_pcb
kicad-cli pcb drc -o d2.rpt 4wd_microbit_robot_4aa.kicad_pcb >/dev/null; grep -E "^\[" d2.rpt | grep -v "lib_foot" | cut -c1-70 | sort | uniq -c; tail -6 d2.rpt
