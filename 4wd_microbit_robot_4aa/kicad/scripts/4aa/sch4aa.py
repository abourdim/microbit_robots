import sys,math,uuid,copy,re
sys.path.insert(0,'/home/user/work/4wd_microbit_robot_4aa/kicad/scripts'); import sexp
from sexp import Sym
SRC,DST=sys.argv[1],sys.argv[2]
txt=open(SRC).read().replace('(project "4wd_microbit_robot"','(project "4wd_microbit_robot_4aa"')
T=sexp.parse(txt)
ROOT=[x for x in T if isinstance(x,list) and x[0]=='uuid'][0][1]
def find(e,h): return [x for x in e if isinstance(x,list) and x and x[0]==h]
def prop(s,n):
    for p in find(s,'property'):
        if p[1]==n: return p
def U(): return str(uuid.uuid4())
LS=find(T,'lib_symbols')[0]
libs={s[1]:s for s in find(LS,'symbol')}
def pins_of(lib):
    out=[]
    def walk(e):
        for x in e:
            if isinstance(x,list):
                if x and x[0]=='pin':
                    at=find(x,'at')[0]; out.append((find(x,'number')[0][1],float(at[1]),float(at[2]),float(at[3]) if len(at)>3 else 0))
                else: walk(x)
    walk(lib); return out
def P(v): return round(v,3)
def pin_pos(s):
    lid=find(s,'lib_id')[0][1]; at=find(s,'at')[0]; x,y=float(at[1]),float(at[2]); r=float(at[3]) if len(at)>3 else 0
    mir=find(s,'mirror'); mir=mir[0][1] if mir else None
    res={}
    for num,px,py,a in pins_of(libs[lid]):
        if mir=='x': py=-py; a=(-a)%360
        if mir=='y': px=-px; a=(180-a)%360
        c,sn=round(math.cos(math.radians(r))),round(math.sin(math.radians(r)))
        # lib coords y up; rotate CCW by r in lib space, then flip y
        X=px*c-py*sn; Y=px*sn+py*c
        res[num]=((P(x+X),P(y-Y)),(a+r)%360)
    return res
syms=find(T,'symbol')
REMOVE=set("BT1 J2 U2 U3 L1 Q4 Q5 SW1 R45 R46 R47 R48 R49 C2 R10 R13 R18 R19 C6 C71 C72 C73 C74 C75 C8 C10".split())
rm_syms=[s for s in syms if prop(s,'Reference')[2] in REMOVE]
removed_pts=set()
for s in rm_syms:
    for n,(pt,a) in pin_pos(s).items(): removed_pts.add(pt)
kept_pin_pts={}
for s in syms:
    if s in rm_syms: continue
    lid=find(s,'lib_id')[0][1]
    for n,(pt,a) in pin_pos(s).items(): kept_pin_pts.setdefault(pt,[]).append((s,lid.startswith('power:')))
# wire graph
wires=find(T,'wire')
def wpts(w):
    p=find(find(w,'pts')[0],'xy'); return (P(float(p[0][1])),P(float(p[0][2]))),(P(float(p[1][1])),P(float(p[1][2])))
def on_seg(pt,a,b):
    (x,y),(x1,y1),(x2,y2)=pt,a,b
    if abs((x2-x1)*(y-y1)-(y2-y1)*(x-x1))>1e-6: return False
    return min(x1,x2)-1e-6<=x<=max(x1,x2)+1e-6 and min(y1,y2)-1e-6<=y<=max(y1,y2)+1e-6
labels=find(T,'label')
def lpt(l): at=find(l,'at')[0]; return (P(float(at[1])),P(float(at[2])))
# components via union-find over wires sharing endpoints or touching
parent=list(range(len(wires)))
def f_(i):
    while parent[i]!=i: parent[i]=parent[parent[i]]; i=parent[i]
    return i
W=[wpts(w) for w in wires]
for i in range(len(W)):
    for j in range(i+1,len(W)):
        a,b=W[i]; c,d=W[j]
        if a in (c,d) or b in (c,d) or on_seg(a,c,d) or on_seg(b,c,d) or on_seg(c,a,b) or on_seg(d,a,b): parent[f_(i)]=f_(j)
