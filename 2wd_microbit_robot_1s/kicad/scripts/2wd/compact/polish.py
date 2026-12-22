"""polish.py in.kicad_pcb out.kicad_pcb : after routing (KiCad 9 python)
doubles the vias that carry motor, charge and battery current, and joins ground pads with one thermal spoke directly to the pour"""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1]); F = pcbnew.FromMM; M = pcbnew.ToMM; Ls = (pcbnew.F_Cu, pcbnew.B_Cu); V = pcbnew.VECTOR2I
SOLID = [('R15', '2'), ('U5', '11'), ('U6', '23'), ('C7', '2'), ('C5', '2'), ('C8', '2'), ('C19', '2'), ('C20', '2'), ('C21', '2'), ('U2', '9')]
POWER = {'/BAT_RAW', '/BAT-', '/BAT+', 'VBUS', 'VMOT', '/DW_MID', '/DW_MID2', 'VSYS', 'Net-(J14-Pin_1)', 'Net-(J14-Pin_2)', 'Net-(J16-Pin_1)', 'Net-(J16-Pin_2)'}
for r, n in SOLID:
    for p in b.FindFootprintByReference(r).Pads():
        if p.GetNumber() == n: p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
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
done = {}; left = []
for t in [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetname() in POWER]:
    c, net = t.GetPosition(), t.GetNetname(); ok = False
    for d in (.65, .75, .9, 1.1):
        for k in range(24):
            q = V(c.x + F(d * math.cos(k * math.pi / 12)), c.y + F(d * math.sin(k * math.pi / 12)))
            if not free(pcbnew.SHAPE_CIRCLE(q, F(.3)), net, Ls, q) or not free(pcbnew.SHAPE_SEGMENT(c, q, F(.6)), net, Ls): continue
            n = pcbnew.PCB_VIA(b); n.SetPosition(q); n.SetWidth(F(.6)); n.SetDrill(F(.3)); n.SetNet(t.GetNet()); b.Add(n)
            for l in Ls: s = pcbnew.PCB_TRACK(b); s.SetStart(c); s.SetEnd(q); s.SetWidth(F(.6)); s.SetLayer(l); s.SetNet(t.GetNet()); b.Add(s)
            ok = True; break
        if ok: break
    if ok: done[net] = done.get(net, 0) + 1
    else: left.append((net, round(M(c.x), 1), round(M(c.y), 1)))
print('vias doubled', done, 'no room at', left)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[2], b)
