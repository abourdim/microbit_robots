"""last clean-up after run_gnd.sh: tidy.py in.kicad_pcb out.kicad_pcb
micro:bit pin labels above their holes, a few references, zero-length and doubled tracks"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); F = pcbnew.FromMM
dy = pcbnew.ToMM(b.FindFootprintByReference('U1').GetPosition().y) - 131.4  # how far the rear part has moved (compact.py)
at = lambda x, y: pcbnew.VECTOR2I(F(x), F(y + dy))
for g in b.FindFootprintByReference('U1').GraphicalItems():
    if g.GetClass() == 'PCB_TEXT' and g.GetText() in ('GND', '3V', 'P0', 'P1', 'P2'):
        g.SetPosition(pcbnew.VECTOR2I(g.GetPosition().x, F(113.6 + dy)))
for r, x, y, a, h in (('C42', 106.15, 123.2, 90, .65), ('R37', 114.05, 126.3, 0, .65)):
    t = b.FindFootprintByReference(r).Reference()
    t.SetPosition(at(x, y)); t.SetTextAngleDegrees(a); t.SetTextSize(pcbnew.VECTOR2I(F(h), F(h))); t.SetTextThickness(F(h * .17))
seen = set(); dead = []
for t in b.GetTracks():
    if t.GetClass() != 'PCB_TRACK': continue
    k = (t.GetLayer(), t.GetNetCode(), t.GetWidth(), *sorted(((t.GetStart().x, t.GetStart().y), (t.GetEnd().x, t.GetEnd().y))))
    if t.GetLength() < F(.001) or k in seen: dead.append(t)
    seen.add(k)
for t in dead: b.Delete(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(sys.argv[2]); print('removed', len(dead), 'leftover tracks')