comps={}
for i in range(len(W)): comps.setdefault(f_(i),[]).append(i)
del_wires=set(); del_pts=set()
for k,idx in comps.items():
    pts=set(); 
    for i in idx: pts|=set(W[i])
    def touches(pset):
        return any(any(on_seg(p,*W[i]) for i in idx) for p in pset)
    hit_rm=touches(removed_pts)
    kept=[p for p in kept_pin_pts if not all(pw for _,pw in kept_pin_pts[p])]
    hit_keep=touches(kept)
    if hit_rm and not hit_keep:
        del_wires|=set(idx); del_pts|=pts
        for i in idx:
            for p in list(kept_pin_pts):
                if on_seg(p,*W[i]): del_pts.add(p)
            for l in labels:
                if on_seg(lpt(l),*W[i]): del_pts.add(lpt(l))
# labels/power directly on removed pins
del_pts|=removed_pts
new=[]
removed_count={'sym':0,'wire':0,'label':0,'pwr':0,'junc':0,'nc':0}
for x in T:
    if isinstance(x,list) and x:
        if x[0]=='symbol' and x in rm_syms: removed_count['sym']+=1; continue
        if x[0]=='symbol' and find(x,'lib_id')[0][1].startswith('power:'):
            pp=[pt for n,(pt,a) in pin_pos(x).items()]
            if pp and pp[0] in del_pts and not any(not pw for s,pw in kept_pin_pts.get(pp[0],[])): removed_count['pwr']+=1; continue
        if x[0]=='wire' and wires.index(x) in del_wires if x[0]=='wire' else False: removed_count['wire']+=1; continue
        if x[0]=='label' and lpt(x) in del_pts: removed_count['label']+=1; continue
        if x[0] in('junction','no_connect'):
            at=find(x,'at')[0]
            if (P(float(at[1])),P(float(at[2]))) in del_pts: removed_count['junc' if x[0]=='junction' else 'nc']+=1; continue
    new.append(x)
T[:]=new
print('removed',removed_count)
# --- net renames on kept parts
syms=find(T,'symbol'); bysref={prop(s,'Reference')[2]:s for s in syms}
labels=find(T,'label'); W=[wpts(w) for w in find(T,'wire')]
def labels_on_pin(ref,pin):
    pt=pin_pos(bysref[ref])[pin][0]
    # follow wires from pin
    reach={pt}; changed=True
    while changed:
        changed=False
        for a,b in W:
            if any(on_seg(p,a,b) for p in reach) and not ({a,b}<=reach): reach|={a,b}; changed=True
    return [l for l in labels if any(lpt(l)==p or any(on_seg(lpt(l),a,b) for a,b in W if a in reach or b in reach) for p in reach)]
def relabel(ref,pin,old,newname):
    ls=[l for l in labels_on_pin(ref,pin) if l[1]==old]
    for l in ls: l[1]=newname
    return len(ls)
print('Q2.3',relabel('Q2','3','BAT_RAW','BAT_F'),'Q2.2',relabel('Q2','2','BAT+','BAT_REV'))
gnd_tmpl=[s for s in syms if find(s,'lib_id')[0][1]=='power:GND'][0]
vsys_tmpl=[s for s in syms if find(s,'lib_id')[0][1]=='power:VCC' and prop(s,'Value')[2]=='VSYS'][0]
pwr_n=[900]
def power_at(tmpl,x,y,rot):
    s=copy.deepcopy(tmpl); pwr_n[0]+=1; ref='#PWR%04d'%pwr_n[0]
    at=find(s,'at')[0]; dx,dy=x-float(at[1]),y-float(at[2])
    def mv(e):
        for z in e:
            if isinstance(z,list):
                if z[0]=='at' and len(z)>=3: z[1]=P(float(z[1])+dx); z[2]=P(float(z[2])+dy)
                mv(z)
    mv(s); at[3]=rot if len(at)>3 else at.append(rot)
    find(s,'uuid')[0][1]=U(); prop(s,'Reference')[2]=ref
    for p in find(s,'pin'): find(p,'uuid')[0][1]=U()
    find(find(find(s,'instances')[0],'project')[0],'path')[0][1]='/'+ROOT
    find(find(find(find(s,'instances')[0],'project')[0],'path')[0],'reference')[0][1]=ref
    T.append(s)
