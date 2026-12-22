import pcbnew,sys,json
b=pcbnew.LoadBoard(sys.argv[1])
names=set(json.load(open(sys.argv[3]))) | {'BATTERY IN'}
for g in json.load(open('regroup.json'))['groups']: names.add(g[0])
n=0
for d in list(b.GetDrawings()):
    if d.GetLayer()!=pcbnew.F_SilkS: continue
    if (isinstance(d,pcbnew.PCB_TEXT) and d.GetText() in names) or (not isinstance(d,pcbnew.PCB_TEXT) and d.GetShape()==pcbnew.SHAPE_T_RECT): b.Delete(d); n+=1
print('deleted',n); b.Save(sys.argv[2])
