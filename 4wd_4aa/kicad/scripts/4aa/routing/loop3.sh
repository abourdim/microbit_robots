SRC=$1; F=$2; cp $SRC $F
for round in 1 2 3 4; do
  cp $F 4wd_microbit_robot_4aa.kicad_pcb
  kicad-cli pcb drc -o lp.rpt 4wd_microbit_robot_4aa.kicad_pcb >/dev/null 2>&1
  NETS=$(awk '/^\[unconnected_items/{f=1;next} /^\[/{f=0} f&&/@/' lp.rpt | grep -o "\[[^]]*\]" | tr -d '[]' | grep -v "^GND$" | sort -u)
  GN=$(awk '/^\[unconnected_items/{f=1;next} /^\[/{f=0} f&&/@/' lp.rpt | grep -c "\[GND\]")
  echo "round $round: [$NETS] gnd=$GN"
  [ -z "$NETS" ] && [ "$GN" = "0" ] && break
  for n in $NETS; do
    case $n in /BAT*|VSYS|VMOT) TW=0.8; G=0.1;; +3V3) TW=0.3; G=0.05;; *) TW=0.2; G=0.05;; esac
    # first try to bridge without ripping, then rip whole net
    SPAN=1 EC=0.42 G=$G TW=$TW CLR=0.2 NMAX=40000000 timeout 900 python3 lroute.py $F $F "$n" 20 2>&1 | grep fail && { case $n in /BAT*|VSYS|VMOT|+3V3) ;; *) python3 ripnet.py $F $F "$n" >/dev/null 2>&1; SPAN=1 EC=0.42 G=$G TW=$TW CLR=0.2 NMAX=40000000 timeout 900 python3 lroute.py $F $F "$n" 25 2>&1 | grep fail;; esac; }
  done
  G=0.05 TW=0.2 CLR=0.2 timeout 900 python3 lroute.py $F $F GND 10 2>&1 | grep fail
  python3 cleanup.py $F $F >/dev/null 2>&1
done
