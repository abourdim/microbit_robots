"""compact_place.py in.kicad_pcb power.json out.kicad_pcb : pack the 2WD 1S blocks and shorten the board (KiCad 9 python)
Front blocks in two rows, front sensors moved back by D, power section packed under the micro:bit. Removes all tracks."""
import pcbnew, sys, json, math
src, pj, dst = sys.argv[1:4]
D, EAR = 20.0, 19.0                              # shift of the front end and of the two front standoff ears (mm, +y = back)
F = pcbnew.FromMM; M = pcbnew.ToMM; V = lambda x, y: pcbnew.VECTOR2I(F(x), F(y))
b = pcbnew.LoadBoard(src); fp = {f.GetReference(): f for f in b.GetFootprints()}
FS = pcbnew.F_SilkS; E = pcbnew.Edge_Cuts
for t in list(b.GetTracks()): b.Delete(t)
draw = list(b.GetDrawings())
def box(d): q = d.GetBoundingBox(); return M(q.GetLeft()), M(q.GetTop()), M(q.GetRight()), M(q.GetBottom())
texts = [d for d in draw if d.GetClass() == 'PCB_TEXT']; rects = [d for d in draw if d.GetClass() == 'PCB_SHAPE' and d.GetLayer() == FS and d.GetShapeStr() == 'Rect']
moved = set(); uid = lambda d: d.m_Uuid.AsString()
def mv(d, dx, dy):
    if uid(d) not in moved: d.Move(pcbnew.VECTOR2I(F(dx), F(dy))); moved.add(uid(d))
LABELS = {'BUZZER', 'I2C MUX', 'I/O EXPANDER', 'PWM\nPULL-\nDOWNS', 'NEOPIXEL', 'BUTTONS', 'ADC', 'MOTOR PWM', 'IMU', 'LIGHT', 'BATTERY IN', 'CHARGER + 5V', 'MOTOR RR', 'MOTOR RL',
          'LIPO PROTECTION', 'REVERSE', 'POWER ON/OFF', 'USB-C CHARGE', '3V3 LDO', '5V BULK', 'BATTERY LEVEL', 'MOTOR ON/OFF'}
label = {d.GetText(): d for d in texts if d.GetText() in LABELS and d.GetLayer() == FS}
def put(name, x, y, h=None, ang=0, just=-1, text=None):
    d = label[name]; d.SetTextAngleDegrees(ang); d.SetHorizJustify({-1: pcbnew.GR_TEXT_H_ALIGN_LEFT, 0: pcbnew.GR_TEXT_H_ALIGN_CENTER, 1: pcbnew.GR_TEXT_H_ALIGN_RIGHT}[just])
    d.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    if text: d.SetText(text)
    if h: d.SetTextSize(V(h, h)); d.SetTextThickness(F(h * .17))
    d.SetPosition(V(x, y)); moved.add(uid(d))
# --- front blocks: name, a member, new left, new top
Y1, Y2 = 61.7, 77.0
sw = fp['SW4']; sw.Move(pcbnew.VECTOR2I(F(.75), 0))
for t in texts:
    if t.GetText() == 'USER2': t.Move(pcbnew.VECTOR2I(F(.75), 0))
def rect_of(ref): return min((r for r in rects if r.GetBoundingBox().Contains(fp[ref].GetPosition())), key=lambda r: r.GetBoundingBox().GetWidth())
r = rect_of('SW3'); x0, y0, x1, y1 = box(r); r.SetStart(V(x0 + .075 + .75, y0 + .075)); r.SetEnd(V(x1 - .075, y1 - .075))
BL = [('MOTOR PWM', 'U6', 95.4, Y1), ('BUZZER', 'BZ1', 110.2, Y1), ('I2C MUX', 'U10', 132.7, Y1), ('NEOPIXEL', 'U13', 149.9, Y1), ('BUTTONS', 'SW3', 159.0, Y1),
      ('PWM\nPULL-\nDOWNS', 'R35', 95.4, Y2), ('ADC', 'U5', 101.6, Y2), ('LIGHT', 'R43', 121.0, Y2), ('IMU', 'J11', 128.8, Y2), ('I/O EXPANDER', 'U7', 153.0, Y2)]
