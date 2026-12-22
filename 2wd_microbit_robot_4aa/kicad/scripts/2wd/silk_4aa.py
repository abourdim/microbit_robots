"""2WD 4AA silkscreen: make every group frame hold its own parts, and move labels off frames, parts and the holder outline.
usage: silk_4aa.py in.kicad_pcb out.kicad_pcb      (KiCad 9 python, run after pcb_2wd.py and the routing)"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); V = lambda x, y: pcbnew.VECTOR2I(round(x * 1e6), round(y * 1e6)); S = pcbnew.F_SilkS
def frame(ref, other=()):
    p = b.FindFootprintByReference(ref).GetPosition()
    r = [d for d in b.GetDrawings() if d.GetLayer() == S and d.GetClass() == 'PCB_SHAPE' and d.GetShapeStr() == 'Rect' and d.GetBoundingBox().Contains(p)]
    r = [d for d in r if d.GetBoundingBox().GetWidth() < 25e6]                  # not the battery holder outline
    assert len(r) == 1, (ref, len(r)); return r[0]
def rect(ref, x0, y0, x1, y1): d = frame(ref); d.SetStart(V(x0, y0)); d.SetEnd(V(x1, y1))
def poly(ref, pts):                                                             # an L-shaped frame
    old = frame(ref); d = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_POLY); d.SetLayer(S); d.SetWidth(old.GetWidth()); d.SetFilled(False)
    s = pcbnew.SHAPE_POLY_SET(); s.NewOutline()
    for q in pts: s.Append(V(*q))
    d.SetPolyShape(s); b.Delete(old); b.Add(d)
def label(name, x, y, h=None, ang=None, text=None):
    t = [d for d in b.GetDrawings() if d.GetClass() == 'PCB_TEXT' and d.GetText() == name]; assert len(t) == 1, (name, len(t)); t = t[0]
    if h: t.SetTextSize(V(h, h)); t.SetTextThickness(round(h * 0.17e6))
    if ang is not None: t.SetTextAngleDegrees(ang)
    if text: t.SetText(text)
    c = t.GetBoundingBox().GetCenter(); t.Move(V(x, y) - c)
rect('U5', 122.79, 121.13, 136.7, 139.1)                                        # ADC: now holds its second row
poly('U7', [(122.83, 139.35), (136.95, 139.35), (136.95, 137.54), (141.97, 137.54), (141.97, 152.07), (122.83, 152.07)])   # with C16
rect('U2', 103.8, 127.29, 122.54, 143.26)                                       # buck: now holds C2 and C6
poly('J3', [(99.95, 136.63), (103.55, 136.63), (103.55, 143.5), (107.85, 143.5), (107.85, 152.07), (99.95, 152.07)])       # whole terminal
rect('C21', 96.17, 137.66, 99.7, 142.26)
f1 = b.FindFootprintByReference('F1'); f1.Reference().SetTextSize(V(0.8, 0.8)); f1.Reference().SetTextThickness(136000); f1.Reference().SetPosition(f1.GetPosition())
label('PWM PULL-DOWNS', 97.4, 79.0, 0.65, 0, 'PWM\nPULL-DOWNS')
y = next(d for d in b.GetDrawings() if d.GetClass() == 'PCB_TEXT' and d.GetText() == 'BUZZER').GetBoundingBox().GetCenter().y / 1e6
label('I2C MUX', 129.6, y + 0.4)
label('REV + ON/OFF', 115.2, 151.68, 0.65, 0)
for n, r in (('USER1', 'SW3'), ('USER2', 'SW4')):
    c = b.FindFootprintByReference(r).GetBoundingBox(False).GetCenter(); label(n, c.x / 1e6, c.y / 1e6)
pcbnew.SaveBoard(sys.argv[2], b)
