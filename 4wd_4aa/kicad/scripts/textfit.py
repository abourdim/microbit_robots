"""Move the visible Reference / Value texts of the schematic so they overlap nothing.

Every text is a box (KiCad stroke font, 1.27 mm: about 1.0 mm a character, 1.27 mm high).
Obstacles: wires, labels, symbol bodies (pin-end bounding box), power symbols, junctions,
no-connects, box titles and texts already placed. Each text tries spots around its own
symbol, nearest first, and keeps its old spot only if nothing fits."""

CW, TH, GAP = 1.0, 1.27, 0.5
KEPT = []


def sv(e, key):
    for x in e[1:]:
        if isinstance(x, list) and x and str(x[0]) == key:
            return x
    return None


def num(v):
    return float(str(v))


class Grid:
    """Rectangles in 5 mm buckets for fast overlap tests."""
    S = 5.0

    def __init__(self):
        self.b = {}

    def keys(self, r):
        x0, y0, x1, y1 = r
        for i in range(int(x0 // self.S), int(x1 // self.S) + 1):
            for j in range(int(y0 // self.S), int(y1 // self.S) + 1):
                yield i, j

    def add(self, r, tag=None):
        for k in self.keys(r):
            self.b.setdefault(k, []).append((r, tag))

    def hits(self, r, ignore=None):
        return self.overlap(r) > 0

    def overlap(self, r):
        """Total overlap area of r with the stored rectangles."""
        x0, y0, x1, y1 = r
        seen, area = set(), 0.0
        for k in self.keys(r):
            for rr, tag in self.b.get(k, ()):
                if id(rr) in seen:
                    continue
                seen.add(id(rr))
                a0, b0, a1, b1 = rr
                w, h = min(x1, a1) - max(x0, a0), min(y1, b1) - max(y0, b0)
                if w > 0 and h > 0:
                    area += w * h
        return area


def text_box(cx, cy, s, vertical=False):
    w, h = len(s) * CW + 0.5, TH + 0.45               # with clearance all round
    if vertical:
        w, h = h, w
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)


def fit_texts(items, parts, pins_sch, box_of_ref, OUT):
    G = Grid()
    byref = {p['ref']: p for p in parts}
    # ---- obstacles
    for e in items:
        k = str(e[0])
        if k == 'wire':
            pts = sv(e, 'pts')
            (x0, y0), (x1, y1) = [(num(p[1]), num(p[2])) for p in pts[1:3]]
            G.add((min(x0, x1) - 0.5, min(y0, y1) - 0.5, max(x0, x1) + 0.5, max(y0, y1) + 0.5))
        elif k in ('junction', 'no_connect'):
            at = sv(e, 'at'); x, y = num(at[1]), num(at[2])
            G.add((x - 0.8, y - 0.8, x + 0.8, y + 0.8))
        elif k == 'label':
            at = sv(e, 'at'); x, y, a = num(at[1]), num(at[2]), int(num(at[3]))
            L = len(str(e[1])) * CW + 0.3
            if a == 0:
                G.add((x, y - 1.7, x + L, y + 0.2))
            elif a == 180:
                G.add((x - L, y - 1.7, x, y + 0.2))
            elif a == 90:
                G.add((x - 1.7, y - L, x + 0.2, y))
            else:
                G.add((x - 1.7, y, x + 0.2, y + L))
        elif k == 'text':
            at = sv(e, 'at'); x, y = num(at[1]), num(at[2])
            eff = sv(e, 'effects'); size = num(sv(sv(eff, 'font'), 'size')[1])
            G.add((x, y - size - 0.3, x + len(str(e[1])) * size * 0.95, y + 0.3))
        elif k == 'symbol':
            lib = str(sv(e, 'lib_id')[1])
            at = sv(e, 'at'); x, y, rot = num(at[1]), num(at[2]), int(num(at[3]))
            if lib.startswith('power:'):
                d = power_dir(lib, rot)
                ex, ey = x + d[0] * 3.3, y + d[1] * 3.3
                G.add((min(x, ex) - 1.4, min(y, ey) - 1.4, max(x, ex) + 1.4, max(y, ey) + 1.4))
            else:
                ref = str([f for f in e if isinstance(f, list) and str(f[0]) == 'property' and f[1] == 'Reference'][0][2])
                p = byref.get(ref)
                if p:
                    G.add(body_box(p, pins_sch), ('body', ref))
    # ---- movable texts: part fields first (bigger symbols first), then power-symbol values
    jobs = []
    for e in items:
        if str(e[0]) != 'symbol':
            continue
        lib = str(sv(e, 'lib_id')[1])
        at = sv(e, 'at'); x, y, rot = num(at[1]), num(at[2]), int(num(at[3]))
        props = {str(f[1]): f for f in e if isinstance(f, list) and str(f[0]) == 'property'}
        if lib.startswith('power:'):
            if lib == 'power:PWR_FLAG':
                continue
            jobs.append((2, 0, e, props['Value'], None, power_dir(lib, rot), (x, y), rot))
        else:
            ref = str(props['Reference'][2]); p = byref.get(ref)
            if not p:
                continue
            n = len(p['_pins'])
            jobs.append((0, -n, e, props['Reference'], p, 'ref', (x, y), rot))
            jobs.append((1, -n, e, props['Value'], p, 'val', (x, y), rot))
    jobs.sort(key=lambda j: (j[0], j[1]))
    moved = kept = 0
    for _, _, e, f, p, kind, (x, y), rot in jobs:
        s = str(f[2])
        if p is not None:
            box = box_of_ref.get(p['ref'])
            cands = part_spots(body_box(p, pins_sch), s, kind)
        else:
            box = None
            cands = power_spots(x, y, kind, s)
        best, least = None, None
        for cx, cy in cands:
            r = text_box(cx, cy, s)
            if box and not (box[0] <= r[0] and r[2] <= box[2] and box[1] <= r[1] and r[3] <= box[3]):
                continue
            ov = G.overlap(r)
            if ov == 0:
                best = (cx, cy, r); break
            if least is None or ov < least[0]:
                least = (ov, cx, cy, r)
        if best is None and least is not None:     # no clear spot: the one that overlaps least
            KEPT.append(s + '@' + (p['ref'] if p else 'pwr'))
            best = least[1:]
        elif best is None:
            kept += 1; KEPT.append(str(f[2]) + "@" + (p["ref"] if p else "pwr"))
            cx, cy = num(sv(f, 'at')[1]), num(sv(f, 'at')[2])
            G.add(text_box(cx, cy, s))
            continue
        cx, cy, r = best
        at = sv(f, 'at')
        at[1], at[2] = round(cx, 3), round(cy, 3)
        at[3] = 90 if rot in (90, 270) else 0      # shown horizontal whatever the symbol's rotation
        eff = sv(f, 'effects')
        for i, x_ in enumerate(eff):
            if isinstance(x_, list) and str(x_[0]) == 'justify':
                del eff[i]; break
        G.add(r)
        moved += 1
    return moved, kept


def power_dir(lib, rot):
    if lib == 'power:GND':
        return {0: (0, 1), 90: (1, 0), 180: (0, -1), 270: (-1, 0)}[rot]
    return {0: (0, -1), 90: (-1, 0), 180: (0, 1), 270: (1, 0)}[rot]


def body_box(p, pins_sch):
    ox, oy = p['_at']
    ps = [(ox + dx, oy + dy) for _, dx, dy, _ in pins_sch(p)]
    xs = [a for a, _ in ps]; ys = [b for _, b in ps]
    l, r, t, b = min(xs), max(xs), min(ys), max(ys)
    if r - l < 2:                             # 2-pin part standing up: capacitor plates are 4 mm wide
        l -= 2.2; r += 2.2
    if b - t < 2:
        t -= 2.2; b += 2.2
    return (l, t, r, b)


def part_spots(bb, s, kind):
    l, t, r, b = bb
    cx, cy = (l + r) / 2, (t + b) / 2
    w = len(s) * CW + 0.2
    above = [(cx + dx, t - GAP - TH / 2 - k * 1.27) for k in range(6) for dx in (0, -2.54, 2.54)]
    below = [(cx + dx, b + GAP + TH / 2 + k * 1.27) for k in range(6) for dx in (0, -2.54, 2.54)]
    right = [(r + GAP + w / 2 + k * 1.27, cy + dy) for k in range(6) for dy in (0, -2, 2, -4, 4, -6, 6)]
    left = [(l - GAP - w / 2 - k * 1.27, cy + dy) for k in range(6) for dy in (0, -2, 2, -4, 4, -6, 6)]
    if kind == 'ref':
        order = [above[0], right[0], left[0], below[0]] + above[1:] + right[1:] + left[1:] + below[1:]
    else:
        order = [below[0], right[2], left[2], above[0]] + below[1:] + right + left + above[1:]
    return order


def power_spots(x, y, d, s):
    w = len(s) * CW + 0.2
    out = []
    for k in range(0, 4):
        dist = 3.3 + GAP + (w / 2 if d[1] == 0 else TH / 2) + k * 1.0
        out.append((x + d[0] * dist, y + d[1] * dist))
    # beside the symbol
    if d[1] != 0:
        for side in (1, -1):
            out.append((x + side * (1.6 + w / 2), y + d[1] * 2.5))
    else:
        for side in (-1, 1):
            out.append((x + d[0] * 2.5, y + side * 2.2))
    return out
