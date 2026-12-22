"""rear_button.py in.kicad_pcb out.kicad_pcb footprints_dir
Replace the 12x12 POWER button by a side-press PTS645VK39-2 at the rear edge (same nets).
Afterwards route /PWR_BTN from R49 to SW1 and run DRC. Needs KiCad 9's Python."""
import pcbnew, sys
src, dst, lib = sys.argv[1:4]
NAME = 'SW_Tactile_SPST_Angled_PTS645Vx39-2LFS'
V = pcbnew.VECTOR2I_MM; F = pcbnew.FromMM; M = pcbnew.ToMM
b = pcbnew.LoadBoard(src)
old = b.FindFootprintByReference('SW1')
new = pcbnew.FootprintLoad(lib, NAME)
new.SetFPID(pcbnew.LIB_ID('Button_Switch_THT', NAME))
new.SetReference('SW1'); new.SetValue('POWER side press')
new.SetPath(old.GetPath()); new.SetSheetname(old.GetSheetname()); new.SetSheetfile(old.GetSheetfile()); new.SetAttributes(old.GetAttributes())
for k, v in (('LCSC', 'C285519'), ('LCSC_status', 'ok'), ('MPN', 'C&K PTS645VK39-2 LFS side-press THT')):
    new.SetField(k, v); new.GetFieldByName(k).SetVisible(False); new.GetFieldByName(k).SetLayer(pcbnew.F_Fab)
for p in new.Pads():
    if p.GetNumber() in '12' and p.GetNumber(): p.SetNet(b.FindNet({'1': '/PWR_BTN', '2': 'GND'}[p.GetNumber()]))
for m in new.Models(): m.m_Filename = '${KIPRJMOD}/kicad_parts/3dmodels/Button_Switch_THT.3dshapes/' + NAME + '.step'
near = lambda p, x, y: abs(M(p.x) - x) < .06 and abs(M(p.y) - y) < .06
for t in list(b.GetTracks()):                                         # loose GND stub where the button goes
    if t.GetNetname() == 'GND' and any(near(t.GetStart(), *q) for q in ((157.43, 149.54), (158.78, 149.54), (156.41, 148.51), (155.03, 149.90), (159.41, 148.90))): b.Delete(t)
b.Add(new)
new.SetPosition(V(154.5, 149.8)); new.SetOrientationDegrees(180)
ref = new.Reference(); oref = old.Reference()
ref.SetTextSize(oref.GetTextSize()); ref.SetTextThickness(oref.GetTextThickness()); ref.SetPosition(V(158.6, 150.6)); ref.SetTextAngleDegrees(0)
new.Value().SetTextSize(oref.GetTextSize())
b.Delete(old)
for t in list(b.GetTracks()):
    if t.GetNetname() == '/PWR_BTN': b.Delete(t)                      # old run to the front
    elif t.GetClass() == 'PCB_TRACK' and t.GetNetname() == 'VSYS' and t.GetLayer() == pcbnew.B_Cu:
        s, e = t.GetStart(), t.GetEnd()                              # detour around the support pins
        if near(s, 138.10, 147.46) and near(e, 155.09, 147.46):
            pts = [s, V(146.2, M(s.y)), V(148.1, M(s.y) - 1.9), V(M(e.x) + 1.9, M(e.y) - 1.9)]
            for a, c in zip(pts, pts[1:]):
                n = pcbnew.PCB_TRACK(b); n.SetStart(a); n.SetEnd(c); n.SetWidth(t.GetWidth()); n.SetLayer(t.GetLayer()); n.SetNet(t.GetNet()); b.Add(n)
            b.Delete(t)
        elif near(s, 155.09, 147.46): t.SetStart(V(M(s.x) + 1.9, M(s.y) - 1.9))
for d in list(b.GetDrawings()):
    if d.GetClass() == 'PCB_TEXT' and d.GetText() == 'PWR SW': b.Delete(d)
    elif d.GetClass() == 'PCB_TEXT' and d.GetText() == 'POWER' and d.GetLayer() == pcbnew.F_SilkS: d.SetTextAngleDegrees(0); d.SetPosition(V(152.25, 144.7))
    elif d.GetClass() == 'PCB_TEXT' and d.GetText() == 'BT1 or J3, never both': d.SetText('BT1, J1 or J3: only one')
j1 = b.FindFootprintByReference('J1'); j1.SetDNP(False)               # every board has its JST fitted (user, 22 Dec 2026)
j1.SetField('MPN', 'S2B-PH-K-S; JST-PH is rated 2 A, the IP5306 charges at 2.1 A')
b.FindFootprintByReference('J3').SetField('Description', 'Phoenix screw terminal, battery input next to J1: use only one of BT1, J1 or J3')
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(dst, b)
