"""Give the slide switch SK12D07VG4 its two mounting tabs (pads M1, M2) in the schematic, on GND.
usage: switch_tabs.py board.kicad_sch 4wd_camera_robot.kicad_sym
Without these pins, "Update PCB from Schematic" takes GND off the two tabs. Existing pins, wires and references stay as they are.
Expects the switch unrotated and unmirrored. Safe to run twice."""
import re, sys, uuid

LIB, PART = '4wd_camera_robot', 'SK12D07VG4'
PINS = (('M1', 2.54), ('M2', 0))        # left side of the symbol, y up


def block(s, i):
    """Return the s-expression that starts at s[i]."""
    depth, quoted, j = 0, False, i
    while True:
        c = s[j]
        if quoted:
            if c == '\\': j += 1
            elif c == '"': quoted = False
        elif c == '"': quoted = True
        elif c == '(': depth += 1
        elif c == ')':
            depth -= 1
            if not depth: return s[i:j + 1]
        j += 1


def add_pins(s, name):
    i = s.index(f'(symbol "{name}"')
    old = block(s, i)
    if '(number "M1"' in old: return s
    k = old.index(f'(symbol "{PART}_0_0"')
    unit = block(old, k)
    font = '(effects (font (size 1.016 1.016)))'
    pins = ''.join(f'\n(pin passive line (at -7.62 {y} 0) (length 2.54) (name "{n}" {font}) (number "{n}" {font}))' for n, y in PINS)
    return s[:i] + old.replace(unit, unit[:-1] + pins + ')') + s[i + len(old):]


def placed(s, lib_id):
    i = s.rindex('(symbol', 0, s.index(f'(lib_id "{lib_id}")'))
    return i, block(s, i)


def new_id(_=None): return f'(uuid "{uuid.uuid4()}")'


sch, sym = sys.argv[1:3]
t = open(sym, encoding='utf8').read()
open(sym, 'w', encoding='utf8').write(add_pins(t, PART))

s = open(sch, encoding='utf8').read()
i, sw = placed(s, f'{LIB}:{PART}')
if '(pin "M1"' in sw: sys.exit('already done')
x, y, a = map(float, re.search(r'\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)', sw).groups())
if a or '(mirror' in sw: sys.exit('switch is rotated or mirrored: add the pins by hand')
pins = ''.join(f'(pin "{n}" {new_id()})\n\t\t' for n, _ in PINS)
s = s[:i] + sw.replace('(instances', pins + '(instances', 1) + s[i + len(sw):]
s = add_pins(s, f'{LIB}:{PART}')

# both pins to a new GND symbol, copied from one already on the sheet
px, ys = round(x - 7.62, 2), [round(y - 2.54, 2), round(y, 2), round(y + 2.54, 2)]
_, g = placed(s, 'power:GND')
gx, gy = map(float, re.search(r'\(at ([-\d.]+) ([-\d.]+)', g).groups())
g = re.sub(r'\(at ([-\d.]+) ([-\d.]+) [-\d.]+\)', lambda m: f'(at {round(float(m[1]) - gx + px, 2):g} {round(float(m[2]) - gy + ys[2], 2):g} 0)', g)
g = re.sub(r'\(uuid "[^"]*"\)', new_id, g)
g = re.sub(r'(\(property "Value" "GND"\s*)\(at [^)]*\)', rf'\g<1>(at {px:g} {ys[2] + 3.81:g} 0)', g)   # name under the symbol
ref = max(int(n) for n in re.findall(r'"#PWR0*(\d+)"', s)) + 1
g = re.sub(r'"#PWR\d+"', f'"#PWR{ref:04d}"', g)
wires = ''.join(f'\n\t(wire (pts (xy {px:g} {a:g}) (xy {px:g} {b:g})) (stroke (width 0) (type default)) {new_id()})' for a, b in zip(ys, ys[1:]))
dot = f'\n\t(junction (at {px:g} {ys[1]:g}) (diameter 0) (color 0 0 0 0) {new_id()})'
k = s.index('(sheet_instances')
s = s[:k].rstrip() + wires + dot + '\n\t' + g + '\n\t' + s[k:]
open(sch, 'w', encoding='utf8').write(s)
print('M1 and M2 on GND, new power symbol', f'#PWR{ref:04d}')
