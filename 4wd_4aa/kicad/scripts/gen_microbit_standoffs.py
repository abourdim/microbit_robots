"""Write the VRML of the micro:bit mount: 5 brass M3 hex standoffs on the ring pads,
with a pan-head screw on top of the micro:bit and one under the robot board.

Coordinates are the footprint's (origin = micro:bit centre), 3D axes (y up = footprint -y).
VRML unit for KiCad = 2.54 mm.

    python3 kicad/scripts/gen_microbit_standoffs.py
"""
import math, os

STANDOFF_H = 10.0     # mm, robot board top -> micro:bit back
HEX_AF = 5.5          # mm across flats
MB_PCB = 1.6          # micro:bit thickness
BOARD = 1.6           # robot board thickness
HEAD_D, HEAD_H = 5.5, 2.0
RINGS_X = (-21.5, -11.5, 0.0, 11.5, 21.5)
RING_Y = -14.0        # 3D y (footprint y = +14)

OUT = os.path.join(os.path.dirname(__file__), '..', 'kicad_parts', '3dmodels', 'MICROBIT.3dshapes',
                   'Standoff_M3_10mm_x5_microbit.wrl')
U = 1 / 2.54
BRASS = 'diffuseColor 0.82 0.66 0.30 specularColor 0.5 0.5 0.5 shininess 0.60'
STEEL = 'diffuseColor 0.35 0.35 0.38 specularColor 0.5 0.5 0.5 shininess 0.40'


def prism(cx, cy, z0, z1, r, n, rot=0.0):
    ring = [(cx + r * math.cos(rot + 2 * math.pi * i / n), cy + r * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)]
    pts = [(x, y, z0) for x, y in ring] + [(x, y, z1) for x, y in ring]
    faces = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
    faces += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return pts, faces


def shape(mat, parts):
    pts, idx = [], []
    for p, f in parts:
        base = len(pts)
        pts += p
        idx += [[base + i for i in face] for face in f]
    ps = ', '.join('%.4f %.4f %.4f' % (x * U, y * U, z * U) for x, y, z in pts)
    ix = ', '.join(' '.join(map(str, f)) + ' -1' for f in idx)
    return ('Shape { appearance Appearance { material Material { %s } } geometry IndexedFaceSet '
            '{ solid FALSE coord Coordinate { point [ %s ] } coordIndex [ %s ] } }\n' % (mat, ps, ix))


r_hex = HEX_AF / 2 / math.cos(math.pi / 6)
brass = [prism(x, RING_Y, 0.0, STANDOFF_H, r_hex, 6) for x in RINGS_X]
top = STANDOFF_H + MB_PCB
steel = [prism(x, RING_Y, top, top + HEAD_H, HEAD_D / 2, 20) for x in RINGS_X]
steel += [prism(x, RING_Y, -BOARD - HEAD_H, -BOARD, HEAD_D / 2, 20) for x in RINGS_X]
with open(OUT, 'w') as f:
    f.write('#VRML V2.0 utf8\n' + shape(BRASS, brass) + shape(STEEL, steel))
print('wrote', os.path.normpath(OUT))
