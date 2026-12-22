"""SW1 12x12 push button -> SK12D07VG4 slide switch, in the schematic: sch_rear.py in.kicad_sch out.kicad_sch"""
import sys, re
s = open(sys.argv[1]).read()
i = s.index('(property "Reference" "SW1"'); i = s.rindex('(symbol', 0, i)
j = s.index('(wire', i); b = s[i:j]
def sub(a, c, n=1):
    global b
    assert a in b, a
    b = b.replace(a, c, n)
sub('(lib_id "Switch:SW_Push")', '(lib_id "4wd_camera_robot:SK12D07VG4")')
sub('(at 612.14 55.88 0)', '(at 612.14 60.96 0)')
sub('"POWER 12x12"', '"POWER slide"')
sub('"Button_Switch_THT:SW_PUSH-12mm_Wuerth-430476085716"', '"4wd_camera_robot:SK12D07VG4"')
sub('"POWER: 12x12 push button, pressed in = ON (use a self-locking 12x12)"', '"main power slide switch, rear edge (carries gate current only)"')
sub('"C17702627"', '"C393937"')
sub('"DEALON TC-1212DR-9.5H 12x12 THT (option A)"', '"SK12D07VG4, in stock"')
sub('(at 615.95 54.61 0)', '(at 618.49 59.69 0)'); sub('(at 615.95 57.15 0)', '(at 618.49 62.23 0)')
m = re.search(r'\(pin "2"\s*\(uuid "[^"]+"\)\s*\)', b)
b = b[:m.end()] + '\n\t\t(pin "COM"\n\t\t\t(uuid "5e1f8a52-7c1d-4b0e-9a34-2d6c1f0b7e11")\n\t\t)' + b[m.end():]
s = s[:i] + b + s[j:]
# pins at (609.6, 53.34)=1, (614.68, 53.34)=2, (612.14, 66.04)=COM. GND label side moves to pin 1, PWR_G to COM
def one(a, c):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, c)
W = lambda x1, y1, x2, y2: re.compile(r'\(xy %s %s\)\s*\(xy %s %s\)' % tuple(map(re.escape, map(str, (x1, y1, x2, y2)))))
def wire(o, n):
    global s
    r = W(*o); assert len(r.findall(s)) == 1, o; s = r.sub('(xy %s %s) (xy %s %s)' % n, s)
wire(('607.06', '55.88', '604.52', '55.88'), ('612.14', '66.04', '604.52', '66.04'))
one('(at 604.52 55.88 180)', '(at 604.52 66.04 180)')
wire(('617.22', '55.88', '619.76', '55.88'), ('609.6', '53.34', '604.52', '53.34'))
k = s.index('"#PWR0354"'); a = s.rindex('(symbol', 0, k); e = s.index('(instances', k)
s = s[:a] + s[a:e].replace('619.76', '604.52').replace(' 55.88 ', ' 53.34 ').replace(' 60.96 ', ' 58.42 ') + s[e:]
nc = '\t(no_connect\n\t\t(at 614.68 53.34)\n\t\t(uuid "0c6b1f0e-3c55-4b52-9d5e-8a1f6f1f2a10")\n\t)\n'
q = s.rindex('\t(symbol', 0, s.index('(property "Reference" "SW1"')); s = s[:q] + nc + s[q:]
one('SW1 pressed in (ON) pulls the gate of Q4', 'SW1 slid to ON pulls the gate of Q4')
open(sys.argv[2], 'w').write(s)
