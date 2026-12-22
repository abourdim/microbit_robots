"""Load (and flatten) symbols from .kicad_sym libraries; report pins."""
import copy
import os
from sexp import parse, find, findall, Sym

KSYM = r'C:/Program Files/KiCad/9.0/share/kicad/symbols'
PROJ = r'D:/work/dev/16_workshop/01_kicad/2_esp32_cam_plugin/v5.2/kicad_parts/symbols'

_cache = {}


def _lib(path):
    if path not in _cache:
        _cache[path] = parse(open(path, encoding='utf-8').read())
    return _cache[path]


def lib_path(lib):
    p = os.path.join(PROJ, lib + '.kicad_sym')
    if lib in ('esp32_cam', 'l9110s', 'haksys', 'claude_micro_switch', '02_SK12D07VG4') and os.path.exists(p):
        return p
    return os.path.join(KSYM, lib + '.kicad_sym')


def _get(lib, name):
    tree = _lib(lib_path(lib))
    for s in findall(tree, 'symbol'):
        if s[1] == name:
            return s
    raise KeyError('%s:%s' % (lib, name))


def load(libid):
    """Return a flattened symbol s-expr named 'lib:name' (as KiCad stores it in lib_symbols)."""
    lib, name = libid.split(':', 1)
    s = copy.deepcopy(_get(lib, name))
    ext = find(s, 'extends')
    if ext:
        parent = copy.deepcopy(_get(lib, ext[1]))
        # child's properties override; parent's units are renamed
        props = {p[1]: p for p in findall(s, 'property')}
        out = [Sym('symbol'), name]
        for x in parent[2:]:
            if isinstance(x, list) and x[0] == 'property':
                out.append(props.pop(x[1], x))
            elif isinstance(x, list) and x[0] == 'symbol':
                x[1] = name + x[1][len(ext[1]):]
                out.append(x)
            else:
                out.append(x)
        for p in props.values():
            out.append(p)
        s = out
    s[1] = libid
    return s


def pins(sym):
    """List of dicts: number, name, x, y, angle, type, unit."""
    res = []
    name = sym[1].split(':', 1)[-1]
    for sub in findall(sym, 'symbol'):
        parts = sub[1].rsplit('_', 2)
        unit = int(parts[-2]) if len(parts) >= 3 and parts[-2].isdigit() else 0
        if len(parts) >= 3 and parts[-1].isdigit() and int(parts[-1]) > 1:
            continue   # De Morgan / alternate body style
        for p in findall(sub, 'pin'):
            at = find(p, 'at')
            nm = find(p, 'name')
            num = find(p, 'number')
            hidden = any(x == 'hide' for x in p) or (find(p, 'hide') is not None and find(p, 'hide')[1] in ('yes', Sym('yes')))
            res.append(dict(number=num[1], name=nm[1], x=float(at[1]), y=float(at[2]),
                            angle=int(float(at[3])) if len(at) > 3 else 0,
                            type=str(p[1]), unit=unit, hidden=hidden))
    return res


if __name__ == '__main__':
    import sys
    for lid in sys.argv[1:]:
        s = load(lid)
        fp = [p for p in findall(s, 'property') if p[1] == 'Footprint']
        print('==', lid, '| fp:', fp[0][2] if fp else '')
        seen = set()
        for p in sorted(pins(s), key=lambda p: (p['unit'], len(p['number']), p['number'])):
            k = (p['number'], p['name'])
            if k in seen:
                continue
            seen.add(k)
            print('  %4s %-14s %-14s u%d (%6.2f,%6.2f) a%d' % (p['number'], p['name'], p['type'], p['unit'], p['x'], p['y'], p['angle']))
