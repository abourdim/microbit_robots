# schematic: slide switch instead of the power button (run once on the committed file)
import re,uuid,json
import sys; P=sys.argv[1]  # 2wd_microbit_robot_1s.kicad_sch, changed in place
s=open(P).read(); t2=open(sys.argv[2]).read()
U=lambda k:str(uuid.uuid5(uuid.NAMESPACE_URL,'1s-switch/'+k))
def span(s,ref):
  i=s.index('"Reference" "%s"'%ref); a=s.rfind('\n\t(symbol',0,i); return a,s.index('\n\t)',i)+3
def blk(ref,s=s): a,e=span(s,ref); return s[a:e]
out=[]; IDS={}; npw=[900]
def clone(src,ref,x,y,fields={},text=None):
  b=text or blk(src); old=re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+) ([\d.]+)\)',b); ox,oy=float(old[1]),float(old[2])
  b=re.sub(r'\(at ([-\d.]+) ([-\d.]+) ([\d.]+)\)',lambda m:'(at %g %g %s)'%(round(float(m[1])-ox+x,3),round(float(m[2])-oy+y,3),m[3]),b)
  n=[0]
  def u(m): n[0]+=1; return '(uuid "%s")'%U(ref+'/%d'%n[0])
  b=re.sub(r'\(uuid "[^"]*"\)',u,b); IDS[ref]=U(ref+'/1')
  b=b.replace('"Reference" "%s"'%src,'"Reference" "%s"'%ref).replace('(reference "%s")'%src,'(reference "%s")'%ref)
  for k,v in fields.items(): b,c=re.subn(r'(\(property "%s" )"[^"]*"'%k,lambda m:m[1]+json.dumps(v,ensure_ascii=False),b); assert c==1,(ref,k)
  out.append(b)
def lab(n,x,y,a=0):
  j={0:'left bottom',90:'left bottom',180:'right bottom',270:'right bottom'}[a]
  out.append('\n\t(label "%s"\n\t\t(at %g %g %d)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify %s)\n\t\t)\n\t\t(uuid "%s")\n\t)'%(n,x,y,a,j,U('lab%s%g%g'%(n,x,y))))
def pw(kind,x,y,up=False):
  src={'GND':'#PWR0341','VSYS':'#PWR0344'}[kind]; npw[0]+=1; clone(src,'#PWR0%d'%npw[0],x,y)
  if up: out[-1]=re.sub(r'(\n\t\t\(at [-\d.]+ [-\d.]+) [\d.]+\)',r'\1 180)',out[-1],count=1)
assert '"#PWR0901"' not in s and '"Q9"' not in s and '"R51"' not in s and '"C79"' not in s
# switch
sw=blk('SW1',t2); proj=re.search(r'\(project "([^"]*)"\s*\(path "([^"]*)"',blk('R49')); sw=re.sub(r'\(project "[^"]*"\s*\(path "[^"]*"',lambda m:'(project "%s"\n\t\t\t\t(path "%s"'%proj.groups(),sw)
clone('SW1','SW1',861.06,50.8,{'Description':'On/off slide switch, rear edge; carries only a control signal'},sw)
out[-1]=out[-1]
for n_,y_ in(('Reference',40.64),('Value',60.96)): out[-1]=re.sub(r'(\(property "%s" "[^"]*"\s*\(at )[-\d.]+ [-\d.]+'%n_,lambda m:m[1]+('850.9 %g'%(y_)),out[-1],count=1)
lab('BAT+',858.52,43.18,90); pw('GND',863.6,43.18,True); lab('SW_ON',861.06,55.88,270)
# one KEY pulse at switch-on
clone('C77','C80',876.3,50.8,{'Description':'KEY pulse at switch-on'}); lab('SW_ON',876.3,46.99,90); lab('KEY_PULSE',876.3,54.61,270)
clone('R8','R53',889,50.8); lab('KEY_PULSE',889,46.99,90); pw('GND',889,54.61)
clone('Q3','Q11',914.4,50.8,{'Description':'presses KEY once at switch-on'}); lab('KEY_PULSE',909.32,50.8,180); lab('PWR_BTN',916.94,45.72,90); pw('GND',916.94,55.88)
# 5 V switch
clone('Q1','Q9',861.06,88.9,{'Description':'5 V rail switch (VSYS)'}); lab('V5_GATE',855.98,88.9,180); lab('V5_RAW',863.6,93.98,270); pw('VSYS',863.6,83.82)
clone('R8','R51',878.84,88.9); lab('V5_RAW',878.84,85.09,90); lab('V5_GATE',878.84,92.71,270)
c100=blk('C49'); print(re.findall(r'\(property "(\w+)" "([^"]*)"',c100))
clone('C49','C79',889,88.9,{'Description':'soft start of VSYS'}); pw('VSYS',889,85.09); lab('V5_GATE',889,92.71,270)
clone('R50','R52',899.16,88.9); lab('V5_GATE',899.16,85.09,90); lab('V5_SW',899.16,92.71,270)
clone('Q3','Q10',916.94,88.9,{'Description':'turns Q9 on'}); lab('SW_ON',911.86,88.9,180); lab('V5_SW',919.48,83.82,90); pw('GND',919.48,93.98)
for i,r in enumerate(('R54','R55','R56')):
  x=927.1+i*7.62; clone('R8',r,x,88.9,{'Value':'330 Ω','LCSC':'C17630','MPN':'0805W8F3300T5E 1 %, in stock','Description':'minimum load, keeps the IP5306 awake'}); pw('VSYS',x,85.09); pw('GND',x,92.71)
