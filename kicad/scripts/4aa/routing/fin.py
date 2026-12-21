import pcbnew,sys,re
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM
rpt=open(sys.argv[3]).read()
pts=[]
for blk in re.split(r'\n(?=\[)',rpt):
    if blk.startswith('[via_dangling]') or blk.startswith('[track_dangling]'):
        for m in re.finditer(r'@\(([\d.]+) mm, ([\d.]+) mm\): (Via|Track) \[([^\]]*)\][^\n]*?(?:length ([\d.]+) mm)?\n',blk+'\n'): pts.append((float(m.group(1)),float(m.group(2)),m.group(3),m.group(4),float(m.group(5) or 0)))
n=0; kill=[]
for t in list(b.GetTracks()):
    for x,y,k,net,ln in pts:
        if t.GetNetname()!=net: continue
        if k=='Via' and t.GetClass()=='PCB_VIA' and abs(M(t.GetPosition().x)-x)<0.01 and abs(M(t.GetPosition().y)-y)<0.01: kill.append(t); break
        if k=='Track' and t.GetClass()=='PCB_TRACK' and any(abs(M(q.x)-x)<0.01 and abs(M(q.y)-y)<0.01 for q in (t.GetStart(),t.GetEnd(),t.GetPosition())) and abs(M(t.GetLength())-ln)<0.002: kill.append(t); break
seen=set()
for t in kill:
    if id(t) in seen: continue
    seen.add(id(t)); b.Remove(t); n+=1
print('removed',n)
for r,pads in (('SW1',('M1','M2','1')),('J1',('2',)),('J3',('2',))):
    f=b.FindFootprintByReference(r)
    if f is None or not hasattr(f,'Pads'): continue
    for p in f.Pads():
        if p.GetNumber() in pads: p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(sys.argv[2])
