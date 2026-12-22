"""Uniform connector labels: pin labels + name on F.SilkS and mirrored on B.SilkS.
usage: conlbl.py in.kicad_pcb out.kicad_pcb"""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1]); M = pcbnew.ToMM; FM = pcbnew.FromMM; V = pcbnew.VECTOR2I
F, B = pcbnew.F_SilkS, pcbnew.B_SilkS
PIN_H, NAME_H, GAP = 0.8, 1.0, 0.35
OLED = ['SDA', 'SCL', '3V3', 'GND']
T = {  # ref: (name, pin labels in pad order)
 'J1': ('JST IN', ['+', '-']), 'J3': ('SCREW IN', ['+', '-']),
 'J4': ('PWM 8-15', ['8', '9', '10', '11', '12', '13', '14', '15', '+', '-']),
 'J5': ('MOT FR', ['A', 'B']), 'J6': ('MOT FR', ['A', 'B']), 'J7': ('MOT FL', ['A', 'B']), 'J8': ('MOT FL', ['A', 'B']),
 'J14': ('MOT RR', ['A', 'B']), 'J15': ('MOT RR', ['A', 'B']), 'J16': ('MOT RL', ['A', 'B']), 'J17': ('MOT RL', ['A', 'B']),
 'J9': ('OLED L', OLED), 'J10': ('OLED R', OLED), 'J12': ('', OLED), 'J13': ('', OLED),
 'J11': ('IMU GY-521', ['VCC', 'GND', 'SCL', 'SDA', 'XDA', 'XCL', 'AD0', 'INT']),
 'J22': ('TOF VL53L0X', ['VIN', 'GND', 'SCL', 'SDA', 'GPIO1', 'XSHUT']),
 'J18': ('SERVO 15', ['S', '+', '-']), 'J19': ('SERVO 14', ['S', '+', '-']),
 'J20': ('SERVO 12', ['S', '+', '-']), 'J21': ('SERVO 13', ['S', '+', '-']),
 'SW5': ('BUMP FL', ['NC', 'NO', 'COM']), 'SW6': ('BUMP FR', ['NC', 'NO', 'COM']),
 'SW7': ('BUMP RL', ['NC', 'NO', 'COM']), 'SW8': ('BUMP RR', ['NC', 'NO', 'COM']),
}
OLD = set('NC NO COM A B + - S GND 3V3 SCL SDA VCC VIN XDA XCL AD0 INT XSHUT GPIO1 VSYS PWM VL53L0X'.split()) | {str(i) for i in range(8, 16)} \
    | {'P%d' % i for i in range(8, 16)} | {'CH%d' % i for i in range(12, 16)} | {'OLED L', 'OLED R', 'MOT RR', 'MOT RL', 'MOT FL', 'MOT FR'}
def oldname(s): return s.split(' ')[0].startswith('J') and len(s.split(' ')) == 2 and s.split(' ')[0][1:].isdigit()
kill = []
for f in list(b.GetFootprints()):
    if f.GetReference() in T:
        kill += [(f, t) for t in list(f.GraphicalItems()) if t.GetClass() == 'PCB_TEXT' and t.GetLayer() in (F, B)]
for f, t in kill: f.Remove(t)
fps = {f.GetReference(): f for f in b.GetFootprints()}
pins = {}
for r in T:
    f = fps[r]; ps = sorted([p for p in f.Pads() if p.GetNumber()], key=lambda p: int(p.GetNumber()) if p.GetNumber().isdigit() else 99)
    pins[r] = ps
# 1. delete old labels near connector pins (board texts and fp-owned silk texts)
dele = []
for d in b.GetDrawings():
    if d.GetClass() != 'PCB_TEXT' or d.GetLayer() not in (F, B): continue
    s = d.GetText()
    if not (s in OLD or oldname(s)): continue
    c = d.GetBoundingBox().GetCenter()
    for r, ps in pins.items():
        if min(math.hypot(M(c.x - p.GetPosition().x), M(c.y - p.GetPosition().y)) for p in ps) < (9 if d.GetLayer() == B else 6): dele.append(d); break
for d in dele: b.Remove(d)
print('deleted', len(dele))
# obstacles
def obst(layer):
    o = []
    cu = pcbnew.F_Cu if layer == F else pcbnew.B_Cu
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(cu) or p.GetDrillSize().x > 0: bb = p.GetBoundingBox(); bb.Inflate(FM(0.15)); o.append(('box', bb))
        for g in f.GraphicalItems():
            if g.GetLayer() == layer: o.append(('shape', g))
        if f.Reference().IsVisible() and f.Reference().GetLayer() == layer: o.append(('box', f.Reference().GetBoundingBox()))
    for d in b.GetDrawings():
        if d.GetLayer() in (layer, pcbnew.Edge_Cuts): o.append(('text' if d.GetClass() == 'PCB_TEXT' else 'shape', d))
    return o
def hits(bb, o):
    n = 0
    for k, x in o:
        if k == 'box':
            if bb.Intersects(x): n += 1
        elif k == 'text':
            if bb.Intersects(x.GetBoundingBox()): n += 1
        else:
            try:
                if x.HitTest(bb, False, FM(0.1)): n += 1
            except Exception:
                if bb.Intersects(x.GetBoundingBox()): n += 1
    return n
