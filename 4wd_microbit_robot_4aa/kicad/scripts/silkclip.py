"""Keep footprint silkscreen off the pads: cut axis-aligned silk lines where they cross a pad
(+ clearance) and move small silk polygons (pin-1 marks) away from the pads."""
import math
from sexp import parse, dump, find, findall, Sym

CLR = 0.15


def pad_boxes(t):
    out = []
    for p in findall(t, 'pad'):
        at = find(p, 'at'); size = find(p, 'size')
        if not at or not size:
            continue
        x, y = float(at[1]), float(at[2])
        rot = float(at[3]) if len(at) > 3 else 0.0
        w, h = float(size[1]), float(size[2])
        if round(rot) % 180 == 90:
            w, h = h, w
        elif round(rot) % 90:
            r = math.hypot(w, h) / 2; w = h = 2 * r
        out.append((x - w / 2 - CLR, y - h / 2 - CLR, x + w / 2 + CLR, y + h / 2 + CLR))
    return out


def cut(a, b, lo, hi):
    """interval [a,b] minus [lo,hi] -> list of intervals"""
    if hi <= a or lo >= b:
        return [(a, b)]
    out = []
    if lo > a: out.append((a, lo))
    if hi < b: out.append((hi, b))
    return out


def clip(t):
    pads = pad_boxes(t)
    changed = 0
    for g in list(findall(t, 'fp_line')):
        lay = find(g, 'layer')
        if not lay or 'SilkS' not in str(lay[1]):
            continue
        s, e = find(g, 'start'), find(g, 'end')
        x0, y0, x1, y1 = float(s[1]), float(s[2]), float(e[1]), float(e[2])
        st = find(g, 'stroke'); w = float(find(st, 'width')[1]) / 2 if st and find(st, 'width') else 0.06
        if abs(y0 - y1) < 1e-6:            # horizontal
            segs = [(min(x0, x1), max(x0, x1))]
            for l, tp, r, b in pads:
                if tp - w < y0 < b + w:
                    segs = [q for s2 in segs for q in cut(s2[0], s2[1], l - w, r + w)]
            mk = lambda a, b: ((a, y0), (b, y0))
        elif abs(x0 - x1) < 1e-6:          # vertical
            segs = [(min(y0, y1), max(y0, y1))]
            for l, tp, r, b in pads:
                if l - w < x0 < r + w:
                    segs = [q for s2 in segs for q in cut(s2[0], s2[1], tp - w, b + w)]
            mk = lambda a, b: ((x0, a), (x0, b))
        else:
            continue
        orig = (min(x0, x1), max(x0, x1)) if abs(y0 - y1) < 1e-6 else (min(y0, y1), max(y0, y1))
        if segs == [orig]:
            continue
        idx = t.index(g); t.remove(g); changed += 1
        for a, b in segs:
            if b - a < 0.2:
                continue
            (sx, sy), (ex, ey) = mk(a, b)
            ng = parse(dump(g))
            find(ng, 'start')[1:3] = [round(sx, 4), round(sy, 4)]
            find(ng, 'end')[1:3] = [round(ex, 4), round(ey, 4)]
            u = find(ng, 'uuid')
            if u: ng.remove(u)
            t.insert(idx, ng); idx += 1
    for g in findall(t, 'fp_poly'):
        lay = find(g, 'layer')
        if not lay or 'SilkS' not in str(lay[1]):
            continue
        pts = [(float(p[1]), float(p[2])) for p in findall(find(g, 'pts'), 'xy')]
        bx = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
        if (bx[2] - bx[0]) > 2 or (bx[3] - bx[1]) > 2:
            continue
        hit = lambda b: any(not (b[2] <= l or b[0] >= r or b[3] <= tp or b[1] >= bt) for l, tp, r, bt in pads)
        if not hit(bx):
            continue
        cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
        n = math.hypot(cx, cy) or 1
        ux, uy = (cx / n, cy / n)
        # move outward along the dominant axis (pin-1 marks sit beside the pad row)
        if abs(ux) > abs(uy): ux, uy = (1 if ux > 0 else -1), 0
        else: ux, uy = 0, (1 if uy > 0 else -1)
        for k in range(1, 40):
            d = 0.05 * k
            if not hit((bx[0] + ux * d, bx[1] + uy * d, bx[2] + ux * d, bx[3] + uy * d)):
                for p in findall(find(g, 'pts'), 'xy'):
                    p[1] = round(float(p[1]) + ux * d, 4); p[2] = round(float(p[2]) + uy * d, 4)
                changed += 1
                break
    return changed


def clip_file(f):
    t = parse(open(f, encoding='utf-8').read())
    n = clip(t)
    if n:
        open(f, 'w', encoding='utf-8').write(dump(t) + chr(10))
    return n
