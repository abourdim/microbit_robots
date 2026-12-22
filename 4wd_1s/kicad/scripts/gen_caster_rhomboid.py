# Build the STEP model of the white W420 "rhomboid" ball caster (AliExpress 1005007349337769).
# Run with FreeCAD 0.19:  "C:/Program Files/FreeCAD 0.19/bin/FreeCADCmd.exe" gen_caster_rhomboid.py
#
# Seller data: hole pitch 40 mm, holes D3.1, steel ball D15, overall height 20 mm.
# Estimated from photos: base 50 x 25 mm (R5 ends, straight sides to a 25 mm wide middle), 2.5 mm thick,
# prong block 17 x 17 mm, slotted into 4 prongs. Same outline as kicad/svg/lightburn_caster_white_4prong_top.svg.
#
# Axes as in the KiCad footprint: origin = caster centre, holes on X at +-20, z = 0 is the mounting face,
# the caster hangs down (ball bottom at z = -20).
import os, math
import Part
from FreeCAD import Vector as V

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kicad_parts', '3dmodels',
                   'CASTER.3dshapes', 'BallCaster_W420_Rhomboid_M3_40mm.step')

PITCH, HOLE_D, BALL_D, HEIGHT = 40.0, 3.1, 15.0, 20.0
END_R, MID_W, BASE_T = 5.0, 25.0, 2.5
BLOCK, PRONG_BOT, SLOT_W = 17.0, -15.0, 5.0

# base outline: convex hull of two R5 end circles and the R12.5 middle circle
a, rm = PITCH / 2, MID_W / 2
nx = -(rm - END_R) / a
ny = math.sqrt(1 - nx * nx)
def P(x, y): return V(x, y, 0)
pe = (-a + END_R * nx, END_R * ny)        # on the left end circle (upper side)
pm = (rm * nx, rm * ny)                   # on the middle circle (upper side)
edges = [
    Part.LineSegment(P(pe[0], pe[1]), P(pm[0], pm[1])).toShape(),
    Part.Arc(P(pm[0], pm[1]), P(0, rm), P(-pm[0], pm[1])).toShape(),
    Part.LineSegment(P(-pm[0], pm[1]), P(-pe[0], pe[1])).toShape(),
    Part.Arc(P(-pe[0], pe[1]), P(a + END_R, 0), P(-pe[0], -pe[1])).toShape(),
    Part.LineSegment(P(-pe[0], -pe[1]), P(-pm[0], -pm[1])).toShape(),
    Part.Arc(P(-pm[0], -pm[1]), P(0, -rm), P(pm[0], -pm[1])).toShape(),
    Part.LineSegment(P(pm[0], -pm[1]), P(pe[0], -pe[1])).toShape(),
    Part.Arc(P(pe[0], -pe[1]), P(-a - END_R, 0), P(pe[0], pe[1])).toShape(),
]
face = Part.Face(Part.Wire(edges))
base = face.extrude(V(0, 0, -BASE_T))
for x in (-a, a):
    base = base.cut(Part.makeCylinder(HOLE_D / 2, BASE_T + 2, V(x, 0, -BASE_T - 1)))

# prong block: square, bored for the ball, cross-slotted into 4 prongs
h = -BASE_T - PRONG_BOT
block = Part.makeBox(BLOCK, BLOCK, h, V(-BLOCK / 2, -BLOCK / 2, PRONG_BOT))
ball_z = -HEIGHT + BALL_D / 2
block = block.cut(Part.makeSphere(BALL_D / 2 + 0.2, V(0, 0, ball_z)))
block = block.cut(Part.makeCylinder(BALL_D / 2 - 1.0, h + 1, V(0, 0, PRONG_BOT - 0.5)))
slot_h = h - 3.0                          # slots stop 3 mm below the base
for w, l in ((SLOT_W, BLOCK + 2), (BLOCK + 2, SLOT_W)):
    block = block.cut(Part.makeBox(w, l, slot_h + 0.5, V(-w / 2, -l / 2, PRONG_BOT - 0.5)))

body = base.fuse(block).removeSplitter()
ball = Part.makeSphere(BALL_D / 2, V(0, 0, ball_z))

Part.makeCompound([body, ball]).exportStep(OUT)
bb = Part.makeCompound([body, ball]).BoundBox
print('wrote', os.path.normpath(OUT))
print('bbox x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f' % (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax))
