"""Make a 2WD schematic from a 4WD one: drop the two front motors, their drivers and LED rings.
usage: sch_2wd.py in.kicad_sch out.kicad_sch title"""
import re, sys
src, dst, title = sys.argv[1:4]
s = open(src, encoding='utf8').read()

FRONT = [(277.8, 345.3, 390.39, 397.72), (396.39, 345.3, 508.98, 397.72),        # drivers FR, FL
         (763.02, 326.11, 892.59, 440.73), (904.64, 326.14, 1034.21, 440.76),    # rings FR, FL (top)
         (763.02, 567.41, 892.59, 682.03), (904.64, 567.44, 1034.21, 682.06)]    # rings FR, FL (bottom)
PWM = (315, 215, 385, 245)           # pull-downs R29-R32 of the front drivers, beside U6
PULL = {'R29', 'R30', 'R31', 'R32'}
CAPS = {'C46': 'C31', 'C51': 'C32', 'C63': 'C55', 'C68': 'C56'}   # rear-ring caps keep the refs of the rear footprints
TEXTS = [
    ('Motors: PCA9685 #1 (0x40) and 4 x L9110S', 'Motors: PCA9685 #1 (0x40) and 2 x L9110S (2WD: rear motors only, ch 0-3 free)'),
    ('to the 4 motor drivers (VMOT)', 'to the 2 motor drivers (VMOT)'),
    ('one chain from micro:bit P0 through U13', 'rear wheels only, one chain of 20 from micro:bit P0 through U13'),
    ('RR ring 20-29: top 20: D20 (centre), 21: D21, 22: D22, 23: D26, 24: D27; bottom 25: D28 (centre), 26: D40, 27: D41, 28: D42, 29: D43',
     'RR ring 0-9: top 0: D20 (centre), 1: D21, 2: D22, 3: D26, 4: D27; bottom 5: D28 (centre), 6: D40, 7: D41, 8: D42, 9: D43'),
    ('RL ring 30-39: bottom 30: D23 (centre), 31: D44, 32: D45, 33: D46, 34: D47; top 35: D24, 36: D25, 37: D29, 38: D30, 39: D31 (centre)',
     'RL ring 10-19: bottom 10: D23 (centre), 11: D44, 12: D45, 13: D46, 14: D47; top 15: D24, 16: D25, 17: D29, 18: D30, 19: D31 (centre)'),
]

def spans(t, a, b):
    """top-level s-expressions between a and b"""
    out = []; d = 0; i = a; q = False
    while i < b:
        c = t[i]
        if q:
            if c == '\\': i += 1
            elif c == '"': q = False
        elif c == '"': q = True
        elif c == '(':
            if d == 0: st = i
            d += 1
        elif c == ')':
            d -= 1
            if d == 0: out.append((st, i + 1))
        i += 1
    return out

body = spans(s, s.index('(kicad_sch') + len('(kicad_sch'), s.rindex(')'))
inside = lambda x, y, r: r[0] <= x <= r[2] and r[1] <= y <= r[3]
front = lambda x, y: any(inside(x, y, r) for r in FRONT)
RR = (763.02, 446.73, 892.59, 561.35)
num = r'\s+(-?[\d.]+)\s+(-?[\d.]+)'
out = []; last = 0; dropped = []; nc = []
for a, b in body:
    e = s[a:b]; k = re.match(r'\((\w+)', e).group(1); drop = False; new = e
    if k == 'symbol':
        x, y = map(float, re.search(r'\(at' + num, e).groups())
        ref = re.search(r'\(property\s+"Reference"\s+"([^"]*)"', e).group(1)
        drop = front(x, y) or ref in PULL or (ref.startswith('#PWR') and inside(x, y, (350, 232, 383, 236)))
        if drop: dropped.append(ref)
        elif ref in CAPS:
            new = new.replace(f'"{ref}"', f'"{CAPS[ref]}"')
    elif k == 'label':
        x, y = map(float, re.search(r'\(at' + num, e).groups()); n = re.match(r'\(label\s+"([^"]*)"', e).group(1)
        drop = front(x, y) or n.startswith(('M_FR_', 'M_FL_'))
        if drop and not front(x, y): nc.append((x, y))
        if n == 'NEO_D4' and inside(x, y, RR): new = new.replace('"NEO_D4"', '"NEO_DIN"')
    elif k in ('wire', 'rectangle'):
        p = [tuple(map(float, m)) for m in re.findall(r'\((?:xy|start|end)' + num, e)]
        drop = all(front(*q) for q in p) or (k == 'wire' and all(inside(*q, PWM) for q in p))
    elif k in ('junction', 'no_connect', 'text'):
        x, y = map(float, re.search(r'\(at' + num, e).groups()); drop = front(x, y)
        if k == 'text':
            if re.match(r'\(text\s+"F[LR] ring', e): drop = True
            for o, n in TEXTS: new = new.replace(o, n)
            new = re.sub(r'40 LEDs at about 60 mA each at full white = 2\.4 A[^":]*(?=: cap)', '20 LEDs at about 60 mA each at full white = 1.2 A', new)
            new = new.replace('(25 % = 0.6 A)', '(25 % = 0.3 A)')
    elif k == 'title_block':
        new = re.sub(r'\(title "[^"]*"', f'(title "{title}"', new)
        new = re.sub(r'\(date "[^"]*"', '(date "2026-12-21"', new); new = re.sub(r'\(rev "[^"]*"', '(rev "v1"', new)
    if drop:
        out.append(s[last:a].rstrip(' \t\n')); last = b
    else:
        out.append(s[last:a]); out.append(new); last = b
import uuid
at = ''.join(f'\n\t(no_connect (at {x:g} {y:g}) (uuid "{uuid.uuid5(uuid.NAMESPACE_URL, f"2wd-nc-{x}-{y}")}"))' for x, y in nc)
tail = s[last:]
i = tail.rindex(')')
open(dst, 'w', encoding='utf8').write(''.join(out) + at + tail[:i] + tail[i:])
print('dropped', sorted(r for r in dropped if r[0] != '#'), len(dropped), 'no-connects', nc)
