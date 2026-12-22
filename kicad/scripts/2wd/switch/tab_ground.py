"""tab_ground.py board.kicad_pcb : after switch_tabs.py, GND on the two switch tabs and ground tracks beside pad 2 (KiCad 9 python, changes the file in place)"""
import pcbnew, sys, math
p = sys.argv[1]; b = pcbnew.LoadBoard(p); f = b.FindFootprintByReference('SW1'); g = b.FindNet('GND'); F = pcbnew.FromMM
for n in ('M1', 'M2'): f.FindPadByNumber(n).SetNet(g)
a, c = [f.FindPadByNumber(n).GetPosition() for n in ('2', 'M2')]
for t in list(b.GetTracks()):
    if t.GetClass() == 'PCB_TRACK' and t.GetStart() == a and t.GetNetname() == 'GND': b.Delete(t)
for l in (pcbnew.F_Cu, pcbnew.B_Cu):
    for e in (c, a + pcbnew.VECTOR2I(F(0), F(-1.6)), a + pcbnew.VECTOR2I(F(-1.0), F(-1.35))):
        t = pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(e); t.SetWidth(F(.4)); t.SetLayer(l); t.SetNet(g); b.Add(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(p, b)
