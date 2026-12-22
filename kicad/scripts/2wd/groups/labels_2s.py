"""after conlbl.py: labels_2s.py in.kicad_pcb out.kicad_pcb
hand-placed labels where the compact 2WD 2S board is too tight for the common rule (mm, compact board)"""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1]); F = pcbnew.FromMM; M = pcbnew.ToMM; V = lambda x, y: pcbnew.VECTOR2I(F(x), F(y))
SF, SB = pcbnew.F_SilkS, pcbnew.B_SilkS; fp = {f.GetReference(): f for f in b.GetFootprints()}
T = [d for d in b.GetDrawings() if d.GetClass() == 'PCB_TEXT' and d.GetLayer() in (SF, SB)]
def dist(t, x, y): return math.hypot(M(t.GetPosition().x) - x, M(t.GetPosition().y) - y)
def put(t, x, y, h=None, a=0):
    if h: t.SetTextSize(V(h, h)); t.SetTextThickness(F(h * .17))
    t.SetTextAngleDegrees(a); t.SetPosition(V(x, y))
def near(s, L, x, y, r=12):
    t = min((t for t in T if t.GetText() == s and t.GetLayer() == L), key=lambda t: dist(t, x, y)); assert dist(t, x, y) < r, (s, dist(t, x, y)); return t
def pad(r, n): p = fp[r].FindPadByNumber(str(n)).GetPosition(); return M(p.x), M(p.y)
def ref(r, x, y, h=.6, a=0): put(fp[r].Reference(), x, y, h, a)
def pins(r, names, L, f, h):  # f: pad position -> label position
    for i, s in enumerate(names):
        x, y = pad(r, i + 1); put(near(s, L, x, y, 6), *f(x, y), h)
servo = [pad(r, n) for r in ('J18', 'J19', 'J20', 'J21') for n in (1, 2, 3)]; j4 = [pad('J4', n) for n in range(1, 11)]
for t in [t for t in T if t.GetText() in ('S', '+', '-') and min(dist(t, *q) for q in servo) < 3.2 and min(dist(t, *q) for q in j4) > 3]: T.remove(t); b.Delete(t)
for r in ('SW5', 'SW6', 'SW7', 'SW8'):  # short outline pieces that would run through the pin names
    for g in list(fp[r].GraphicalItems()):
        if g.GetLayer() == SF and g.GetClass() == 'PCB_SHAPE' and g.GetShapeStr() == 'Line' and g.GetLength() < F(3) and abs(M(g.GetCenter().y) - pad(r, 2)[1]) < 2: fp[r].Delete(g)
for L in (SF, SB):
    # servos: name below the outer header, above the inner one; pins beside
    for r, s, x, y in (('J19', 'SERVO 14', 84.9, 81.0), ('J18', 'SERVO 15', 87.2, 70.7), ('J20', 'SERVO 12', 176.6, 70.7), ('J21', 'SERVO 13', 180.0, 81.0)):
        put(near(s, L, *pad(r, 2)), x, y, .8)
        side = -2.25 if r in ('J18', 'J19') else 2.25
        for i, c in enumerate('S+-'):
            px, py = pad(r, i + 1); t = pcbnew.PCB_TEXT(b); t.SetText(c); t.SetLayer(L); t.SetMirrored(L == SB)
            t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER); put(t, px + side, py, .8); b.Add(t)
    # bumpers: pin names between pads and mounting hole, name beyond the hole
    for r, s, d, y in (('SW5', 'BUMP FL', -1.25, 9.4), ('SW6', 'BUMP FR', -1.25, 9.4), ('SW7', 'BUMP RL', 1.25, 150.8), ('SW8', 'BUMP RR', 1.25, 150.8)):
        pins(r, ('NC', 'NO', 'COM'), L, lambda x, y, d=d: (x, y + d), .6)
        put(near(s, L, *pad(r, 2)), pad(r, 2)[0], y, 1.0)
# top
put(near('OLED L', SF, 114, 35), 111.2, 35.6, 1.0, 90); put(near('OLED R', SF, 150, 35), 152.65, 35.4, 1.0, 90)
put(near('LIGHT', SF, 110, 34), 105.5, 37.3, 1.0)
for i, s in enumerate(('VCC', 'GND', 'SCL', 'SDA', 'XDA', 'XCL', 'AD0', 'INT')): x, y = pad('J11', i + 1); put(near(s, SF, x, 44.6, 2), x, 44.65, .7, 90)
x, y = pad('J16', 1); put(near('MOT RL', SF, x, y), 97.3, 108.4, 1.0, 90)
for r, xs, y in (('J3', (149.6, 152.14), 134.6), ('J1', (155.5, 162.3), 133.5)):
    q = [near(c, SF, *pad(r, i + 1), 5) for i, c in enumerate('+-')]
    for t, x in zip(q, xs): put(t, x, y, 1.2)
ref('J22', 138.9, 37.5); ref('J11', 115.6, 42.7); ref('J19', 82.6, 71.0); ref('J18', 89.3, 81.1); ref('J21', 181.3, 71.0); ref('J20', 175.2, 81.1)
ref('J16', 101.81, 105.2); ref('J17', 76.55, 115.25); ref('J15', 186.82, 115.25); ref('BT1', 155, 86.65, 1.0); ref('BT2', 155, 65.05, 1.0); ref('U13', 156.1, 33.85, .7)
for r in ('J9', 'J10'):  # the filled pin 1 column hides the GND name of the flat OLED row
    x, _ = pad(r, 1); n = 0
    for g in list(fp[r].GraphicalItems()):
        if g.GetLayer() == SF and g.GetClass() == 'PCB_SHAPE' and g.GetShapeStr() == 'Line' and abs(g.GetStart().x - g.GetEnd().x) < 10 and abs(M(g.GetStart().x) - x) < 1.2 and abs(g.GetLength()) > F(5): fp[r].Delete(g); n += 1
    print(r, 'hatch lines removed', n)
ref('J13', 152.8, 31.0); ref('SW6', 175.6, 16.35); ref('C12', 71.81, 139.6); ref('C13', 189.63, 139.3)
t = fp['R37'].Reference(); t.SetPosition(t.GetPosition() + V(0, .25))
for i, s in enumerate(('8', '9', '10', '11', '12', '13', '14', '15', '+', '-')):
    x, y = pad('J4', i + 1); t = near(s, SF, x - 2.2, y, 1.5); t.SetPosition(V(91.17, y))
# bottom
put(near('OLED L', SB, 114, 35), 110.4, 34.91, 1.0); put(near('OLED R', SB, 150, 35), 154.5, 34.91, 1.0)
for r, s, x in (('J3', 'SCREW IN', 150.87), ('J1', 'JST IN', 159.4)):
    put(near(s, SB, *pad(r, 1)), x, 131.2, 1.0)
    q = [near(c, SB, *pad(r, i + 1), 5) for i, c in enumerate('+-')]
    for i, t in enumerate(q): put(t, pad(r, i + 1)[0], 133.0, .8)
for y, s in ((69.2, '2S Li-ion'), (70.8, 'Charge OUTSIDE'), (72.4, 'Fuse 4 A')): next(t for t in T if t.GetText().startswith(s) and t.GetLayer() == SB).SetPosition(V(131.5, y))
fp['G1'].Move(V(0, -2.6))  # QR code clear of the zip-tie slot
for r in ('M1',):
    for g in fp[r].GraphicalItems():
        if g.GetClass() == 'PCB_TEXT' and g.GetText().startswith('SG90') and g.GetLayer() in (SF, SB): g.SetPosition(V(66.25, 75.91))
pcbnew.SaveBoard(sys.argv[2], b)
