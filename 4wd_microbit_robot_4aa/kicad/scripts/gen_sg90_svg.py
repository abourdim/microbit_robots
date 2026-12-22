"""gen_sg90_svg.py [out.svg] [--no-header] : SG90_Mount as a 1:1 LightBurn drawing (mm units).
Red (#FF0000) = cut: body cut-out, ear slots, header holes.
Blue (#0000FF) = score/engrave: ear and header outlines. (Shaft and centre marks would fall inside the cut-out, so they are left off.)
Same numbers as gen_sg90.py (footprint origin = cut-out centre, servo axis on X, shaft at x = -5.2)."""
import os, sys
HEADER = '--no-header' not in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith('--')]
out = args[0] if args else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'outputs', 'lightburn',
                                       'SG90_Mount_lightburn.svg' if HEADER else 'SG90_Mount_NoHeader_lightburn.svg')
os.makedirs(os.path.dirname(out), exist_ok=True)
CUT_L, CUT_W, R = 23.0, 12.6, 0.6
EAR_L, EAR_W = 32.2, 5.8
HOLE_X, HD, HL = 13.9, 2.2, 2.8
PY, PX, DRILL = 9.3, (2.54, 5.08, 7.62), 1.0
SHAFT_X = -5.2
W, H = 40.0, 26.0 if HEADER else 18.0
OX, OY = W / 2, 9.0                     # footprint origin on the sheet
X = lambda x: x + OX
Y = lambda y: y + OY
cut = 'fill="none" stroke="#FF0000" stroke-width="0.05"'
scr = 'fill="none" stroke="#0000FF" stroke-width="0.05"'
e = []
e.append('<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" rx="%.3f" %s/>' % (X(-CUT_L / 2), Y(-CUT_W / 2), CUT_L, CUT_W, R, cut))
for x in (-HOLE_X, HOLE_X):
    e.append('<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" rx="%.3f" %s/>' % (X(x - HL / 2), Y(-HD / 2), HL, HD, HD / 2, cut))
for x in PX if HEADER else ():
    e.append('<circle cx="%.3f" cy="%.3f" r="%.3f" %s/>' % (X(x), Y(PY), DRILL / 2, cut))
# score layer
for s in (-1, 1):
    x0, x1 = sorted((s * (CUT_L / 2 + 0.3), s * (EAR_L / 2 + 0.3)))
    e.append('<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" %s/>' % (X(x0), Y(-EAR_W / 2), x1 - x0, EAR_W, scr))
if HEADER: e.append('<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" %s/>' % (X(PX[0] - 1.4), Y(PY - 1.4), PX[-1] - PX[0] + 2.8, 2.8, scr))
svg = ('<?xml version="1.0" encoding="UTF-8"?>\n'
       '<!-- SG90_Mount 1:1, mm. Red = cut, blue = score. Origin (footprint centre) at %.1f, %.1f mm. -->\n'
       '<svg xmlns="http://www.w3.org/2000/svg" width="%gmm" height="%gmm" viewBox="0 0 %g %g">\n  %s\n</svg>\n'
       % (OX, OY, W, H, W, H, '\n  '.join(e)))
open(out, 'w').write(svg)
print('written', out)
