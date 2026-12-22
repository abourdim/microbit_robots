"""Frames and labels of the blocks that pack_4aa.py moved: silk_pack_4aa.py in.kicad_pcb out.kicad_pcb"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); V = lambda x, y: pcbnew.VECTOR2I(round(x * 1e6), round(y * 1e6)); S = pcbnew.F_SilkS
for d in list(b.GetDrawings()):                                 # labels left over from the old places
    if d.GetClass() == 'PCB_TEXT' and d.GetLayer() == S and d.GetText() in ('BUZZER', 'I2C MUX', 'LIGHT'): b.Delete(d)
def frame(pts):
    d = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_POLY); d.SetLayer(S); d.SetWidth(150000); d.SetFilled(False); s = pcbnew.SHAPE_POLY_SET(); s.NewOutline()
    for q in pts: s.Append(V(*q))
    d.SetPolyShape(s); b.Add(d)
def text(t, x, y, h=1.0):
    d = pcbnew.PCB_TEXT(b); d.SetLayer(S); d.SetText(t); d.SetTextSize(V(h, h)); d.SetTextThickness(round(h * 0.17e6)); d.SetPosition(V(x, y)); b.Add(d)
frame([(91.2, 33.3), (98.6, 33.3), (98.6, 36.9), (97.75, 36.9), (97.75, 42.9), (91.2, 42.9)]); text('BUZZER', 94.5, 44.0)
frame([(153.35, 24.35), (164.0, 24.35), (164.0, 31.6), (170.95, 31.6), (170.95, 36.95), (153.35, 36.95)]); text('I2C MUX', 158.7, 23.4, 0.9)
frame([(166.5, 38.5), (173.2, 38.5), (173.2, 47.9), (166.5, 47.9)]); text('LIGHT', 169.9, 49.0)
f = b.FindFootprintByReference('Q7'); f.Reference().SetPosition(V(94.6, 38.2)); f.Reference().SetTextSize(V(0.7, 0.7)); f.Reference().SetTextThickness(119000)
f = b.FindFootprintByReference('R4'); f.Reference().SetPosition(V(94.95, 42.45)); f.Reference().SetTextSize(V(0.65, 0.65)); f.Reference().SetTextThickness(110000)
for d in b.GetDrawings():                                       # board name and maker go under the holder
    if d.GetClass() == 'PCB_TEXT' and d.GetLayer() == S and d.GetText() in ('2wd_microbit_robot_4aa v1', '2026-12-21', 'powered by', 'WORKSHOP-DIY.ORG'):
        if d.GetText() == '2026-12-21': d.SetText('2026-12-22')
        d.Move(V(10, 10))
pcbnew.SaveBoard(sys.argv[2], b)
