import pcbnew,sys,json
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
moves=json.loads(sys.argv[3])  # {ref:[x,y]}
for z in b.Zones(): z.UnFill()
TR=list(b.GetTracks())
for ref,(x,y) in moves.items():
    f=b.FindFootprintByReference(ref); p=f.GetPosition(); d=V(FM(x)-p.x,FM(y)-p.y)
    pads=[(pd.GetEffectiveShape(pd.GetPrincipalLayer()),pd.GetNetname()) for pd in f.Pads()]
    n=0
    for t in TR:
        if t.GetClass()=='PCB_VIA': continue
        for which in ('S','E'):
            q=t.GetStart() if which=='S' else t.GetEnd()
            if any(net==t.GetNetname() and sh.Collide(q,0) for sh,net in pads):
                nq=V(q.x+d.x,q.y+d.y)
                (t.SetStart if which=='S' else t.SetEnd)(nq); n+=1
    f.SetPosition(V(FM(x),FM(y))); print(ref,'moved',round(M(d.x),3),round(M(d.y),3),'ends',n)
b.Save(sys.argv[2])
