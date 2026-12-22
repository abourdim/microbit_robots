import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM
FULL={'/BAT_RAW','/PWR_G','/BAT_F'}
sh=[]
for r in ('J3','J1','SW1','C16','F1'):
    f=b.FindFootprintByReference(r)
    for p in f.Pads():
        for L in (pcbnew.F_Cu,pcbnew.B_Cu):
            if p.IsOnLayer(L): sh.append((L,p.GetNetname(),p.GetEffectiveShape(L)))
        if p.HasHole(): sh.append((None,p.GetNetname(),p.GetEffectiveHoleShape()))
nets=set(); n=0
for t in list(b.GetTracks()):
    bb=t.GetBoundingBox(); kill=False
    if M(bb.GetBottom())>152.0 and 99<M(bb.GetLeft())<166: kill=True
    if t.GetNetname() in FULL: kill=True
    if not kill:
        for L,net,s in sh:
            if L is not None and not t.IsOnLayer(L): continue
            if t.GetEffectiveShape(L if L is not None else pcbnew.F_Cu).Collide(s,FM(0.3)) and (net!=t.GetNetname() or L is None):
                kill=True; break
    if kill:
        if t.GetNetname() not in FULL and t.GetNetname()!='GND': nets.add(t.GetNetname())
        b.Remove(t); n+=1
print('ripped',n,sorted(nets))
open('rip3_nets.txt','w').write('\n'.join(sorted(nets)))
b.Save(sys.argv[2])