def mk(layer, s, h):
    t = pcbnew.PCB_TEXT(b); t.SetLayer(layer); t.SetText(s); t.SetTextSize(V(FM(h), FM(h))); t.SetTextThickness(FM(h * 0.17))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    if layer == B: t.SetMirrored(True)
    return t
def put(t, anchor, s, ang):
    """place text t so its edge nearest anchor sits GAP beyond anchor, outward along unit s"""
    t.SetTextAngleDegrees(ang); t.SetPosition(anchor)
    bb = t.GetBoundingBox(); w, h = bb.GetWidth(), bb.GetHeight()
    ext = (w if abs(s[0]) > 0.5 else h) / 2
    t.SetPosition(V(anchor.x + round(s[0] * (ext + FM(GAP))), anchor.y + round(s[1] * (ext + FM(GAP)))))
report = []
for layer in (F, B):
    o = obst(layer)
    for r, (name, lab) in T.items():
        ps = pins[r]; assert len(ps) == len(lab), (r, len(ps))
        p0, p1 = ps[0].GetPosition(), ps[-1].GetPosition()
        dx, dy = p1.x - p0.x, p1.y - p0.y
        horiz = abs(dx) >= abs(dy)                   # pin row runs along x
        n = (0, 1) if horiz else (1, 0)
        half = max(M(p.GetBoundingBox().GetHeight() if horiz else p.GetBoundingBox().GetWidth()) for p in ps) / 2
        best = None
        own = [g for g in fps[r].GraphicalItems() if g.GetLayer() == F and g.GetClass() != 'PCB_TEXT']
        oo = [x for x in o if not (x[0] == 'shape' and any(x[1] is g or x[1].m_Uuid.AsString() == g.m_Uuid.AsString() for g in own))]
        def edge(sg):          # distance from the pin line to own silk outline on side sg (mm)
            if not own: return half
            bb = own[0].GetBoundingBox()
            for g in own[1:]: bb.Merge(g.GetBoundingBox())
            c = p0.y if horiz else p0.x
            e = (bb.GetBottom() if sg > 0 else bb.GetTop()) if horiz else (bb.GetRight() if sg > 0 else bb.GetLeft())
            d = (e - c) * sg
            return max(half, M(d) + 0.1) if 0 < M(d) < 4 else half
        mid = V((p0.x + p1.x) // 2, (p0.y + p1.y) // 2)
        for sg in ((-1,) if r in ('J12', 'J13') else (-1, 1)):
            s = (n[0] * sg, n[1] * sg); hp = edge(sg)
            for small in (False, True):
                if small and max(len(x) for x in lab) > 3: continue
                made = []
                for p, txt in zip(ps, lab):
                    t = mk(layer, txt, 0.6 if small else PIN_H); c = p.GetPosition()
                    a = V(c.x + round(s[0] * FM(hp)), c.y + round(s[1] * FM(hp)))
                    ang = (0 if horiz else 90) if small else (90 if horiz else 0)
                    if txt in ('+', '-'): ang = 0
                    put(t, a, s, ang); made.append(t)
                sc = sum(hits(t.GetBoundingBox(), oo) for t in made) + (1.5 if small else 0)
                if best is None or sc < best[0]: best = (sc, made, s, small)
        sc, made, s, small = best
        if name and not (layer == F and r in ('J1', 'J3')):
            bb = made[0].GetBoundingBox()
            for t in made[1:]: bb.Merge(t.GetBoundingBox())
            depth = M(bb.GetWidth() if abs(s[0]) > 0.5 else bb.GetHeight())
            cands = []
            hn = edge(-1 if (s[0] + s[1]) > 0 else 1)
            cands.append((V(mid.x - round(s[0] * FM(hn)), mid.y - round(s[1] * FM(hn))), (-s[0], -s[1]), 0 if horiz else 90))
            hp = edge(1 if (s[0] + s[1]) > 0 else -1) + depth + GAP
            cands.append((V(mid.x + round(s[0] * FM(hp)), mid.y + round(s[1] * FM(hp))), s, 0 if horiz else 90))
            u = (1 if horiz else 0, 0 if horiz else 1)
            for pe, sgn in ((p0, -1), (p1, 1)):
                if (p1.x - p0.x) * u[0] + (p1.y - p0.y) * u[1] < 0: sgn = -sgn
                cands.append((V(pe.x + round(sgn * u[0] * FM(half)), pe.y + round(sgn * u[1] * FM(half))), (sgn * u[0], sgn * u[1]), 0 if horiz else 90))
            nb = None
            for a, d, ang in cands:
                nt = mk(layer, name, NAME_H); put(nt, a, d, ang)
                k = hits(nt.GetBoundingBox(), oo + [('text', t) for t in made])
                if nb is None or k < nb[0]: nb = (k, nt)
            made = made + [nb[1]]; sc += nb[0]
        best = (sc, made)
        for t in best[1]: b.Add(t); o.append(('text', t))
        if best[0]: report.append((b.GetLayerName(layer), r, best[0]))
print('collisions (layer, ref, score):', report)
for t in b.GetDrawings():
    if t.GetClass() == 'PCB_TEXT' and t.GetText() in ('SDA','SCL','3V3','GND') and t.GetLayer() == F:
        c = t.GetPosition()
        if 110 < M(c.x) < 125 and M(c.y) < 36: print('J9/J12 label', t.GetText(), round(M(c.x),1), round(M(c.y),1), t.GetTextAngleDegrees())
pcbnew.SaveBoard(sys.argv[2], b)
