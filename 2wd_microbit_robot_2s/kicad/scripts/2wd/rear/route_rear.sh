# route_rear.sh board.kicad_pcb : reconnect the nets place.py ripped (KPY = python with pcbnew)
B=$1; S=$(dirname "$0")/..; T=$(mktemp -d); KPY=${KPY:-/opt/kpy}
rt(){ $KPY $S/route_dump.py $B "$1" $2 0.202 $T/d.json >/dev/null 2>&1; python3 $S/route_find.py $T/d.json $T/n.json >$T/o; r=$?; echo "$1 $2: $(tr '\n' ' ' <$T/o)"; grep -q 'failed islands 0' $T/o && $KPY $S/route_apply.py $B "$1" $2 $T/n.json >/dev/null 2>&1; }
for n in /BAT_FUSED /BAT_PROT /BAT+ /BAT_RAW; do for w in 0.8 0.6; do rt $n $w && break; done; done
for n in /Q2_G /PWR_G /PWM9 /BUMP_RL /BUZZ; do for w in 0.25 0.2 0.15; do rt $n $w && break; done; done
rt GND 0.25; rm -r $T
