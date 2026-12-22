"""Generate VRML models of a 43 x 19 mm mecanum wheel for an N20 motor.

The models use the same frame as Wheel_N20_43x19mm_D3.step, so they drop into
the N20_Bracket_Motor_Wheel43 footprints with the same offset (-19.9, 0, 0):
wheel axis along X, wheel centre at (0, 0, -6.6) mm, width 19 mm, outer
diameter 43 mm.

Two hands are written:
  Mecanum_N20_43x19mm_A.wrl  top rollers run like "\\" seen from above
  Mecanum_N20_43x19mm_B.wrl  top rollers run like "/" seen from above
Fit A on front-left and rear-right, B on front-right and rear-left, so the
top rollers form an X seen from above (an O on the ground).

KiCad VRML units are 0.1 inch (2.54 mm).
"""
import math
import os

OUT = os.path.join(os.path.dirname(__file__), '..', 'kicad_parts', '3dmodels', 'WHEEL.3dshapes')

R_OUT = 21.5      # outer radius, mm
WIDTH = 19.0      # wheel width, mm
ZC = -6.6         # wheel centre height in the model frame, mm
N_ROLL = 9        # rollers
R_ROLL = 4.6      # roller max radius, mm
L_ROLL = 17.0     # roller length, mm
R_HUB = 12.0      # hub radius, mm
R_PLATE = 17.5    # side plate radius, mm
T_PLATE = 1.6     # side plate thickness, mm
U = 2.54          # mm per VRML unit

HUB = '0.75 0.75 0.78'     # aluminium
PLATE = '0.55 0.57 0.62'
ROLL = '0.12 0.12 0.13'    # rubber


def shape(points, faces, color, shininess=0.2):
    pts = ', '.join('%.4f %.4f %.4f' % (x / U, y / U, z / U) for x, y, z in points)
    idx = ', '.join(' '.join(str(i) for i in f) + ' -1' for f in faces)
    return ('Shape { appearance Appearance { material Material { diffuseColor %s '
            'specularColor 0.3 0.3 0.3 shininess %.2f } } geometry IndexedFaceSet { '
            'solid FALSE creaseAngle 0.9 coord Coordinate { point [ %s ] } coordIndex [ %s ] } }\n'
            % (color, shininess, pts, idx))


def lathe(profile, axis_pt, axis, seg=24):
    """Surface of revolution: profile is [(s, r)] along unit axis from axis_pt."""
    ax = axis
    # two unit vectors perpendicular to the axis
    ref = (0, 0, 1) if abs(ax[2]) < 0.9 else (1, 0, 0)
    u = cross(ax, ref)
    u = norm(u)
    v = cross(ax, u)
    pts = []
    for s, r in profile:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            c, d = math.cos(a) * r, math.sin(a) * r
            pts.append(tuple(axis_pt[i] + ax[i] * s + u[i] * c + v[i] * d for i in range(3)))
    faces = []
    n = len(profile)
    for j in range(n - 1):
        for k in range(seg):
            a = j * seg + k
            b = j * seg + (k + 1) % seg
            faces.append([a, b, b + seg, a + seg])
    # end caps
    pts.append(tuple(axis_pt[i] + ax[i] * profile[0][0] for i in range(3)))
    pts.append(tuple(axis_pt[i] + ax[i] * profile[-1][0] for i in range(3)))
    c0, c1 = len(pts) - 2, len(pts) - 1
    for k in range(seg):
        faces.append([c0, (k + 1) % seg, k])
        faces.append([c1, (n - 1) * seg + k, (n - 1) * seg + (k + 1) % seg])
    return pts, faces


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    m = math.sqrt(sum(x * x for x in a))
    return tuple(x / m for x in a)


def wheel(hand):
    out = '#VRML V2.0 utf8\n'
    centre = (0.0, 0.0, ZC)
    xaxis = (1.0, 0.0, 0.0)
    # hub
    p, f = lathe([(-WIDTH / 2 + T_PLATE, R_HUB), (WIDTH / 2 - T_PLATE, R_HUB)], centre, xaxis, 32)
    out += shape(p, f, HUB, 0.5)
    # side plates
    for x0 in (-WIDTH / 2, WIDTH / 2 - T_PLATE):
        p, f = lathe([(x0, R_PLATE), (x0 + T_PLATE, R_PLATE)], centre, xaxis, 40)
        out += shape(p, f, PLATE, 0.5)
    # rollers: barrel shapes, axis at 45 deg between the tangent and the wheel axis
    rc = R_OUT - R_ROLL
    prof = []
    for j in range(11):
        s = -L_ROLL / 2 + L_ROLL * j / 10
        t = 2 * s / L_ROLL
        prof.append((s, R_ROLL * math.sqrt(max(0.05, 1 - 0.62 * t * t))))
    for i in range(N_ROLL):
        th = 2 * math.pi * i / N_ROLL
        pc = (0.0, rc * math.cos(th), ZC + rc * math.sin(th))
        tang = (0.0, -math.sin(th), math.cos(th))
        ax = norm(tuple(math.cos(math.pi / 4) * tang[k] + hand * math.sin(math.pi / 4) * xaxis[k] for k in range(3)))
        p, f = lathe(prof, pc, ax, 16)
        out += shape(p, f, ROLL, 0.1)
    return out


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, hand in (('A', 1), ('B', -1)):
        fn = os.path.join(OUT, 'Mecanum_N20_43x19mm_%s.wrl' % name)
        with open(fn, 'w', newline='\n') as fh:
            fh.write(wheel(hand))
        print('wrote', os.path.normpath(fn))
