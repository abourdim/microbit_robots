import pcbnew
b=pcbnew.LoadBoard('4wd_microbit_robot_4aa.kicad_pcb')
u=b.FindFootprintByReference('U1')
for p in u.Pads():
    if p.GetDrillSize().x>pcbnew.FromMM(1): p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard('4wd_microbit_robot_4aa.kicad_pcb',b)
