import pcbnew,sys
M=pcbnew.ToMM; FM=pcbnew.FromMM
cur=pcbnew.LoadBoard(sys.argv[1]); es=pcbnew.LoadBoard(sys.argv[3]); EST=list(es.GetTracks())
moved=sys.argv[4].split(',')
K={'GND'}|set(sys.argv[5].split(',') if len(sys.argv)>5 else [])
for f in cur.GetFootprints():
    if f.GetReference() in moved:
        for p in f.Pads(): K.add(p.GetNetname())
K-=set(sys.argv[6].split(',')) if len(sys.argv)>6 else set()
def sig(b):
    d={}
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA': k=('v',round(M(t.GetPosition().x),2),round(M(t.GetPosition().y),2))
        else: k=(t.GetLayerName(),)+tuple(sorted([(round(M(t.GetStart().x),2),round(M(t.GetStart().y),2)),(round(M(t.GetEnd().x),2),round(M(t.GetEnd().y),2))]))
        d.setdefault(t.GetNetname(),set()).add(k)
    return d
a,b=sig(cur),sig(es)
CT=list(cur.GetTracks())
C=sorted(n for n in set(a)|set(b) if n not in K and a.get(n)!=b.get(n))
print('keep',sorted(K)); print('changed',len(C),C)
for z in cur.Zones(): z.UnFill()
for t in CT:
    if t.GetNetname() in C: cur.Remove(t)
k=0
for t in EST:
    n=t.GetNetname()
    if n in C:
        c=t.Duplicate(); c.SetParent(cur); c.SetNet(cur.FindNet(n)); cur.Add(c); k+=1
print('copied',k)
open('resall_nets.txt','w').write('\n'.join(C))
cur.Save(sys.argv[2])