# BAT- labels -> GND symbols
for l in list(find(T,'label')):
    if l[1]=='BAT-':
        x,y=lpt(l); T.remove(l); power_at(gnd_tmpl,x,y,0)
# PWR_BTN / IP_KEY / DW_VCC leftovers
for l in list(find(T,'label')):
    if l[1] in ('PWR_BTN','IP_KEY','DW_VCC'): T.remove(l)
# property updates
def setp(ref,name,val):
    p=prop(bysref[ref],name)
    if p: p[2]=val
    else:
        q=copy.deepcopy(prop(bysref[ref],'Datasheet')); q[1]=name; q[2]=val; bysref[ref].insert(bysref[ref].index(prop(bysref[ref],'Datasheet'))+1,q)
setp('R15','Value','150k'); setp('R15','LCSC','C286598'); setp('R15','MPN','RS-05K154JT, in stock')
setp('J1','Value','4xAA in (JST-PH)'); setp('J1','Footprint','Connector_JST:JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal'); setp('J1','LCSC','C173752'); setp('J1','MPN','JST S2B-PH-K-S side entry, in stock')
# --- new lib symbols
def load_lib(path,name,newname):
    t=sexp.parse(open(path).read()); s=[x for x in t if isinstance(x,list) and x[0]=='symbol' and x[1]==name][0]
    s=copy.deepcopy(s); s[1]=newname
    for sub in find(s,'symbol'): sub[1]=sub[1].replace(name,newname.split(':')[1],1)
    return s
SL='/usr/share/kicad/symbols/' if len(sys.argv)<4 else sys.argv[3]
need={'Device:Fuse':(SL+'Device.kicad_sym','Fuse'),'4wd_camera_robot:SK12D07VG4':('/home/user/work/4wd_microbit_robot_4aa/kicad/kicad_parts/symbols/4wd_camera_robot.kicad_sym','SK12D07VG4')}
for k,(p,n) in need.items():
    if k not in libs: s=load_lib(p,n,k); LS.append(s); libs[k]=s
if 'Regulator_Switching:TPS565208' not in libs:
    s=load_lib(SL+'Regulator_Switching.kicad_sym','TPS562200','Regulator_Switching:TPS565208')
    for sub in find(s,'symbol'): sub[1]=sub[1].replace('TPS562200','TPS565208')
    prop(s,'Value')[2]='TPS565208'; prop(s,'Footprint')[2]='Package_TO_SOT_SMD:SOT-23-6'
    LS.append(s); libs['Regulator_Switching:TPS565208']=s
r_tmpl=bysref['R14']
def add_sym(ref,lid,x,y,value,fp,lcsc,mpn,pinnets,rot=0):
    s=copy.deepcopy(r_tmpl)
    find(s,'lib_id')[0][1]=lid; at=find(s,'at')[0]; at[1],at[2],at[3]=x,y,rot
    find(s,'uuid')[0][1]=U()
    for p in find(s,'property'):
        pa=find(p,'at')[0]; pa[1],pa[2],pa[3]=x,y,0
    prop(s,'Reference')[2]=ref; find(prop(s,'Reference'),'at')[0][1:4]=[x+3.0,y-1.27,0]; find(prop(s,'Reference'),'effects')[0].append([Sym('justify'),Sym('left')])
    prop(s,'Value')[2]=value; find(prop(s,'Value'),'at')[0][1:4]=[x+3.0,y+1.27,0]; find(prop(s,'Value'),'effects')[0].append([Sym('justify'),Sym('left')])
    prop(s,'Footprint')[2]=fp; prop(s,'LCSC')[2]=lcsc; prop(s,'MPN')[2]=mpn
    for p in find(s,'pin'): s.remove(p)
    ins=find(s,'instances')[0]; idx=s.index(ins)
    tmp={'lib_id':lid}
    for num,px,py,a in pins_of(libs[lid]):
        s.insert(idx,[Sym('pin'),num,[Sym('uuid'),U()]]); idx+=1
    pth=find(find(ins,'project')[0],'path')[0]; pth[1]='/'+ROOT; find(pth,'reference')[0][1]=ref
    T.append(s)
    for num,(pt,a) in pin_pos(s).items():
        n=pinnets.get(num)
        if not n: continue
        out=(a+180)%360
        if n=='GND': power_at(gnd_tmpl,pt[0],pt[1],{270:0,90:180,0:90,180:270}[out])
        elif n=='VSYS': power_at(vsys_tmpl,pt[0],pt[1],{90:0,270:180,0:270,180:90}[out])
        elif n=='NC':
            T.append([Sym('no_connect'),[Sym('at'),pt[0],pt[1]],[Sym('uuid'),U()]])
        else:
            just={0:'left',180:'right',90:'left',270:'right'}[out]
            T.append([Sym('label'),n,[Sym('at'),pt[0],pt[1],out],[Sym('effects'),[Sym('font'),[Sym('size'),1.27,1.27]],[Sym('justify'),Sym(just),Sym('bottom')]],[Sym('uuid'),U()]])
