"""Compact 2WD 4AA: hand-placed labels where conlbl.py has no free spot. usage: conlbl_fix_4aa.py in.kicad_pcb out.kicad_pcb"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); V = lambda x, y: pcbnew.VECTOR2I(round(x * 1e6), round(y * 1e6)); F, B = pcbnew.F_SilkS, pcbnew.B_SilkS
def texts(s, L=(F, B)): return [d for d in b.GetDrawings() if d.GetClass() == 'PCB_TEXT' and d.GetText() == s and d.GetLayer() in L]
def near(s, x, y, r, L=(F, B)): return [t for t in texts(s, L) if abs(t.GetPosition().x / 1e6 - x) < r and abs(t.GetPosition().y / 1e6 - y) < r]
def size(t, h): t.SetTextSize(V(h, h)); t.SetTextThickness(round(h * 0.17e6))
def move(t, x, y, h=None, a=None):
    if h: size(t, h)
    if a is not None: t.SetTextAngleDegrees(a)
    t.SetPosition(V(x, y))
def ref(r, x, y, h=0.65, a=0):
    t = b.FindFootprintByReference(r).Reference(); size(t, h); t.SetTextAngleDegrees(a); t.SetPosition(V(x, y))
for t in near('B', 165.5, 47, 1.5, (B,)): b.Delete(t)                      # left over from the front motors
for s, x in (('OLED L', 119.2), ('OLED R', 147.6)):                        # in front of the sockets, not under the holder
    for t in texts(s, (F,)): move(t, x, 23.3)
ref('J9', 113.7, 23.4); ref('J10', 142.1, 23.4)
for s in ('8', '9', '10', '11', '12', '13', '14', '15', '+', '-'):         # J4 pin names clear of the board edge
    for t in texts(s, (F,)):
        if 90.2 < t.GetPosition().x / 1e6 < 91.2 and 54 < t.GetPosition().y / 1e6 < 79: t.Move(V(0.5, 0))
ref('J4', 96.0, 55.4)
for n, x in ((14, 84.2), (15, 88.8), (12, 176.1), (13, 180.3)):            # servo names under their header, on the neck
    for t in texts(f'SERVO {n}'): t.SetText(f'SERVO\n{n}'); move(t, x, 78.35, 0.6, 0)
ref('J21', 180.3, 68.6)
for f in ('M1', 'M2'):
    fp = b.FindFootprintByReference(f); x = 66.2 if f == 'M1' else 198.6
    for t in fp.GraphicalItems():
        if t.GetClass() == 'PCB_TEXT' and 'SG90' in t.GetText() and t.GetLayer() in (F, B): t.SetPosition(V(x, t.GetPosition().y / 1e6))
for s in ('SG90', 'SG90 SERVO'):
    for t in texts(s): t.SetPosition(V(66.2 if t.GetPosition().x < 132e6 else 198.6, t.GetPosition().y / 1e6))
for t in texts('GY-521') + texts('IMU GY-521', (F,)): b.Delete(t)
for t in texts('IMU', (F,)): t.SetText('IMU GY-521'); c = t.GetBoundingBox().GetCenter(); t.Move(V(169.3, c.y / 1e6) - c)
for s, x in (('MOT RL', 101.8), ('MOT RR', 162.9)):                        # the group label already says it
    for t in texts(s, (F,)):
        if abs(t.GetPosition().x / 1e6 - x) < 5: b.Delete(t)
ref('J16', 101.8, 103.2); ref('J17', 76.5, 112.8); ref('J15', 186.8, 112.8)
for r, name, dy, ny in (('SW5', 'BUMP FL', -1.1, 8.5), ('SW6', 'BUMP FR', -1.1, 8.5), ('SW7', 'BUMP RL', 1.05, 149.2), ('SW8', 'BUMP RR', 1.05, 149.2)):
    f = b.FindFootprintByReference(r); p = {q.GetNumber(): q.GetPosition() for q in f.Pads()}
    for num, s in (('1', 'NC'), ('2', 'NO'), ('3', 'COM')):
        for t in near(s, p[num].x / 1e6, p[num].y / 1e6, 4):
            if abs(t.GetPosition().x - p[num].x) < 5e5: move(t, p[num].x / 1e6, p[num].y / 1e6 + dy, 0.6, 0)
    for t in texts(name):
        if abs(t.GetPosition().x - p['2'].x) < 2e6 and abs(t.GetPosition().y - p['2'].y) < 9e6: move(t, p['2'].x / 1e6, ny, None, 0)
pcbnew.SaveBoard(sys.argv[2], b)
