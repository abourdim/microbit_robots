import pcbnew
b=pcbnew.LoadBoard('4wd_microbit_robot_4aa.kicad_pcb')
old=b.FindFootprintByReference('U1')
new=pcbnew.FootprintLoad('kicad_parts/footprints/4wd_camera_robot.pretty','microbit_V2_rings_M3')
new.SetFPID(old.GetFPID())
b.Add(new)
new.SetOrientation(old.GetOrientation()); new.SetPosition(old.GetPosition())
if old.IsFlipped(): new.Flip(new.GetPosition(), False)
nets={p.GetNumber():p.GetNet() for p in old.Pads()}
for p in new.Pads(): p.SetNet(nets[p.GetNumber()])
for f in old.GetFields():
    nf=new.GetFieldByName(f.GetName())
    if nf is None:
        nf=pcbnew.PCB_FIELD(new,len(list(new.GetFields())),f.GetName()); new.Add(nf)
    nf.SetText(f.GetText()); nf.SetVisible(f.IsVisible()); nf.SetLayer(f.GetLayer()); nf.SetPosition(f.GetPosition())
    nf.SetTextSize(f.GetTextSize()); nf.SetTextThickness(f.GetTextThickness()); nf.SetTextAngle(f.GetTextAngle())
new.SetPath(old.GetPath()); new.SetSheetname(old.GetSheetname()); new.SetSheetfile(old.GetSheetfile())
new.SetLocked(old.IsLocked()); new.SetAttributes(old.GetAttributes())
b.Remove(old)
pcbnew.SaveBoard('4wd_microbit_robot_4aa.kicad_pcb',b)
print('ok')