R='Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder'; C='Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder'
X0,Y0=599.44,48.26; dx=17.78
add_sym('F1','Device:Fuse',X0,Y0,'4A fast','Fuse:Fuse_1206_3216Metric_Pad1.42x1.75mm_HandSolder','C206971','Littelfuse 0440004.WR, buy',{'1':'BAT_RAW','2':'BAT_F'})
add_sym('Q4','Transistor_FET:AO3401A',X0+dx,Y0,'AO3401A','Package_TO_SOT_SMD:SOT-23_Handsoldering','C347476','AO3401A, in stock',{'1':'PWR_G','2':'BAT_REV','3':'BAT+'})
add_sym('R10','Device:R',X0+2*dx,Y0,'10k',R,'C2930231','in stock',{'1':'BAT_REV','2':'PWR_G'})
add_sym('SW1','4wd_camera_robot:SK12D07VG4',X0+3*dx,Y0,'POWER slide','4wd_camera_robot:SK12D07VG4','C393937','SK12D07VG4, in stock',{'COM':'PWR_G','1':'GND','2':'NC','M1':'GND','M2':'GND'})
Y1=Y0+27.94
add_sym('U2','Regulator_Switching:TPS565208',X0+5.08,Y1,'TPS565208','Package_TO_SOT_SMD:SOT-23-6_Handsoldering','C2650336','TI TPS565208DDCR, in stock',{'3':'BAT+','5':'BUCK_EN','1':'GND','2':'BUCK_SW','6':'BUCK_BST','4':'BUCK_FB'})
add_sym('C73','Device:C',X0+2*dx,Y1,'100nF',C,'C314285','in stock',{'1':'BUCK_BST','2':'BUCK_SW'})
add_sym('L1','Device:L',X0+3*dx,Y1,'4.7µH SRP7028A','Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm','C840529','Bourns SRP7028A-4R7M, in stock',{'1':'BUCK_SW','2':'VSYS'})
Y2=Y1+25.4
for i,(ref,val,lc,mpn,a,b_) in enumerate([('C2','22µF 25V','C45783','in stock','BAT+','GND'),('C6','22µF 25V','C45783','in stock','BAT+','GND'),('R19','100k','C149504','in stock','BAT+','BUCK_EN'),
     ('R13','51k','C325782','in stock','VSYS','BUCK_FB'),('R18','9.1k','C325830','in stock','BUCK_FB','GND'),('C71','22µF 10V','C29277','in stock','VSYS','GND'),('C72','22µF 10V','C29277','in stock','VSYS','GND')]):
    add_sym(ref,'Device:R' if ref[0]=='R' else 'Device:C',X0+i*12.7,Y2,val,R if ref[0]=='R' else C,lc,mpn,{'1':a,'2':b_})