plan = []
for n, m, l, t in BL:
    r = rect_of(m); x0, y0, x1, y1 = box(r); q = r.GetBoundingBox()
    plan.append((n, r, l - x0, t - y0, [f for f in fp.values() if not f.IsFlipped() and q.Contains(f.GetPosition()) and f.GetReference() not in ('BT1', 'U1')],
                 [d for d in texts if d.GetLayer() == FS and d.GetText() not in LABELS and q.Contains(d.GetPosition())], l, t, x1 - x0))
imu_b = [d for d in texts if d.GetLayer() != FS and 121 < M(d.GetPosition().x) < 144 and 78 < M(d.GetPosition().y) < 89]
for n, r, dx, dy, fs, ts, l, t, w in plan:
    for o in [r, *fs, *ts]: mv(o, dx, dy)
    if n == 'IMU':
        for o in imu_b: mv(o, dx, dy)
    print(n, 'x %.1f-%.1f y %.1f-%.1f' % box(r)[0:1] + '' if 0 else (n, [round(v, 1) for v in box(r)]))
    if n not in ('PWM\nPULL-\nDOWNS',): put(n, l, t - .85, 1.0)
put('ADC', 102.7, Y2 - .85)
put('PWM\nPULL-\nDOWNS', 95.4, Y2 - .85, .65, text='PULL-DOWNS')
# --- front end: everything ahead of y 40 (sensors, caster, bumpers) moves back by D
for f in fp.values():
    if uid(f) not in moved and M(f.GetPosition().y) < 40: mv(f, 0, D)
for d in b.GetDrawings():
    if d.GetClass() == 'PCB_TEXT' and uid(d) not in moved and M(d.GetPosition().y) < 42: mv(d, 0, D)
    elif d.GetClass() == 'PCB_SHAPE' and d.GetLayer() != E and uid(d) not in moved and box(d)[3] < 56: mv(d, 0, D)
for d in texts:
    if d.GetText() == 'PWM' and d.GetLayer() == FS: d.SetPosition(V(92.9, 65.0))
title = {'2wd_microbit_robot_1s v1': 0, '2026-12-22': 1, 'powered by': 2, 'WORKSHOP-DIY.ORG': 3}
for d in texts:                                                     # board name: under the battery holder, right of the QR code
    if d.GetLayer() == FS and d.GetText() in title: d.SetTextAngleDegrees(0); d.SetPosition(V(152, 96.5 + 2.0 * title[d.GetText()])); moved.add(uid(d))
# --- power section under the micro:bit; pin labels follow their connector
near = {r: fp[r].GetPosition() for r in ('J1', 'J2', 'J3', 'J16', 'J14')}
tag = {'+', '-', 'A', 'B', 'BAT+', 'BAT-', 'J1 LIPO', 'MOT RL', 'MOT RR', 'J16 MOT', 'J14 MOT', 'USB-C CHARGE', 'BT1, J1 or J3: only one'}
own = {}
for d in texts:
    if d.GetText() in tag and uid(d) not in moved and M(d.GetPosition().y) > 112 and d.GetText() + str(d.GetLayer() == FS) != 'USB-C CHARGETrue':
        r = min(near, key=lambda r: (near[r] - d.GetPosition()).EuclideanNorm()); own.setdefault('J2' if d.GetText()[0] == 'U' else r, []).append(d)
for r, (x, y, a) in json.load(open(pj)).items(): fp[r].SetPosition(V(x, y)); fp[r].SetOrientationDegrees(a); moved.add(uid(fp[r]))
for r in ('Q2', 'R14'): fp[r].Move(V(0, .75))
for r, ds in own.items():
    q = fp[r].GetPosition() - near[r]
    for d in ds: d.Move(q)
