"""power input to the rear edge: place.py in.kicad_pcb out.kicad_pcb (KiCad python)
Moves J1, J3, F1, Q2, Q4, R14, R18, swaps SW1 for the slide switch, rips their nets and whatever the new pads hit.
Prints the ripped nets as RIP net width."""
import pcbnew, sys, re, os
src, out = sys.argv[1:3]
b = pcbnew.LoadBoard(src); F = pcbnew.FromMM; M = pcbnew.ToMM; V = lambda x, y: pcbnew.VECTOR2I(F(x), F(y))
lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../kicad_parts/footprints/4wd_camera_robot.pretty')
gnd = b.FindNet('GND')
# old power tracks
kill = {'/BAT_RAW', '/BAT_FUSED', '/BAT_PROT', '/PWR_G', '/Q2_G'}
for t in list(b.GetTracks()):
    n = t.GetNetname(); s, e = t.GetStart(), t.GetEnd(); x, y = max(M(s.x), M(e.x)), max(M(s.y), M(e.y))
    if n in kill or (n == '/BAT+' and (y < 100 or min(M(s.x), M(e.x)) > 153 or (min(M(s.x), M(e.x)) > 148.19 and M(s.y) > 139.3 and M(e.y) > 139.3) or min(M(s.y), M(e.y)) < 125)): b.Delete(t)
fp = {f.GetReference(): f for f in b.GetFootprints()}
def put(r, x, y, a):
    f = fp[r]; f.SetOrientationDegrees(a); f.SetPosition(V(x, y))
    return f
put('J3', 149.6, 149.0, 0); put('J1', 158.4, 145.95, 0)
put('F1', 162.05, 139.4, 90); put('Q2', 158.1, 137.5, 0); put('Q4', 158.1, 141.8, 180); put('R14', 158.1, 134.0, 0); put('R18', 154.35, 138.4, 90)
# slide switch
o = fp['SW1']; n = pcbnew.FootprintLoad(lib, 'SK12D07VG4'); n.SetFPID(pcbnew.LIB_ID('4wd_camera_robot', 'SK12D07VG4'))
n.SetReference('SW1'); n.SetValue('POWER slide'); n.SetPath(o.GetPath()); n.SetSheetname(o.GetSheetname()); n.SetSheetfile(o.GetSheetfile())
for k, v in (('LCSC', 'C393937'), ('LCSC_status', 'ok'), ('MPN', 'SK12D07VG4, in stock'), ('Description', 'main power slide switch, rear edge (carries gate current only)')):
    n.SetField(k, v)
for g in n.GetFields():
    if g.GetName() not in ('Reference',): g.SetVisible(False)
b.Delete(o); b.Add(n); n.SetPosition(V(106.5, 150.9))
nc = pcbnew.NETINFO_ITEM(b, 'unconnected-(SW1-Pad2)'); b.Add(nc)
for p in n.Pads(): p.SetNet({'COM': b.FindNet('/PWR_G'), '2': nc}.get(p.GetNumber(), gnd))
fp['SW1'] = n
# rip what the new pads hit
rip = {}
for r in ('J1', 'J3', 'F1', 'Q2', 'Q4', 'R14', 'R18', 'SW1'):
    for p in fp[r].Pads():
        for t in list(b.GetTracks()):
            if t.GetNetname() == p.GetNetname() and p.GetNetname(): continue
            via = t.GetClass() == 'PCB_VIA'
            hit = False
            for L in (pcbnew.F_Cu, pcbnew.B_Cu):
                if (p.IsOnLayer(L) or p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH) and t.IsOnLayer(L) and p.GetEffectiveShape(L).Collide(t.GetEffectiveShape(L), F(0.21)): hit = True
            if hit:
                w = M(t.GetWidth(L)) if via else M(t.GetWidth()); a = rip.setdefault(t.GetNetname(), [9, []])
                if not via: a[0] = min(a[0], w)
                a[1].append(r); b.Delete(t)
for k, (w, rr) in rip.items(): print('RIP', k, 0.25 if w == 9 else round(w, 2), sorted(set(rr)))
# silkscreen: labels and the old power frame
def bb(d): x = d.GetBoundingBox(); return [M(v) for v in (x.GetLeft(), x.GetTop(), x.GetRight(), x.GetBottom())]
for d in list(b.GetDrawings()):
    if d.GetLayer() != pcbnew.F_SilkS: continue
    x0, y0, x1, y1 = bb(d)
    if hasattr(d, 'GetText'):
        t = d.GetText()
        if t in ('2S IN', 'POWER', 'ON/OFF') or (t in '+-' and 53 < y0 < 64 and 119 < x0 < 156): b.Delete(d)
        elif t == 'BATTERY LEVEL': d.SetTextSize(V(.95, .95)); d.SetPosition(V(116.4, 149.7)); d.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    elif d.GetClass() == 'PCB_SHAPE' and x0 > 155.5 and y0 > 129.5 and x1 < 163 and not (y1 < 130.4 and x0 > 158.3): b.Delete(d)
def line(x0, y0, x1, y1):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); s.SetLayer(pcbnew.F_SilkS); s.SetWidth(F(.15)); b.Add(s)
def text(t, x, y, h=1.0, a=0):
    s = pcbnew.PCB_TEXT(b); s.SetText(t); s.SetPosition(V(x, y)); s.SetLayer(pcbnew.F_SilkS); s.SetTextSize(V(h, h)); s.SetTextThickness(F(.15)); s.SetTextAngleDegrees(a); b.Add(s)
P = [(153.75, 136.4), (155.2, 136.4), (155.2, 132.6), (160.7, 132.6), (160.7, 136.6), (163.6, 136.6), (163.6, 143.75), (153.75, 143.75), (153.75, 136.4)]
for p, q in zip(P, P[1:]): line(*p, *q)
text('POWER IN', 158.0, 131.8); text('+', 149.6, 146.0, 1.3); text('-', 152.14, 146.0, 1.3); text('2S IN', 149.9, 144.4)
text('+', 156.2, 144.9, 1.2); text('-', 162.3, 144.9, 1.2); text('ON/OFF', 103.6, 146.6, 1.0)
def ref(r, x, y, a=0):
    f = fp[r].Reference(); f.SetTextAngleDegrees(a); f.SetPosition(V(x, y)); f.SetTextSize(V(.8, .8)); f.SetTextThickness(F(.12)); f.SetVisible(True)
ref('SW1', 103.6, 148.0); ref('J3', 154.6, 146.3); ref('J1', 159.4, 151.5); ref('F1', 162.05, 142.8); ref('Q2', 156.0, 140.1); ref('Q4', 160.3, 140.0); ref('R14', 156.9, 135.4); ref('R18', 154.4, 141.2)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(out, b)