# --- ERC fixes
for l in find(T,'label'):
    if lpt(l)==(492.76,35.56): l[1]='BAT_RAW'          # J1 pin 1 is the raw pack input
    if l[1] in('PB_SDA','PB_SCL'):
        x,y=lpt(l); T.remove(l); T.append([Sym('no_connect'),[Sym('at'),x,y],[Sym('uuid'),U()]])
for s_ in list(find(T,'symbol')):
    r_=prop(s_,'Reference')[2]; at=find(s_,'at')[0]
    if r_ in('#FLG03',) or (find(s_,'lib_id')[0][1]=='power:GND' and (float(at[1]),float(at[2]))==(222.25,504.19)): T.remove(s_)
    if find(s_,'lib_id')[0][1]=='power:VBUS' and (float(at[1]),float(at[2]))==(242.57,504.19):
        T.remove(s_); power_at(vsys_tmpl,242.57,504.19,180)
T.append([Sym('label'),'BAT+',[Sym('at'),201.93,504.19,180],[Sym('effects'),[Sym('font'),[Sym('size'),1.27,1.27]],[Sym('justify'),Sym('right'),Sym('bottom')]],[Sym('uuid'),U()]])
for t in find(T,'text'):
    if t[1].startswith('IP5306-I2C at I'): t[1]='PCA9546 channel 2 is free on the 4xAA board (it was the IP5306 power bank on the LiPo board).'

# Q2 drain is BAT_F (fuse out), not wired to J1; R5 senses BAT+ after the switch
drop={((492.76,35.56),(530.86,35.56)),((530.86,45.72),(530.86,35.56)),((538.48,40.64),(538.48,58.42)),((530.86,58.42),(538.48,58.42)),((530.86,55.88),(530.86,58.42))}
for w in list(find(T,'wire')):
    if wpts(w) in drop or tuple(reversed(wpts(w))) in drop: T.remove(w)
def lab(n,x,y,a,j):
    T.append([Sym('label'),n,[Sym('at'),x,y,a],[Sym('effects'),[Sym('font'),[Sym('size'),1.27,1.27]],[Sym('justify'),Sym(j),Sym('bottom')]],[Sym('uuid'),U()]])
lab('BAT_F',530.86,45.72,90,'left'); lab('BAT+',541.02,43.18,90,'left')
# notes
rep={'18650 cell':'4 x AA holder BT1 (board-only footprint, BH-AA-B5BJ008 C5290187) plugs into J1',
 'Battery, IP5306-I2C power bank, protection':'4 x AA input: fuse F1 (bottom side), reverse block Q2, power switch Q4 + SW1, 5 V buck U2 TPS565208',
 'DW01A protection':'', 'Power button SW1 (IP5306 KEY)':'', 'USB-C charge-only port (the micro:bit has its own USB)':'',
 'Motor power switch, power button and 3.3 V LDO':'Motor power switch and 3.3 V LDO'}
for t in list(find(T,'text')):
    if t[1] in rep:
        if rep[t[1]]=='': T.remove(t)
        else: t[1]=rep[t[1]]
    else:
        t[1]=t[1].replace('5 V from the IP5306','5 V from the TPS565208 buck').replace('= 2.4 A, the whole IP5306 output','= 2.4 A (the TPS565208 gives 5 A, the AA cells much less)')
T.append([Sym('text'),'4xAA power (21 Dec 2026): J1 -> F1 4 A -> Q2 reverse block -> Q4 main switch (SW1 pulls its gate to GND = ON) -> BAT+ 4.4-6.4 V\\nBAT+ -> U2 TPS565208 + L1 4.7 uH -> VSYS 5 V (R13/R18 51k/9.1k = 5.02 V). Below ~5.4 V in, VSYS follows the pack.\\nBAT_SENSE: R5 470k / R15 150k (6.4 V -> 1.55 V on ADS7830 CH6).',[Sym('exclude_from_sim'),Sym('no')],[Sym('at'),599.44,40.64,0],[Sym('effects'),[Sym('font'),[Sym('size'),1.27,1.27]],[Sym('justify'),Sym('left'),Sym('bottom')]],[Sym('uuid'),U()]])
open(DST,'w').write(sexp.dump(T)+'\n')
print('ok')