# --- outline
main = max((d for d in b.GetDrawings() if d.GetLayer() == E), key=lambda d: d.GetBoundingBox().GetWidth()); P = main.GetPolyShape()
def rec(x0, y0, x1, y1):
    s = pcbnew.SHAPE_POLY_SET(); s.NewOutline()
    for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)): s.Append(V(*q))
    return s
top = pcbnew.SHAPE_POLY_SET(P); top.BooleanIntersection(rec(0, 0, 300, 45)); top.Move(V(0, D))
bot = pcbnew.SHAPE_POLY_SET(P); bot.BooleanIntersection(rec(0, 63.4, 300, 300))
new = top; new.BooleanAdd(bot); xs = [M(P.Outline(0).CPoint(i).x) for i in range(P.Outline(0).PointCount()) if 40 < M(P.Outline(0).CPoint(i).y) < 56 and 85 < M(P.Outline(0).CPoint(i).x) < 180]; print('body x', min(xs), max(xs)); new.BooleanAdd(rec(min(x for x in xs if x > 90), 63, max(x for x in xs if x < 175), 67))
for cx in (88.8, 176.0):
    c = pcbnew.SHAPE_POLY_SET(); c.NewOutline()
    for a in range(0, 360, 4): c.Append(V(cx + 3.55 * math.cos(math.radians(a)), 59.4 + EAR + 3.55 * math.sin(math.radians(a))))
    new.BooleanAdd(c)
new.Simplify()
for d in b.GetDrawings():
    if d.GetLayer() == E and uid(d) != uid(main):
        y = (box(d)[1] + box(d)[3]) / 2
        if y < 45: mv(d, 0, D)
        elif y < 63: mv(d, 0, EAR)
i = max(range(new.OutlineCount()), key=lambda i: abs(new.Outline(i).Area())); Q = pcbnew.SHAPE_POLY_SET(); Q.AddOutline(new.Outline(i)); main.SetPolyShape(Q)
print('outline parts', new.OutlineCount(), 'holes', new.HoleCount(i), 'area mm2', round(Q.Area() / 1e12), 'length', round(box(main)[3] - box(main)[1], 1))
# --- rear outlines and labels
for d in list(b.GetDrawings()):
    if d.GetClass() == 'PCB_SHAPE' and d.GetLayer() == FS and box(d)[1] > 115: b.Delete(d)
def cy(rs, g=.35):
    q = [fp[r].GetCourtyard(pcbnew.F_CrtYd).BBox() for r in rs]
    return min(M(k.GetLeft()) for k in q) - g, min(M(k.GetTop()) for k in q) - g, max(M(k.GetRight()) for k in q) + g, max(M(k.GetBottom()) for k in q) + g
def line(p):
    for a, c in zip(p, p[1:]):
        s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetLayer(FS); s.SetWidth(F(.15)); b.Add(s)
def rect(x0, y0, x1, y1):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECT); s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); s.SetLayer(FS); s.SetWidth(F(.15)); b.Add(s); return x0, y0, x1, y1
YE = 151.95                                      # rear edge is y 152.4
ch = rect(*cy('R47 R48 C2 R45 C71 U2 L1 C72 C73 C74 R49 R46 C75 C3'.split())); pr = rect(*cy('Q4 Q5 U3 C6 R19 R18 Q6 Q8'.split())); mo = rect(*cy('Q1 Q3 R8 R17 R50 C77 C78'.split()))
ld = rect(*cy('C10 C9 U4 C7 C8'.split())); bl = rect(*cy('R5 R15 C4'.split())); clip = lambda q: (q[0], q[1], q[2], min(q[3], YE))
bi = rect(*clip(cy(['J1', 'J3']))); rv = rect(*clip(cy(['Q2', 'R14']))); bk = rect(*clip(cy(['C11']))); po = rect(*clip(cy(['SW1'])))
u = cy(['J2', 'R10', 'R13']); line([(u[0], 147.0), (u[0], u[1]), (u[2], u[1]), (u[2], 144.3)]); usb = u
for caps, drv, s in ((['C45', 'C42', 'C43'], 'U12', 1), (['C44', 'C40', 'C41'], 'U11', -1)):
    c = cy(caps); d = cy([drv]); a, i, o = (c[0], c[2], d[2]) if s > 0 else (c[2], c[0], d[0]); t = min(c[1], d[1])
    line([(a, t), (o, t), (o, d[3]), (i, d[3]), (i, c[3]), (a, c[3]), (a, t)])
