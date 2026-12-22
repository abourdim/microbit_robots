"""compact version: compact.py in.kicad_pcb out.kicad_pcb (KiCad python), run on the grouped board
the front groups close up into one band; everything behind y = CUT moves forward by S, outline included.
Rear tracks move with their parts, tracks in the front band are removed: route again afterwards (run_compact.sh)"""
import pcbnew, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout import GROUPS
S, CUT, KEEP_REAR, KEEP_FRONT = 11.4, 53.0, 66.0, 30.5
# group: new top-left corner of its frame, new right edge or None, label (x, y, height, angle)
NEW = {
 'BUZZER': ((92.0, 38.0), None, (95.6, 37.3, 1.0, 0)),
 'IMU': ((117.5, 39.2), None, (115.6, 41.3, 1.0, 0)),
 'ADC': ((117.6, 45.9), 139.1, (115.5, 48.0, 1.0, 0)),
 'I2C MUX': ((139.9, 38.4), None, (143.6, 49.2, .8, 0)),
 'BUTTONS': ((159.0, 38.0), 173.46, (169.9, 37.3, 1.0, 0)),
 'LIGHT': ((98.5, 31.2), None, (110.1, 33.9, .8, 90)),
 'NEOPIXEL': ((154.0, 31.2), None, (158.0, 30.4, 1.0, 0)),
}
X = {'U5': 122.7, 'C17': 129.4, 'C23': 131.5, 'C54': 133.6, 'R22': 135.7, 'R23': 137.8, 'SW3': 169.73}  # closer pitch than before
PINS = ('INT', 'AD0', 'XCL', 'XDA', 'SDA', 'SCL', 'GND', 'VCC')
MARKS = ('2wd_microbit_robot_2s v1', '2026-12-21', 'powered by', 'WORKSHOP-DIY.ORG')
b = pcbnew.LoadBoard(sys.argv[1]); F = pcbnew.FromMM; M = pcbnew.ToMM; V = lambda x, y: pcbnew.VECTOR2I(F(x), F(y)); SS = pcbnew.F_SilkS
up = V(0, -S); fp = {f.GetReference(): f for f in b.GetFootprints()}; group = {r: n for n in NEW for r in GROUPS[n][2].split()}
def delta(n): (x0, y0, _, _), (x, y) = GROUPS[n][0], NEW[n][0]; return x - x0, y - y0
for r, f in fp.items():
    if r in group:
        f.Move(V(*delta(group[r])))
        if r in X: f.SetPosition(pcbnew.VECTOR2I(F(X[r]), f.GetPosition().y))
        if group[r] == 'ADC' and r != 'U5': t = f.Reference(); t.SetTextSize(V(.65, .65)); t.SetTextThickness(F(.11))
    elif M(f.GetPosition().y) > CUT: f.Move(up)
def bend(p):  # polygon points behind the cut
    for k in range(p.OutlineCount()):
        c = p.Outline(k)
        for i in range(c.PointCount()):
            q = c.CPoint(i)
            if M(q.y) > CUT: c.SetPoint(i, pcbnew.VECTOR2I(q.x, q.y - F(S)))
marks = 0
for d in list(b.GetDrawings()):
    t = d.GetText() if hasattr(d, 'GetText') else None; q = d.GetPosition(); x, y = M(q.x), M(q.y); L = d.GetLayer()
    if t is None and L == SS and d.GetShapeStr() == 'Rect':
        a = d.GetStart(); n = [n for n in NEW if abs(GROUPS[n][0][0] - M(a.x)) < .02 and abs(GROUPS[n][0][1] - M(a.y)) < .02]
        if n:
            d.Move(V(*delta(n[0])))
            if NEW[n[0]][1]: d.SetEnd(pcbnew.VECTOR2I(F(NEW[n[0]][1]), d.GetEnd().y))
            continue
    if t in NEW and L == SS:
        lx, ly, h, a = NEW[t][2]; d.SetPosition(V(lx, ly)); d.SetTextSize(V(h, h)); d.SetTextThickness(F(h * .17)); d.SetTextAngleDegrees(a); continue
    if t in PINS and 40 < y < 41.4 and 123 < x < 142: d.SetPosition(V(x + delta('IMU')[0], 44.65)); continue
    if t == 'J11 IMU': d.SetPosition(V(128.5, 47.0)); continue
    if (t in MARKS and L == SS and 92 < x < 98) or (t in ('powered by', 'workshop-diy.org') and L == SS and x > 100):
        if x > 100: b.Delete(d); continue  # the same words are in the block below
        d.SetTextAngleDegrees(0); d.SetPosition(V(150.0, 70.5 - S + 1.35 * MARKS.index(t))); continue
    if d.GetClass() == 'PCB_SHAPE' and d.GetShapeStr() == 'Polygon' and L == pcbnew.Edge_Cuts:
        p = pcbnew.SHAPE_POLY_SET(d.GetPolyShape()); bend(p); d.SetPolyShape(p); continue
    if y > CUT: d.Move(up)
for z in b.Zones(): bend(z.Outline()); z.UnFill()
for t in list(b.GetTracks()):
    y = [M(t.GetStart().y), M(t.GetEnd().y)]
    if min(y) > KEEP_REAR: t.Move(up)
    elif max(y) > KEEP_FRONT: b.Delete(t)
pcbnew.SaveBoard(sys.argv[2], b)
