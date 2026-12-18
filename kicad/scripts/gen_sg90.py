"""gen_sg90.py out.kicad_mod [--no-header] : SG90 micro-servo through-board mount.
Body drops through a routed cut-out, the two ears screw onto the top face.
SG90 (TowerPro drawing): body 22.2 x 11.8 mm, ears span 32.2 mm, ear holes ~2 mm, ~27.8 mm apart,
ear underside ~15.9 mm above the case bottom (so ~16 mm hangs below the PCB).
Pads 1/2/3 = S/+/- servo header (2.54 mm) beside the body at the cable end;
--no-header writes SG90_Mount_NoHeader (cut-out, ear slots and servo 3D only, no pads).
Ear holes are slotted 2.2 x 2.8 mm along the axis to absorb the spread between clones."""
import sys, uuid
out = sys.argv[1]
HEADER = '--no-header' not in sys.argv[2:]
NAME = 'SG90_Mount' if HEADER else 'SG90_Mount_NoHeader'
U = lambda: str(uuid.uuid4())
CUT_L, CUT_W, R = 23.0, 12.6, 0.6         # cut-out, 0.4 mm clearance each side, 0.6 mm corner radius
EAR_L, BODY_W = 32.2, 11.8
HOLE_X, HD, HL = 13.9, 2.2, 2.8
PY = 9.3                                    # header row, clear of the cut-out edge
PX = (2.54, 5.08, 7.62)
SHAFT_X = -5.2                              # output shaft, offset toward one end of the body

def line(layer, x1, y1, x2, y2, w):
    return '\t(fp_line (start %.3f %.3f) (end %.3f %.3f) (stroke (width %.2f) (type solid)) (layer "%s") (uuid "%s"))\n' % (x1, y1, x2, y2, w, layer, U())
def arc(layer, sx, sy, mx, my, ex, ey, w):
    return '\t(fp_arc (start %.3f %.3f) (mid %.3f %.3f) (end %.3f %.3f) (stroke (width %.2f) (type solid)) (layer "%s") (uuid "%s"))\n' % (sx, sy, mx, my, ex, ey, w, layer, U())
def rect(layer, x1, y1, x2, y2, w):
    return '\t(fp_rect (start %.3f %.3f) (end %.3f %.3f) (stroke (width %.2f) (type solid)) (fill no) (layer "%s") (uuid "%s"))\n' % (x1, y1, x2, y2, w, layer, U())
def circ(layer, x, y, r, w):
    return '\t(fp_circle (center %.3f %.3f) (end %.3f %.3f) (stroke (width %.2f) (type solid)) (fill no) (layer "%s") (uuid "%s"))\n' % (x, y, x + r, y, w, layer, U())
def text(kind, val, x, y, layer, hide=False, mirror=False):
    j = ' (justify mirror)' if mirror else ''
    h = ' (hide yes)' if hide else ''
    return ('\t(property "%s" "%s" (at %.2f %.2f 0) (layer "%s")%s (uuid "%s")\n\t\t(effects (font (size 1 1) (thickness 0.15))%s))\n'
            % (kind, val, x, y, layer, h, U(), j))

