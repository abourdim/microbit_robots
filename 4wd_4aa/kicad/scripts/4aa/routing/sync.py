import pcbnew,sys,xml.etree.ElementTree as E,collections
b=pcbnew.LoadBoard(sys.argv[1]); r=E.parse(sys.argv[3]).getroot()
refs=[c.get('ref') for c in r.iter('comp')]
dup=[k for k,v in collections.Counter(refs).items() if v>1]; unann=[x for x in refs if '?' in x]
print('components',len(refs),'duplicates',dup,'unannotated',unann)
fps={f.GetReference():f for f in b.GetFootprints()}
ch=0
for c in r.iter('comp'):
    ref=c.get('ref'); f=fps.get(ref)
    if f is None: print('missing on pcb',ref); continue
    val=c.findtext('value'); fp=c.findtext('footprint')
    if fp and f.GetFPIDAsString()!=fp: print('footprint differs',ref,f.GetFPIDAsString(),fp)
    if val and f.GetValue()!=val: print('value',ref,f.GetValue(),'->',val); f.SetValue(val); ch+=1
    for fl in c.iter('field'):
        n=fl.get('name'); t=fl.text or ''
        if n in ('LCSC','MPN'):
            cur=f.GetFieldText(n) if f.HasFieldByName(n) else None
            if cur!=t:
                print(n,ref,cur,'->',t)
                if f.HasFieldByName(n): f.GetFieldByName(n).SetText(t)
                else:
                    nf=pcbnew.PCB_FIELD(f,len(list(f.GetFields())),n); nf.SetText(t); nf.SetVisible(False); nf.SetLayer(pcbnew.F_Fab); f.AddField(nf)
                ch+=1
extra=[x for x in fps if x not in refs and not x.startswith(('H','G','kibuzzard','REF'))]
print('on pcb only',extra[:20]); print('changed',ch); b.Save(sys.argv[2])
