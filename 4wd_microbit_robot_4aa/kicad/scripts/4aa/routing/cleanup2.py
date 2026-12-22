import sys,os
src=open('/home/user/work/t/fixgnd.py').read().split("edge=b.GetBoardEdgesBoundingBox()")[0]
exec(src)
# remove stitching vias too close to holes
holes=[(p.GetPosition(),max(p.GetDrillSize().x,p.GetDrillSize().y)/2) for f_ in b.GetFootprints() for p in f_.Pads() if p.HasHole()]
tr=[t for t in b.GetTracks() if t.GetClass()=='PCB_TRACK']
n=0
for v in [t for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND']:
    if any((t.GetStart()-v.GetPosition()).EuclideanNorm()<FM(0.01) or (t.GetEnd()-v.GetPosition()).EuclideanNorm()<FM(0.01) for t in tr if t.GetNetname()=='GND'): continue
    if any((v.GetPosition()-c).EuclideanNorm()<r+FM(0.15+0.25+0.3) for c,r in holes): b.Delete(v); n+=1
print('vias near holes removed',n)
for ref,pads in (('SW6',['3']),('SW1',['1','M1','M2'])):
    for p in b.FindFootprintByReference(ref).Pads():
        if p.GetNumber() in pads: p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
filler.Fill(b.Zones())
# orphan GND copper: components without pads
import types
iso,main_isl=analyse()
print('isolated pad clusters',len(iso))
b.Save(sys.argv[2])
