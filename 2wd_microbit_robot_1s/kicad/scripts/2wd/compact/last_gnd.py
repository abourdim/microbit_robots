"""last_gnd.py in.kicad_pcb out.kicad_pcb : after the ground routing, the pads that still have a single thermal spoke (KiCad 9 python)"""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1]); F = pcbnew.FromMM; Ls = (pcbnew.F_Cu, pcbnew.B_Cu); V = pcbnew.VECTOR2I
for r, n in (('D28', '3'), ('U6', '24')): b.FindFootprintByReference(r).FindPadByNumber(n).SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
edge = [d.GetEffectiveShape() for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
mask = [d.GetEffectiveShape() for d in b.GetDrawings() if d.GetLayer() in (pcbnew.F_Mask, pcbnew.B_Mask) and d.GetClass() == 'PCB_SHAPE']
pads = list(b.GetPads())
def free(shape, net, layers, via=None):
    for p in pads:
        if (p.GetNetname() != net or via) and any(p.IsOnLayer(l) and p.GetEffectiveShape(l).Collide(shape, F(.21) if p.GetNetname() != net else F(.05)) for l in layers): return False
        if p.HasHole() and p.GetNetname() != net and p.GetEffectiveHoleShape().Collide(shape, F(.26)): return False
        if via and p.HasHole() and p.GetEffectiveHoleShape().Collide(shape, F(.11)): return False
    for t in b.GetTracks():
        v = t.GetClass() == 'PCB_VIA'
        if t.GetNetname() != net and any(t.IsOnLayer(l) and t.GetEffectiveShape(l).Collide(shape, F(.21)) for l in layers): return False
        if via and v and math.hypot(t.GetPosition().x - via.x, t.GetPosition().y - via.y) < F(.6): return False
    return not any(e.Collide(shape, F(.51)) for e in edge) and not any(m.Collide(shape, F(.1)) for m in mask)
p = b.FindFootprintByReference('J9').FindPadByNumber('4'); c = p.GetPosition(); n = 0  # J9 keeps its thermal spokes, plus short ground tracks
for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
    q = V(c.x + F(1.7 * dx / math.hypot(dx, dy)), c.y + F(1.7 * dy / math.hypot(dx, dy)))
    if n < 2 and free(pcbnew.SHAPE_SEGMENT(c, q, F(.4)), 'GND', Ls[:1]):
        s = pcbnew.PCB_TRACK(b); s.SetStart(c); s.SetEnd(q); s.SetWidth(F(.4)); s.SetLayer(Ls[0]); s.SetNet(p.GetNet()); b.Add(s); n += 1
print('J9 ground tracks', n)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[2], b)
