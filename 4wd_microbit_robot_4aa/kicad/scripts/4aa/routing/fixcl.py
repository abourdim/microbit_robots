import pcbnew,sys,re
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM
for t in b.GetTracks():
    if t.GetNetname()=='/BAT_SENSE' and t.GetClass()!='PCB_VIA' and t.GetWidth()>FM(0.3): t.SetWidth(FM(0.25))
txt=open(sys.argv[3]).read()
blocks=re.findall(r'\[clearance\]: Clearance violation \( clearance ([\d.]+) mm; actual ([\d.]+) mm\)\n(.*?)\n(?=\[|\Z)',txt,re.S)
def find(x,y,net,L,layer):
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA' or t.GetNetname()!=net or t.GetLayerName()!=layer: continue
        p=t.GetPosition() if False else None
        s,e=t.GetStart(),t.GetEnd()
        if abs(M(t.GetLength())-L)<0.002:
            # DRC position is a point on the track; check distance to segment
            import math
            ax,ay,bx,by=M(s.x),M(s.y),M(e.x),M(e.y)
            dx,dy=bx-ax,by-ay; l2=dx*dx+dy*dy or 1e-9
            u=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/l2)); d=math.hypot(ax+u*dx-x,ay+u*dy-y)
            if d<0.05: return t
for need,act,body in blocks:
    deficit=float(need)-float(act)+0.01
    items=re.findall(r'@\(([\d.]+) mm, ([\d.]+) mm\): Track \[(.*?)\] on (\S+), length ([\d.]+) mm',body)
    ts=[(find(float(x),float(y),n,float(L),ly),n) for x,y,n,ly,L in items]
    ts=[(t,n) for t,n in ts if t]
    if not ts: print('nofind',body[:80]); continue
    t,n=max(ts,key=lambda a:a[0].GetWidth())
    w=M(t.GetWidth()); nw=round(w-2*deficit,3)
    if n=='/BAT_SENSE': print('skip sense'); continue
    if nw< (0.3 if w>0.3 else 0.15): print('toonarrow',n,w,nw); continue
    t.SetWidth(FM(nw)); print('shrink',n,w,'->',nw)
b.Save(sys.argv[2])
