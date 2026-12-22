"""finish_1s.py board.kicad_pcb : last touches on the 2WD 1S board after pcb_2wd.py (KiCad 9 python)
Shrinks the PWM PULL-DOWNS outline to the four resistors left and removes the dead VMOT branch to the front."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); M = pcbnew.ToMM; F = pcbnew.FromMM
bb = None
for r in ('R33', 'R35', 'R36', 'R37'):
    q = b.FindFootprintByReference(r).GetBoundingBox(False)
    if bb is None: bb = q
    else: bb.Merge(q)
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.F_SilkS and d.GetClass() == 'PCB_SHAPE' and d.GetShapeStr() == 'Rect' and d.GetBoundingBox().Contains(bb) and M(d.GetBoundingBox().GetWidth()) < 8:
        s, e = d.GetStart(), d.GetEnd(); top = min(s.y, e.y); new = bb.GetTop() - F(.4); dy = new - top
        if s.y < e.y: d.SetStart(pcbnew.VECTOR2I(s.x, new))
        else: d.SetEnd(pcbnew.VECTOR2I(e.x, new))
        x0, x1 = min(s.x, e.x), max(s.x, e.x)
        for t in b.GetDrawings():
            p = t.GetPosition()
            if t.GetClass() == 'PCB_TEXT' and t.GetText().upper().replace('\n', ' ') in ('PWM PULL- DOWNS', 'PWM PULL-DOWNS', 'PWM', 'PULL-', 'DOWNS') and x0 - F(2) < p.x < x1 + F(2) and top - F(6) < p.y < top and M(t.GetTextHeight()) > .75:
                print('label', repr(t.GetText()), [round(M(v), 2) for v in p]); t.Move(pcbnew.VECTOR2I(0, dy))
        print('outline top', round(M(top), 2), '->', round(M(new), 2)); break
while True:                                       # peel the VMOT branch that only fed the front drivers
    b.BuildConnectivity(); cn = b.GetConnectivity()
    dead = [t for t in b.GetTracks() if t.GetNetname() == 'VMOT' and cn.TestTrackEndpointDangling(t, False)]
    if not dead: break
    for t in dead: print('stub', t.GetLayerName(), [round(M(v), 2) for v in (*t.GetStart(), *t.GetEnd())]); b.Delete(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[1], b)
