import pcbnew,sys,math
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
ref,pn=sys.argv[3].split('.')
f=b.FindFootprintByReference(ref); pad=[p for p in f.Pads() if p.GetNumber()==pn][0]
gnd=pad.GetNet(); P=pad.GetPosition()
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
zb=[z for z in b.Zones() if z.GetNetname()=='GND' and z.IsOnLayer(pcbnew.B_Cu)]
def obst(L):
    out=[]
    for t in b.GetTracks():
        if t.GetNetCode()!=gnd.GetNetCode() and t.IsOnLayer(L): out.append(t.GetEffectiveShape(L))
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode()!=gnd.GetNetCode() and p.IsOnLayer(L): out.append(p.GetEffectiveShape(L))
            if p.HasHole(): out.append(p.GetEffectiveHoleShape())
    return out
OF,OB=obst(pcbnew.F_Cu),obst(pcbnew.B_Cu)
best=None
import itertools
EX=float(sys.argv[4]) if len(sys.argv)>4 else 0.0
stat=[0,0,0]
cands=sorted([(dx/10,dy/10) for dx in range(-60,61,2) for dy in range(-60,61,2) if 0.6<=math.hypot(dx/10,dy/10)<=6],key=lambda d:math.hypot(*d))
for r in [0]:
    for dx,dy in cands:
        q=V(P.x+FM(dx),P.y+FM(dy))
        via=pcbnew.SHAPE_SEGMENT(q,q,FM(0.6)); K=V(P.x+FM(EX),P.y); seg=pcbnew.SHAPE_SEGMENT(K,q,FM(0.25)); seg0=pcbnew.SHAPE_SEGMENT(P,K,FM(0.25))
        if any(via.Collide(o,FM(0.2)) for o in OF+OB): stat[0]+=1; continue
        if any(seg.Collide(o,FM(0.2)) or seg0.Collide(o,FM(0.2)) for o in OF): stat[1]+=1; continue
        # bottom fill present at via
        if not any(z.GetFilledPolysList(pcbnew.B_Cu).Contains(q) for z in zb): stat[2]+=1; continue
        best=q; break
    if best: break
print(stat,'via at',best and (M(best.x),M(best.y)))
if best:
    K=V(P.x+FM(EX),P.y)
    if EX:
        t0=pcbnew.PCB_TRACK(b); t0.SetStart(P); t0.SetEnd(K); t0.SetWidth(FM(0.25)); t0.SetLayer(pcbnew.F_Cu); t0.SetNet(gnd); b.Add(t0)
    t=pcbnew.PCB_TRACK(b); t.SetStart(K); t.SetEnd(best); t.SetWidth(FM(0.25)); t.SetLayer(pcbnew.F_Cu); t.SetNet(gnd); b.Add(t)
    v=pcbnew.PCB_VIA(b); v.SetPosition(best); v.SetWidth(FM(0.6)); v.SetDrill(FM(0.3)); v.SetNet(gnd); b.Add(v)
    b.Save(sys.argv[2])
