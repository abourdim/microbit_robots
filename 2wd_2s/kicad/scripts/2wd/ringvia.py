"""add the vias of the library footprint microbit_V2_rings_M3 to U1: ringvia.py in.kicad_pcb out.kicad_pcb lib.pretty (KiCad python)"""
import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM
lib=pcbnew.FootprintLoad(sys.argv[3],'microbit_V2_rings_M3')
u=b.FindFootprintByReference('U1')
if any(p.GetDrillSize().x<pcbnew.FromMM(1) for p in u.Pads()): raise SystemExit('already has vias')
nets={p.GetNumber():p.GetNet() for p in u.Pads()}
n=0
for lp in lib.Pads():
    if lp.GetDrillSize().x>=pcbnew.FromMM(1): continue
    np_=pcbnew.PAD(u); np_.SetNumber(lp.GetNumber()); np_.SetShape(pcbnew.PAD_SHAPE_CIRCLE); np_.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    np_.SetSize(lp.GetSize()); np_.SetDrillSize(lp.GetDrillSize()); np_.SetLayerSet(lp.GetLayerSet())
    np_.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    u.Add(np_); np_.SetFPRelativePosition(lp.GetFPRelativePosition()); np_.SetNet(nets[lp.GetNumber()]); n+=1
print('added',n)
for p in u.Pads():
    if p.GetDrillSize().x<pcbnew.FromMM(1) and p.GetNumber()=='5': print(round(M(p.GetPosition().x),2),round(M(p.GetPosition().y),2),p.GetNetname())
for t in list(b.GetTracks()):  # older vias inside a ring: too close to the new ones, and no longer needed
    if t.GetClass()=='PCB_VIA' and any(p.GetDrillSize().x>pcbnew.FromMM(1) and p.GetNet().GetNetCode()==t.GetNetCode() and (t.GetPosition()-p.GetPosition()).EuclideanNorm()<p.GetSize().x/2 for p in u.Pads()):
        print('old via removed',round(M(t.GetPosition().x),2),round(M(t.GetPosition().y),2)); b.Delete(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[2],b)
