# route_pack.sh board net=w1,w2 ... : route the nets in this order, widest width first
B=$1; shift; T=$(mktemp -d)
for a in "$@"; do n=${a%%=*}; ok=0
 for w in $(echo ${a#*=} | tr , ' '); do
  /opt/kpy scripts/route_dump.py $B "$n" $w ${C:-0.25} $T/d.json 2>/dev/null; r=$(python3 scripts/route_find.py $T/d.json $T/n.json); f=$(echo "$r" | grep -oE 'failed islands [0-9]+' | grep -oE '[0-9]+$')
  if [ "$f" = 0 ]; then /opt/kpy scripts/route_apply.py $B "$n" $w $T/n.json 2>/dev/null; echo "$n $w ok $(echo "$r" | grep -c length)"; ok=1; break; fi
 done
 [ $ok = 0 ] && { /opt/kpy scripts/route_apply.py $B "$n" $w $T/n.json 2>/dev/null; echo "$n $w PARTIAL: $(echo "$r" | grep 'NO ROUTE')"; }
done
