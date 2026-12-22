"""2WD 4AA compact layout: buzzer, I2C mux and light go beside the front sockets, everything behind them slides 14 mm forward.
usage: pack_4aa.py in.kicad_pcb out.kicad_pcb      (KiCad 9 python). Prints the nets to route again."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); M = pcbnew.ToMM; V = lambda x, y: pcbnew.VECTOR2I(round(x * 1e6), round(y * 1e6))
S = 14.0; Y0, Y1 = 37.2, 51.2                                   # the strip that disappears
PLACE = {'BZ1': (102.55, 30.8, 0), 'D7': (95.0, 34.8, 0), 'Q7': (94.95, 38.2, 0), 'R4': (94.95, 41.4, 0),
         'U10': (158.7, 28.2, 0), 'R43': (168.2, 41.2, 0), 'R44': (169.8, 45.3, 0)}
for i, r in enumerate(('R38', 'R39', 'R40', 'R41', 'R42', 'C24', 'R1', 'R2')): PLACE[r] = (154.4 + 2.2 * i, 35.15, 90)
up = pcbnew.VECTOR2I(0, round(-S * 1e6))
# tracks first: whatever touches the strip goes, what is behind it slides
strip = lambda t: max(t.GetStart().y, t.GetEnd().y) > Y0 * 1e6 and min(t.GetStart().y, t.GetEnd().y) < Y1 * 1e6
redo = {}
for t in b.GetTracks():
    if strip(t) and t.GetNetname() != 'GND': redo[t.GetNetname()] = max(redo.get(t.GetNetname(), 0), t.GetWidth(pcbnew.F_Cu) if 0 else (0 if t.GetClass() == 'PCB_VIA' else t.GetWidth()))
gone = 0
for t in list(b.GetTracks()):
    y = (t.GetStart().y + t.GetEnd().y) / 2e6
    if t.GetNetname() in redo and y < Y1 or strip(t): b.Delete(t); gone += 1
    elif y > Y1: t.Move(up)
for f in b.GetFootprints():
    r = f.GetReference()
    if r in PLACE: f.SetPosition(V(*PLACE[r][:2])); f.SetOrientationDegrees(PLACE[r][2])
    elif f.GetPosition().y > Y1 * 1e6: f.Move(up)
for d in list(b.GetDrawings()):
    bb = d.GetBoundingBox(); c = M(bb.GetCenter().y); edge = d.GetLayer() == pcbnew.Edge_Cuts
    if edge and d.GetShapeStr() == 'Polygon' and bb.GetHeight() > 100e6:          # the outline: squeeze out the strip
        s = d.GetPolyShape(); n = pcbnew.SHAPE_POLY_SET(); n.NewOutline(); o = s.Outline(0)
        for i in range(o.PointCount()):
            q = o.CPoint(i); n.Append(q.x, q.y - round(S * 1e6) if M(q.y) > Y1 else q.y)
        d.SetPolyShape(n)
    elif c > Y1: d.Move(up)
    elif d.GetLayer() == pcbnew.F_SilkS and c > Y0:
        if d.GetClass() == 'PCB_SHAPE' or (d.GetClass() == 'PCB_TEXT' and d.GetText() in ('BUZZER', 'I2C MUX', 'LIGHT')): b.Delete(d)
# front copper that would now touch the parts placed there
hit = 0
for r in PLACE:
    for p in b.FindFootprintByReference(r).Pads():
        for t in list(b.GetTracks()):
            if t.GetNetname() == p.GetNetname(): continue
            for L in (pcbnew.F_Cu, pcbnew.B_Cu):
                if p.IsOnLayer(L) and t.IsOnLayer(L) and p.GetEffectiveShape(L).Collide(t.GetEffectiveShape(L), 210000):
                    if t.GetNetname() != 'GND': redo.setdefault(t.GetNetname(), t.GetWidth() if t.GetClass() == 'PCB_TRACK' else 250000)
                    b.Delete(t); hit += 1; break
print('tracks removed', gone, 'under new parts', hit)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[2], b)
for n, w in sorted(redo.items()): print('REDO', n, w / 1e6)