lab('V5_RAW',685.8,40.64,0)
fl=re.search(r'"Reference" "(#FLG\d+)"',s).group(1); clone(fl,'#FLG0901',943.61,45.72); pw('VSYS',943.61,45.72,True)
# remove the old button with its two connections, and the VSYS symbol on the IP5306 output
a,e=span(s,'SW1'); s=s[:a]+s[e:]
a,e=span(s,'#PWR0344'); s=s[:a]+s[e:]
a=s.index('\n\t(label "PWR_BTN"\n\t\t(at 855.98 35.56'); s=s[:a]+s[s.index('\n\t)',a)+3:]
m=[r for r in set(re.findall(r'"Reference" "(#PWR\d+)"',s)) if re.search(r'\n\t\t\(at 866\.14 35\.56',blk(r,s))]; print('gnd of the button',m); assert len(m)==1
a,e=span(s,m[0]); s=s[:a]+s[e:]
# library symbol
def lib(t,n): i=t.index('\n\t\t(symbol "%s"'%n); return i,t[i:t.index('\n\t\t)',i)+4]
if '\n\t\t(symbol "4wd_camera_robot:SK12D07VG4"' not in s:
  i=s.index('\n\t(lib_symbols')+len('\n\t(lib_symbols'); s=s[:i]+lib(t2,'4wd_camera_robot:SK12D07VG4')[1]+s[i:]
if '(lib_id "Switch:SW_Push")' not in s: i,b=lib(s,'Switch:SW_Push'); s=s[:i]+s[i+len(b):]
# frame and notes
a=s.index('(start 841.26 25'); q=s.index('(end 892.96 50',a); s=s[:q]+s[q:].replace('(end 892.96 50','(end 950.66 120.09',1)
def rep(o,n):
  global s
  assert s.count(o)==1,(o,s.count(o)); s=s.replace(o,n)
rep('"Power button SW1 (IP5306 KEY)"','"On/off slide switch SW1 (5 V rail and IP5306 KEY)"')
rep('Motor power switch, power button and 3.3 V LDO','Motor power switch, on/off switch and 3.3 V LDO')
rep('KEY to POWER button SW1','KEY pulse from Q11'); rep('5 V 2.4 A boost to VSYS','5 V 2.4 A boost to V5_RAW')
rep('Its registers reset at every power-up: the micro:bit sets SYS_CTL0 (0x00) bit 1 so the\\n5 V boost stays on at light load (else it turns off below ~45 mA after 32 s).','Do not set SYS_CTL0 (0x00) bit 1 (boost always on): with SW1 off the chip must reach standby.\\nIt turns off below ~45 mA after 32 s; R54-R56 keep the load above that while SW1 is on.')
rep('POWER button SW1 on KEY: short press = on, two presses within 1 s = off. INT not used.','Q11 gives one short KEY press each time SW1 is switched on. INT not used.')
note='SW1 on: Q10 turns Q9 on (V5_RAW to VSYS, soft start R52 + C79) and C80 + R53 make Q11\\npress KEY once for about 0.5 to 0.8 s.\\nSW1 off: VSYS and 3.3 V are cut, MOT_EN falls and Q1 cuts the motors;\\nthe IP5306 goes to standby after 32 s.\\nThe IP5306 stays on the cell, so USB-C charges with SW1 on or off.\\nSW1 carries only microamps (rated 0.3 A).\\nIf the 5 V has stopped, slide SW1 off, wait 2 s, then on\\n(two quick off-on moves count as a double press = off).'
i=s.index('\n\t(text "KEY pulse from Q11"'); T=s[i:s.index('\n\t)',i)+3]; T=T.replace('KEY pulse from Q11',note); T=re.sub(r'\(at [^)]*\)','(at 843.26 118.11 0)',T,count=1); T=re.sub(r'\(uuid "[^"]*"\)','(uuid "%s")'%U('note'),T); out.append(T)
i=s.index('\n\t(sheet_instances'); s=s[:i]+''.join(out)+s[i:]
open(P,'w').write(s); json.dump(IDS,open(sys.argv[3],'w'))
