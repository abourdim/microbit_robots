import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
masks=[d.GetEffectiveShape() for d in b.GetDrawings() if d.GetLayer()==pcbnew.B_Mask]
n=0
for t in list(b.GetTracks()):
    if t.IsOnLayer(pcbnew.B_Cu) and t.GetNetname()!='GND':
        s=t.GetEffectiveShape(pcbnew.B_Cu)
        if any(m.Collide(s,0) for m in masks): print('rip',t.GetNetname(),t.GetClass()); b.Delete(t); n+=1
b.Save(sys.argv[2]); print('ripped',n)
