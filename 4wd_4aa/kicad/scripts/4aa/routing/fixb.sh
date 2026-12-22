python3 addj3.py r_r.kicad_pcb b_a.kicad_pcb 2>&1 | grep -v "leak\|Debug"
python3 rip2.py b_a.kicad_pcb b_b.kicad_pcb 2>&1 | grep -v "leak\|Debug"
cp b_b.kicad_pcb b_c.kicad_pcb
echo "== BAT_RAW"; SPAN=1 EC=0.42 G=0.2 TW=0.8 NMAX=5000000 timeout 1200 python3 lroute.py b_c.kicad_pcb b_c.kicad_pcb /BAT_RAW 12 2>&1 | grep -v leak | grep -v Debug
for n in $(cat rip_nets.txt); do echo "== $n"; SPAN=1 EC=0.42 G=0.1 TW=0.25 NMAX=5000000 timeout 900 python3 lroute.py b_c.kicad_pcb b_c.kicad_pcb $n 12 2>&1 | grep -v leak | grep -v Debug; done
echo "== VSYS"; SPAN=1 EC=0.42 G=0.2 TW=0.4 NMAX=5000000 timeout 1200 python3 lroute.py b_c.kicad_pcb b_c.kicad_pcb VSYS 8 2>&1 | grep -v leak | grep -v Debug
python3 cleanup.py b_c.kicad_pcb b_c.kicad_pcb 2>&1 | grep -v leak | grep -v Debug
python3 stitch.py b_c.kicad_pcb b_c.kicad_pcb 3 2>&1 | grep -v leak | grep -v Debug
python3 cleanup2.py b_c.kicad_pcb b_c.kicad_pcb 2>&1 | grep -v leak | grep -v Debug
G=0.05 TW=0.2 timeout 600 python3 lroute.py b_c.kicad_pcb b_c.kicad_pcb GND 6 2>&1 | grep -v leak | grep -v explored | grep -v Debug
python3 cleanup.py b_c.kicad_pcb b_c.kicad_pcb 2>&1 | grep -v "leak\|Debug"
cp b_c.kicad_pcb 4wd_microbit_robot_4aa.kicad_pcb
kicad-cli pcb drc --schematic-parity -o /tmp/d.rpt 4wd_microbit_robot_4aa.kicad_pcb >/dev/null; cp /tmp/d.rpt drc_b.rpt; grep -E "^\[" /tmp/d.rpt | grep -v "lib_foot\|silk" | cut -c1-70 | sort | uniq -c
