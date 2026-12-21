# Build the 3D model of the SG90 micro servo for the SG90_Mount footprint.
# Run with FreeCAD:  freecad.cmd gen_sg90_3d.py   (snap)  /  FreeCADCmd.exe gen_sg90_3d.py  (Windows)
# Writes SERVO.3dshapes/SG90.step (mechanical CAD) and SG90.wrl (coloured, for the KiCad 3D viewer;
# KiCad's STEP export swaps the .wrl for the .step of the same name).
#
# TowerPro SG90 drawing: body 22.2 x 11.8 mm, ears span 32.2 mm (2.5 mm thick, holes ~2 mm, 27.8 mm apart),
# ear underside 15.9 mm above the case bottom, case 22.7 mm tall, gear boss + spline on top, ~31 mm overall.
# Axes as in the footprint: origin = cut-out centre, servo axis on X, output shaft at x = -5.2,
# z = 0 is the board top face (the ears sit on it, the case hangs through the board).
import os
import Part
from FreeCAD import Vector as V

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kicad_parts', '3dmodels', 'SERVO.3dshapes')
os.makedirs(D, exist_ok=True)

BL, BW = 22.2, 11.8          # case
EAR_L, EAR_W, EAR_T = 32.2, 4.8, 2.5
HOLE_X, HOLE_D = 13.9, 2.0
Z_BOT, Z_TOP = -15.9, 6.8    # case bottom / top (case 22.7 tall)
SHAFT_X = -5.2
BOSS_R, BOSS_H = 5.9, 4.0
SPL_R, SPL_H = 2.4, 3.2
AUX_R = 2.9                  # small second bump beside the boss

def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def cyl(r, h, x, y, z):
    return Part.makeCylinder(r, h, V(x, y, z))

case = box(-BL / 2, BL / 2, -BW / 2, BW / 2, Z_BOT, Z_TOP)
case = case.fuse(cyl(BOSS_R, BOSS_H, SHAFT_X, 0, Z_TOP))
case = case.fuse(cyl(AUX_R, BOSS_H, SHAFT_X + BOSS_R + 0.6, 0, Z_TOP))
ears = box(-EAR_L / 2, EAR_L / 2, -EAR_W / 2, EAR_W / 2, 0, EAR_T)
for x in (-HOLE_X, HOLE_X):
    ears = ears.cut(cyl(HOLE_D / 2, EAR_T + 1, x, 0, -0.5))
ears = ears.cut(box(-BL / 2, BL / 2, -EAR_W, EAR_W, -1, EAR_T + 1))   # ears only outside the case
spline = cyl(SPL_R, SPL_H, SHAFT_X, 0, Z_TOP + BOSS_H)
cable = box(BL / 2, BL / 2 + 3.0, -1.0, 1.0, Z_BOT + 1.0, Z_BOT + 2.2)   # lead exit at the +x end, near the bottom

parts = [(case.fuse(ears).removeSplitter(), (0.10, 0.30, 0.75)),   # translucent-blue plastic, drawn opaque
         (spline, (0.95, 0.95, 0.95)),
         (cable, (0.35, 0.20, 0.10))]

Part.makeCompound([p for p, _ in parts]).exportStep(os.path.join(D, 'SG90.step'))

# VRML 2.0, KiCad units: 1 unit = 0.1 inch
S = 1 / 2.54
w = ['#VRML V2.0 utf8\n']
for shape, (r, g, b) in parts:
    pts, tris = shape.tessellate(0.05)
    w.append('Shape {\n appearance Appearance { material Material { diffuseColor %.3f %.3f %.3f specularColor 0.2 0.2 0.2 shininess 0.3 } }\n' % (r, g, b))
    w.append(' geometry IndexedFaceSet {\n  creaseAngle 0.5\n  coord Coordinate { point [\n')
    w.append(',\n'.join('%.5f %.5f %.5f' % (p.x * S, p.y * S, p.z * S) for p in pts))
    w.append(']}\n  coordIndex [\n')
    w.append(',\n'.join('%d,%d,%d,-1' % t for t in tris))
    w.append(']\n }\n}\n')
open(os.path.join(D, 'SG90.wrl'), 'w').write(''.join(w))
print('written', D)
