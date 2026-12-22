import pcbnew,sys,xml.etree.ElementTree as E
src,ses,netxml,dst=sys.argv[1:5]
b=pcbnew.LoadBoard(src)
if ses!='-': print('ses',pcbnew.ImportSpecctraSES(b,ses))
r=E.parse(netxml).getroot(); sch={}
for n in r.iter('net'):
    for x in n.iter('node'): sch[(x.get('ref'),x.get('pin'))]=n.get('name')
for c in r.iter('comp'):
    f=b.FindFootprintByReference(c.get('ref')); f.SetPath(pcbnew.KIID_PATH('/'+[t.text for t in c.iter('tstamps')][0]))
ren={}
for f in b.GetFootprints():
    for p in f.Pads():
        k=(f.GetReference(),p.GetNumber())
        if k in sch and p.GetNetname() and p.GetNetname()!=sch[k]: ren[p.GetNetname()]=sch[k]
for old,new in ren.items(): b.FindNet(old).SetNetname(new); print('rename',old,new)
f=b.FindFootprintByReference('J1')
for t in f.GetFields():
    if t.GetName()!='Reference': t.SetVisible(False)
for z in b.Zones(): print(z.GetZoneName(),[b.GetLayerName(l) for l in z.GetLayerSet().Seq()])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(dst)
