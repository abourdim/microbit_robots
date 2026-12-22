"""route_apply.py board.kicad_pcb net width new.json : add the found tracks, refill zones"""
import pcbnew, sys, json
b = pcbnew.LoadBoard(sys.argv[1]); n = b.FindNet(sys.argv[2]); F = pcbnew.FromMM; V = lambda p: pcbnew.VECTOR2I(F(p[0]), F(p[1]))
for t in json.load(open(sys.argv[4])):
    if 'via' in t: i = pcbnew.PCB_VIA(b); i.SetPosition(V(t['via'])); i.SetWidth(F(.6)); i.SetDrill(F(.3))
    else: i = pcbnew.PCB_TRACK(b); i.SetStart(V(t['a'])); i.SetEnd(V(t['b'])); i.SetWidth(F(float(sys.argv[3]))); i.SetLayer((pcbnew.F_Cu, pcbnew.B_Cu)[t['l']])
    i.SetNet(n); b.Add(i)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[1], b)