put('CHARGER + 5V', ch[0], ch[1] - .75, .65); put('LIPO PROTECTION', 122.5, pr[1] - .6, .5); put('MOTOR ON/OFF', mo[2] + .8, (mo[1] + mo[3]) / 2, .8, 90, 0)
put('3V3 LDO', 111.0, 138.9, .8); put('BATTERY LEVEL', (rv[0] + rv[2]) / 2, rv[1] - .5, .5, 0, 0); put('5V BULK', bk[2] + .65, 143.0, .65, 90, 0)
put('REVERSE', (rv[0] + rv[2]) / 2, rv[3] + .65, .6, 0, 0); put('USB-C CHARGE', usb[0], usb[1] - .8, .8); put('BATTERY IN', bi[2] - .3, bi[1] + .65, .55, 0, 1)
put('POWER ON/OFF', po[2] + .85, 147.6, .8, 90, 0); put('MOTOR RL', 105.9, 127.0, .8, 90, 0); put('MOTOR RR', 159.1, 127.0, .8, 90, 0)
# --- reference texts of the packed power parts: first free spot next to the part, never on a pad
def hit(a, c): return a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]
pads = [box(p) for f in fp.values() for p in f.Pads() if not f.IsFlipped() or p.HasHole()]
busy = [box(d) for d in b.GetDrawings() if d.GetLayer() == FS and d.GetClass() == 'PCB_TEXT']
for d in b.GetDrawings():
    if d.GetLayer() == FS and d.GetClass() == 'PCB_SHAPE' and box(d)[1] > 115:
        x0, y0, x1, y1 = box(d)
        busy += [(x0, y0, x1, y1)] if d.GetShapeStr() == 'Line' else [(x0, y0, x1, y0 + .15), (x0, y1 - .15, x1, y1), (x0, y0, x0 + .15, y1), (x1 - .15, y0, x1, y1)]
mine = [r for r in json.load(open(pj)) if r not in ('J16', 'J14')]
busy += [box(f.Reference()) for r, f in fp.items() if r not in mine and not f.IsFlipped()]
for r in sorted(mine, key=lambda r: r[0] in 'RC'):
    f = fp[r]; t = f.Reference(); q = f.GetCourtyard(pcbnew.F_CrtYd).BBox(); cx, cyy = M(q.GetCenter().x), M(q.GetCenter().y); w, h = M(q.GetWidth()) / 2, M(q.GetHeight()) / 2
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER); done = False
    for size in (.8, .65, .5):
        t.SetTextSize(V(size, size)); t.SetTextThickness(F(size * .17)); n = len(r) * size * .5; k = size * .65
        for dx, dy, a in ((0, 0, 0), (0, -h - k, 0), (0, h + k, 0), (w + k, 0, 90), (-w - k, 0, 90), (w + n, 0, 0), (-w - n, 0, 0), (0, 0, 90)):
            t.SetTextAngleDegrees(a); t.SetPosition(V(cx + dx, cyy + dy)); e = box(t); e = (e[0] + .1, e[1] + .1, e[2] - .1, e[3] - .1)
            if e[3] < 151.8 and not any(hit(e, c) for c in pads) and not any(hit(e, c) for c in busy): done = True; break
        if done: break
    if not done: t.SetTextAngleDegrees(0 if h > w else 90); t.SetPosition(V(cx, cyy)); print('tight', r)
    busy.append(box(t))
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(dst, b)
