"""after conlbl.py: labels_1s.py in.kicad_pcb out.kicad_pcb
hand-placed labels where the compact 2WD 1S board is too tight for the common rule (mm; KiCad 9 python)"""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1]); F = pcbnew.FromMM; M = pcbnew.ToMM; V = lambda x, y: pcbnew.VECTOR2I(F(x), F(y))
SF, SB = pcbnew.F_SilkS, pcbnew.B_SilkS; fp = {f.GetReference(): f for f in b.GetFootprints()}
T = [d for d in b.GetDrawings() if d.GetClass() == 'PCB_TEXT' and d.GetLayer() in (SF, SB)]
def dist(t, x, y): return math.hypot(M(t.GetPosition().x) - x, M(t.GetPosition().y) - y)
def put(t, x, y, h=None, a=0):
    if h: t.SetTextSize(V(h, h)); t.SetTextThickness(F(h * .17))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetTextAngleDegrees(a); t.SetPosition(V(x, y))
def near(s, L, x, y, r=12):
    t = min((t for t in T if t.GetText() == s and t.GetLayer() == L), key=lambda t: dist(t, x, y)); assert dist(t, x, y) < r, (s, dist(t, x, y)); return t
def pad(r, n): p = fp[r].FindPadByNumber(str(n)).GetPosition(); return M(p.x), M(p.y)
def ref(r, x, y, h=.6, a=0): put(fp[r].Reference(), x, y, h, a)
def drop(t): T.remove(t); b.Delete(t)
servo = [pad(r, n) for r in ('J18', 'J19', 'J20', 'J21') for n in (1, 2, 3)]; j4 = [pad('J4', n) for n in range(1, 11)]
for t in [t for t in T if t.GetText() in ('S', '+', '-') and min(dist(t, *q) for q in servo) < 3.2 and min(dist(t, *q) for q in j4) > 3]: drop(t)
for t in [t for t in T if t.GetText() in ('BAT+', 'BAT-')]: drop(t)
for r in ('SW5', 'SW6', 'SW7', 'SW8'):  # short outline pieces that would run through the pin names
    for g in list(fp[r].GraphicalItems()):
        if g.GetLayer() == SF and g.GetClass() == 'PCB_SHAPE' and g.GetShapeStr() == 'Line' and g.GetLength() < F(3) and abs(M(g.GetCenter().y) - pad(r, 2)[1]) < 2: fp[r].Delete(g)
for L in (SF, SB):
    # servos: name below the outer header, above the inner one; pins beside
    for r, s, x, y in (('J19', 'SERVO 14', 84.9, 92.5), ('J18', 'SERVO 15', 87.2, 82.2), ('J20', 'SERVO 12', 176.9, 82.2), ('J21', 'SERVO 13', 179.6, 92.5)):
        put(near(s, L, *pad(r, 2)), x, y, .8); side = -2.25 if r in ('J18', 'J19') else 2.25
        for i, c in enumerate('S+-'):
            px, py = pad(r, i + 1); t = pcbnew.PCB_TEXT(b); t.SetText(c); t.SetLayer(L); t.SetMirrored(L == SB); put(t, px + side, py, .8); b.Add(t)
    # bumpers: pin names between pads and mounting hole, name beyond the hole
    for r, s, d in (('SW5', 'BUMP FL', -1), ('SW6', 'BUMP FR', -1), ('SW7', 'BUMP RL', 1), ('SW8', 'BUMP RR', 1)):
        for i, c in enumerate(('NC', 'NO', 'COM')): x, y = pad(r, i + 1); put(near(c, L, x, y, 6), x, y + d * 1.25, .6)
        x, y = pad(r, 2); put(near(s, L, x, y), x, y + d * 5.9, 1.0)
    # battery inputs: polarity in one row above both connectors
    for r in ('J1', 'J3'):
        for i, c in enumerate('+-'): x, y = pad(r, i + 1); put(near(c, L, x, y, 6), x, 145.15 if L == SF else 143.7, .8)
# top
for t in list(fp['J3'].GraphicalItems()):  # pin 1 arrow: the + takes its place
    if t.GetClass() == 'PCB_SHAPE' and t.GetLayer() == SF and M(t.GetBoundingBox().GetBottom()) < 146.2 and M(t.GetBoundingBox().GetWidth()) < 2: fp['J3'].Delete(t)
put(near('BATTERY IN', SF, 130, 145), 121.4, 143.85, .65); put(near('PWM 8-15', SF, 93, 97, 15), pad('J4', 1)[0], 63.6, 1.0, 90)
put(near('OLED L', SF, 112, 55), 110.4, 54.9, 1.0); put(near('OLED R', SF, 146, 58), 154.9, 54.9, 1.0)
put(near('LIPO PROTECTION', SF, 122, 121), 125.8, 121.25, .65)
put(near('5V BULK', SF, 148, 143), 148.15, 141.9, .65, 90)
for i, s in enumerate(('8', '9', '10', '11', '12', '13', '14', '15', '+', '-')): x, y = pad('J4', i + 1); near(s, SF, x - 2.2, y, 1.5).SetPosition(V(91.2, y))
for r in ('J9', 'J10'):  # the filled pin 1 column hides the GND name of the flat OLED row
    x, _ = pad(r, 1)
    for g in list(fp[r].GraphicalItems()):
        if g.GetLayer() == SF and g.GetClass() == 'PCB_SHAPE' and g.GetShapeStr() == 'Line' and abs(g.GetStart().x - g.GetEnd().x) < 10 and abs(M(g.GetStart().x) - x) < 1.2 and g.GetLength() > F(5): fp[r].Delete(g)
ref('J19', 82.4, 82.4); ref('J18', 89.4, 92.5); ref('J21', 182.0, 82.4); ref('J20', 175.4, 92.5); ref('J4', pad('J4', 1)[0], 94.4)
ref('J16', 104.7, 116.8); ref('J14', 160.3, 116.8); ref('J17', 76.5, 126.9); ref('J15', 186.8, 126.9)
ref('J22', 132.4, 50.5); ref('J11', 131.5, 84.2); ref('J3', 125.7, 149.3, .6, 90); ref('U1', 148.9, 117.4, .8)
for g in fp['U1'].GraphicalItems():  # micro:bit pad names above their rings, clear of the group boxes
    if g.GetClass() == 'PCB_TEXT' and g.GetText() in ('GND', '3V', 'P0', 'P1', 'P2'): g.SetPosition(V(M(g.GetPosition().x), 113.4))
# bottom
put(near('BT1, J1 or J3: only one', SB, 132, 144), 126.5, 140.3, .8)
put(near('JST IN', SB, 122, 142), 122.2, 142.0, 1.0); put(near('SCREW IN', SB, 129, 155), 130.0, 142.0, 1.0)
for g in fp['M1'].GraphicalItems():
    if g.GetClass() == 'PCB_TEXT' and g.GetText().startswith('SG90') and g.GetLayer() in (SF, SB): g.SetPosition(V(66.25, 87.4))
q = [f for f in b.GetFootprints() if f.GetLayer() == pcbnew.F_Cu and 110 < M(f.GetPosition().x) < 130 and 99 < M(f.GetPosition().y) < 112 and f.GetPadCount() == 0]
print('QR candidates', [(f.GetReference(), f.GetValue()) for f in q])
for t in T:
    if t.GetText() == 'app' and t.GetLayer() == SF: print('app text on the board'); t.Move(V(0, -1.5))
for f in q:
    if f.GetReference().startswith('G'): f.Move(V(0, -1.5))
pcbnew.SaveBoard(sys.argv[2], b)