a, b = CUT_L / 2, CUT_W / 2
k = R * (1 - 0.7071)
o = '(footprint "%s"\n' % NAME + '\t(version 20241229)\n\t(generator "pcbnew")\n\t(generator_version "9.0")\n\t(layer "F.Cu")\n'
o += '\t(descr "SG90 micro servo, through-board mount: %.1f x %.1f mm cut-out, M2 / 2 mm self-tap ear slots %.1f mm apart%s. ~16 mm of the case hangs below the board.")\n' % (CUT_L, CUT_W, 2 * HOLE_X, ', 3-pin header S/+/-' if HEADER else ', no header (servo plugs in elsewhere)')
o += '\t(tags "servo SG90 9g mount cutout")\n'
o += text('Reference', 'REF**', 0, -b - 2.0, 'F.SilkS', hide=True)
o += text('Value', NAME, -7.0, PY, 'F.Fab') if HEADER else text('Value', NAME, 0, b + 1.6, 'F.Fab')
o += text('Datasheet', '', 0, 0, 'F.Fab', hide=True)
o += text('Description', 'SG90 servo through-board mount', 0, 0, 'F.Fab', hide=True)
o += '\t(attr through_hole)\n'
# Edge.Cuts: rounded-rectangle cut-out
o += line('Edge.Cuts', -a + R, -b, a - R, -b, 0.05) + line('Edge.Cuts', a, -b + R, a, b - R, 0.05)
o += line('Edge.Cuts', a - R, b, -a + R, b, 0.05) + line('Edge.Cuts', -a, b - R, -a, -b + R, 0.05)
o += arc('Edge.Cuts', a - R, -b, a - k, -b + k, a, -b + R, 0.05)
o += arc('Edge.Cuts', a, b - R, a - k, b - k, a - R, b, 0.05)
o += arc('Edge.Cuts', -a + R, b, -a + k, b - k, -a, b - R, 0.05)
o += arc('Edge.Cuts', -a, -b + R, -a + k, -b + k, -a + R, -b, 0.05)
# silkscreen: ear outline (where the ears rest on the top face) + label
e, w = EAR_L / 2, BODY_W / 2 + 0.4
o += rect("F.SilkS", -e - 0.3, -2.9, -a - 0.3, 2.9, 0.12) + rect("F.SilkS", a + 0.3, -2.9, e + 0.3, 2.9, 0.12)
o += '\t(fp_text user "SG90" (at %.2f %.2f 0) (layer "F.SilkS") (uuid "%s")\n\t\t(effects (font (size 1 1) (thickness 0.15))))\n' % (0, -b - 1.4, U())
o += '\t(fp_text user "SG90 SERVO" (at %.2f %.2f 0) (layer "B.SilkS") (uuid "%s")\n\t\t(effects (font (size 0.9 1) (thickness 0.15)) (justify mirror)))\n' % (0, -b - 1.4, U())
# fab: body, ears, output shaft
o += rect('F.Fab', -11.1, -5.9, 11.1, 5.9, 0.1) + rect('F.Fab', -e, -2.4, -11.1, 2.4, 0.1) + rect('F.Fab', 11.1, -2.4, e, 2.4, 0.1)
o += circ('F.Fab', SHAFT_X, 0, 2.4, 0.1) + circ('F.Fab', SHAFT_X, 0, 0.5, 0.1)
o += '\t(fp_text user "${REFERENCE}" (at 3 0 0) (layer "F.Fab") (uuid "%s")\n\t\t(effects (font (size 1 1) (thickness 0.15))))\n' % U()
# courtyards: ears on top, case below the board
o += rect('F.CrtYd', -e - 0.5, -b - 0.5, e + 0.5, PY + 3.0 if HEADER else b + 0.5, 0.05)
o += rect('B.CrtYd', -a - 0.5, -b - 0.5, a + 0.5, b + 0.5, 0.05)
# ear slots (NPTH, oval along the servo axis)
for n, x in (('', -HOLE_X), ('', HOLE_X)):
    o += ('\t(pad "%s" np_thru_hole oval (at %.3f 0) (size %.2f %.2f) (drill oval %.2f %.2f) (layers "*.Cu" "*.Mask") (uuid "%s"))\n'
          % (n, x, HL, HD, HL, HD, U()))
# 3-pin servo header beside the body, at the cable end (+x); pin 1 = S (orange), 2 = + (red), 3 = - (brown)
for n, (x, name) in enumerate(zip(PX, ('S', '+', '-')) if HEADER else [], 1):
    shape = 'rect' if n == 1 else 'circle'
    o += ('\t(pad "%d" thru_hole %s (at %.3f %.3f) (size 1.7 1.7) (drill 1) (layers "*.Cu" "*.Mask") (remove_unused_layers no) (uuid "%s"))\n'
          % (n, shape, x, PY, U()))
    o += '\t(fp_text user "%s" (at %.3f %.3f 0) (layer "F.SilkS") (uuid "%s")\n\t\t(effects (font (size 1 1) (thickness 0.15))))\n' % (name, x, PY + 2.1, U())
    o += '\t(fp_text user "%s" (at %.3f %.3f 0) (layer "B.SilkS") (uuid "%s")\n\t\t(effects (font (size 0.9 1) (thickness 0.15)) (justify mirror)))\n' % (name, x, PY + 2.1, U())
if HEADER:
    o += rect('F.SilkS', PX[0] - 1.4, PY - 1.4, PX[-1] + 1.4, PY + 1.4, 0.12)
    o += rect('F.Fab', PX[0] - 1.27, PY - 1.27, PX[-1] + 1.27, PY + 1.27, 0.1)
M3D = '${KIPRJMOD}/kicad_parts/3dmodels/'
o += '\t(model "%sSERVO.3dshapes/SG90.wrl"\n\t\t(offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n' % M3D
if HEADER: o += ('\t(model "%sConnector_PinHeader_2.54mm.3dshapes/PinHeader_1x03_P2.54mm_Vertical.step"\n'
      '\t\t(offset (xyz %.3f %.3f 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 -90)))\n' % (M3D, PX[0], -PY))
o += '\t(embedded_fonts no)\n)\n'
open(out, 'w').write(o)
print('written', out)
