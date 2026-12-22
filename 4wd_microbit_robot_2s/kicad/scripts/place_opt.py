"""Placement optimiser: move the small parts (and turn / nudge the SMD ICs) to shorten the ratsnest.

Cost (mm), GND left out (it goes to the planes through a via next to the pad):
- signal nets: length of the net's minimum spanning tree over its pads;
- supply nets (VSYS, +3V3, VBUS): each pad of a small part pays its distance to the nearest pad of
  that net on a fixed part of its own group (a decoupling capacitor goes to its own IC's supply pin).
Simulated annealing on 0.1 mm positions, 4 rotations, swaps of same-footprint parts. A placement is legal
when the part's courtyard, grown by GAP, stays on its board, out of the forbidden areas and clear of every
other courtyard and through-hole pad."""
import math, random

POWER = {'VSYS', '+3V3'}
# weights of nets whose length matters more than the rest: USB data, the buck-boost switch nodes, the charger
# input, the motor outputs; a decoupling capacitor's distance to its IC's supply pin counts DECAP_W times
NET_W = {'USB_DP': 8, 'USB_DM': 8, 'BB_L1': 5, 'BB_L2': 5, 'VBUS': 3, 'VIN': 2, 'BAT+': 2, 'BAT-': 2, 'BAT_RAW': 2}
NET_W_PREFIX = {'MOT_': 2}
DECAP_W = 6.0


def net_w(n):
    n = n.lstrip('/')
    if n in NET_W:
        return NET_W[n]
    for k, v in NET_W_PREFIX.items():
        if n.startswith(k):
            return v
    return 1.0


def mst_boards(pts):
    """the two boards are joined by a cable: a net's tree on each board, nothing across"""
    a = [q for q in pts if q[1] >= 0]; b = [q for q in pts if q[1] < 0]
    return mst(a) + mst(b)
GAP = 0.45            # extra room between courtyards, for tracks and vias
GRID = 0.1
BUCKET = 4.0


class Geo:
    """pads (dx, dy, net) and courtyard (l, t, r, b) of a footprint for each rotation, around its position."""

    def __init__(self, fp, pcbnew, mm2):
        self.rot = {}
        o0 = fp.GetOrientationDegrees(); p0 = fp.GetPosition()
        for r in (0, 90, 180, 270):
            fp.SetOrientationDegrees(r); fp.SetPosition(pcbnew.VECTOR2I(0, 0))
            self.rot[r] = (pads_of(fp, mm2, True), court(fp, pcbnew, mm2))
        self.nums = [pad.GetNumber() for pad in fp.Pads()]
        fp.SetOrientationDegrees(o0); fp.SetPosition(p0)


def pads_of(fp, mm2, keep_all=False):
    """(x, y, net) of each pad; with keep_all, unconnected pads too (net '') so pad i is fp.Pads()[i]"""
    out = []
    for pad in fp.Pads():
        n = pad.GetNetname()
        if not n or n.startswith('unconnected-'):
            if keep_all:
                q = pad.GetPosition()
                out.append((mm2(q.x), mm2(q.y), ''))
            continue
        q = pad.GetPosition()
        out.append((mm2(q.x), mm2(q.y), n))
    return out


def court(fp, pcbnew, mm2):
    if hasattr(fp, 'BuildCourtyardCaches'):
        fp.BuildCourtyardCaches()
    lay = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    c = fp.GetCourtyard(lay)
    if c.OutlineCount():
        b = c.BBox()
    else:
        b = fp.GetBoundingBox(False)
    return (mm2(b.GetLeft()), mm2(b.GetTop()), mm2(b.GetRight()), mm2(b.GetBottom()))


class Space:
    """rectangles in buckets; tag = owner ref (or None for fixed obstacles)."""

    def __init__(self):
        self.b = {}

    def keys(self, r):
        for i in range(int(math.floor(r[0] / BUCKET)), int(math.floor(r[2] / BUCKET)) + 1):
            for j in range(int(math.floor(r[1] / BUCKET)), int(math.floor(r[3] / BUCKET)) + 1):
                yield i, j

    def add(self, r, tag):
        for k in self.keys(r):
            self.b.setdefault(k, []).append((r, tag))

    def remove(self, r, tag):
        for k in self.keys(r):
            lst = self.b[k]
            for i, (rr, t) in enumerate(lst):
                if t == tag and rr == r:
                    del lst[i]; break

    def clear(self, r, ignore=()):
        for k in self.keys(r):
            for rr, t in self.b.get(k, ()):
                if t in ignore:
                    continue
                if rr[0] < r[2] and r[0] < rr[2] and rr[1] < r[3] and r[1] < rr[3]:
                    return False
        return True


def mst(pts):
    n = len(pts)
    if n < 2:
        return 0.0
    best = [1e18] * n; used = [False] * n; best[0] = 0.0; tot = 0.0
    for _ in range(n):
        i = -1; bv = 1e18
        for k in range(n):
            if not used[k] and best[k] < bv:
                bv = best[k]; i = k
        used[i] = True; tot += bv
        xi, yi = pts[i]
        for k in range(n):
            if not used[k]:
                d = math.hypot(pts[k][0] - xi, pts[k][1] - yi)
                if d < best[k]:
                    best[k] = d
    return tot


def mst_edges(pts):
    n = len(pts)
    if n < 2:
        return []
    best = [1e18] * n; par = [-1] * n; used = [False] * n; best[0] = 0.0; out = []
    for _ in range(n):
        i = min((k for k in range(n) if not used[k]), key=lambda k: best[k])
        used[i] = True
        if par[i] >= 0:
            out.append((pts[par[i]], pts[i]))
        for k in range(n):
            if not used[k]:
                d = math.hypot(pts[k][0] - pts[i][0], pts[k][1] - pts[i][1])
                if d < best[k]:
                    best[k] = d; par[k] = i
    return out


def crossings(segs):
    """segs: [(net, (a, b))]; count proper crossings between edges of different nets."""
    def ccw(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    n = 0
    for i in range(len(segs)):
        ni, (a, b) = segs[i]
        for j in range(i + 1, len(segs)):
            nj, (c, d) = segs[j]
            if ni == nj:
                continue
            if max(a[0], b[0]) < min(c[0], d[0]) or max(c[0], d[0]) < min(a[0], b[0]):
                continue
            if max(a[1], b[1]) < min(c[1], d[1]) or max(c[1], d[1]) < min(a[1], b[1]):
                continue
            if ccw(a, b, c) * ccw(a, b, d) < 0 and ccw(c, d, a) * ccw(c, d, b) < 0:
                n += 1
    return n


def board_metrics(board, pcbnew, ox, oy):
    """ratsnest length (MST, GND left out) and crossings, from the pads on the board."""
    mm2 = pcbnew.ToMM
    nets = {}
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            n = pad.GetNetname()
            if not n or n == 'GND' or n.startswith('unconnected-'):
                continue
            q = pad.GetPosition()
            nets.setdefault(n, []).append((mm2(q.x) - ox, mm2(q.y) - oy))
    segs, tot = [], 0.0
    for n, pts in nets.items():
        pts = list(dict.fromkeys(pts))
        for e in mst_edges([q for q in pts if q[1] >= 0]) + mst_edges([q for q in pts if q[1] < 0]):
            segs.append((n, e)); tot += math.hypot(e[0][0] - e[1][0], e[0][1] - e[1][1])
    return tot, crossings(segs)


def optimise(board, pcbnew, fps, parts, small, ics, regions, forbid, ox, oy, iters=400000, seed=1, log=print, swaps=None):
    """small: refs moved freely; ics: {ref: max shift mm} turned / nudged; regions: {ref: (x0,y0,x1,y1)} board each
    part must stay on; forbid: [(x0,y0,x1,y1)] no part there (board coordinates)."""
    random.seed(seed)
    mm2 = pcbnew.ToMM
    P = {p['ref']: p for p in parts}
    mov = list(small) + list(ics)
    movset = set(mov)
    geo = {r: Geo(fps[r], pcbnew, mm2) for r in mov}
    # state: ref -> [x, y, rot] (footprint position in board mm)
    S = {}
    for r in mov:
        q = fps[r].GetPosition()
        S[r] = [mm2(q.x) - ox, mm2(q.y) - oy, int(round(fps[r].GetOrientationDegrees())) % 360]
    home = {r: (S[r][0], S[r][1]) for r in ics}
    space = Space()
    # fixed obstacles: every other footprint's courtyard and its through-hole pads
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref in movset:
            continue
        l, t, r_, b = court(fp, pcbnew, mm2)
        if not fp.IsFlipped():
            space.add((l - ox, t - oy, r_ - ox, b - oy), None)
        for pad in fp.Pads():
            if pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                bb = pad.GetBoundingBox()
                space.add((mm2(bb.GetLeft()) - ox - 0.3, mm2(bb.GetTop()) - oy - 0.3,
                           mm2(bb.GetRight()) - ox + 0.3, mm2(bb.GetBottom()) - oy + 0.3), None)
    for f in forbid:
        space.add(tuple(f), None)

    def rect(ref, st):
        l, t, r_, b = geo[ref].rot[st[2]][1]
        return (st[0] + l - GAP / 2, st[1] + t - GAP / 2, st[0] + r_ + GAP / 2, st[1] + b + GAP / 2)

    def legal(ref, st, ignore):
        R = rect(ref, st)
        z = regions[ref]
        if R[0] < z[0] or R[1] < z[1] or R[2] > z[2] or R[3] > z[3]:
            return False
        if ref in home and (abs(st[0] - home[ref][0]) > ics[ref] or abs(st[1] - home[ref][1]) > ics[ref]):
            return False
        return space.clear(R, ignore)

    # ---- nets
    padpos = {}                       # (ref) -> [(x, y, net)] absolute
    fixedpads = {}                    # net -> [(x, y, ref)] pads on parts that do not move
    fpos = {}                         # (ref, pad number) -> (x, y, net) for parts that do not move
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref in movset:
            continue
        for x, y, n in pads_of(fp, mm2):
            fixedpads.setdefault(n, []).append((x - ox, y - oy, ref))
        for pad in fp.Pads():
            q = pad.GetPosition()
            n = pad.GetNetname()
            fpos[(ref, pad.GetNumber())] = (mm2(q.x) - ox, mm2(q.y) - oy, '' if not n or n.startswith('unconnected-') else n)
    netsize = {}
    for p in parts:
        for n in p['pins'].values():
            netsize[n] = netsize.get(n, 0) + 1
    def pads_now(ref, st):
        return [(st[0] + dx, st[1] + dy, n) for dx, dy, n in geo[ref].rot[st[2]][0]]
    for r in mov:
        padpos[r] = pads_now(r, S[r])
    small_nets = {}                   # net -> set of movable refs
    for r in mov:
        for _, _, n in padpos[r]:
            if n and n != 'GND' and n not in POWER:
                small_nets.setdefault(n, set()).add(r)
    group_of = {p['ref']: p['grp'] for p in parts}
    # targets of big nets: pads of parts of the same group that are not small parts (ICs included, as they move)
    def big_targets(ref, n):
        g = group_of.get(ref)
        t = [(x, y) for x, y, rr in fixedpads.get(n, ()) if group_of.get(rr) == g]
        for ic in ics:
            if group_of.get(ic) == g:
                t += [(x, y) for x, y, nn in padpos[ic] if nn == n]
        if not t:
            t = [(x, y) for x, y, rr in fixedpads.get(n, ())]
        return t

    def net_cost(n):
        pts = [(x, y) for x, y, _ in fixedpads.get(n, ())]
        for r in small_nets[n]:
            pts += [(x, y) for x, y, nn in padpos[r] if nn == n]
        return net_w(n) * mst_boards(pts)

    def big_cost(ref):
        if ref in ics:
            return 0.0
        c = 0.0
        decap = ref.startswith('C') and any(n == 'GND' for _, _, n in padpos[ref])
        for x, y, n in padpos[ref]:
            if decap and n and n != 'GND' and n not in POWER:
                # a capacitor to GND on a pin of its own group's IC (charger input, ADC reference...): next to that pin
                g = group_of.get(ref)
                t = [(a, b) for a, b, rr in fixedpads.get(n, ()) if group_of.get(rr) == g and rr[0] in 'UL']
                for ic in ics:
                    if group_of.get(ic) == g:
                        t += [(a, b) for a, b, nn in padpos[ic] if nn == n]
                if t:
                    c += DECAP_W * min(math.hypot(x - a, y - b) for a, b in t)
                continue
            if n in POWER:
                t = big_targets(ref, n)
                if t:
                    w = DECAP_W if ref.startswith('C') else 1.0
                    c += w * min(math.hypot(x - a, y - b) for a, b in t)
        return c

    NC = {n: net_cost(n) for n in small_nets}
    BC = {r: big_cost(r) for r in small}
    total = sum(NC.values()) + sum(BC.values())
    # ---- legal start: ICs at the nearest legal spot to home, then each small part at the nearest legal spot
    # to the middle of the pads it connects to (most-connected parts first)
    OFFS = sorted(((i * 0.5, j * 0.5) for i in range(-60, 61) for j in range(-60, 61)), key=lambda o: math.hypot(*o))
    stuck = []

    def settle(r, x, y, rots, limit=None):
        for dx, dy in OFFS:
            if limit is not None and (abs(dx) > limit or abs(dy) > limit):
                continue
            for rot in rots:
                st = [snap(x + dx), snap(y + dy), rot]
                if legal(r, st, (r,)):
                    return st
        return None

    def snap(v):
        return round(v / GRID) * GRID

    for r in ics:
        st = settle(r, home[r][0], home[r][1], (S[r][2], (S[r][2] + 180) % 360, (S[r][2] + 90) % 360, (S[r][2] + 270) % 360), ics[r])
        if st is None:                  # no legal spot near home (tight fixed neighbours): keep it where it is
            stuck.append(r); st = S[r]
        S[r] = st; padpos[r] = pads_now(r, st); space.add(rect(r, st), r)
    icmove = [r for r in ics if r not in stuck]
    cluster = {r: [m for m in mov if m != r and m not in stuck and group_of.get(m) == group_of.get(r)] for r in icmove}
    # turning a footprint by +90 moves a pad at (dx, dy) to R90(dx, dy): find the sense from an IC's own pads
    g0 = geo[icmove[0]].rot
    (ax, ay, _), (bx, by, _) = g0[0][0][0], g0[90][0][0]
    R90 = (lambda dx, dy: (dy, -dx)) if abs(ay - bx) + abs(-ax - by) < 1e-3 else (lambda dx, dy: (-dy, dx))

    def target(r):
        pts = []
        for dx, dy, n in geo[r].rot[0][0]:
            if n == 'GND' or not n:
                continue
            if n in POWER:
                t = big_targets(r, n)
            else:
                t = [(x, y) for x, y, _ in fixedpads.get(n, ())] + [(x, y) for ic in ics for x, y, nn in padpos[ic] if nn == n]
            if t:
                pts.append(min(t, key=lambda q: math.hypot(q[0] - S[r][0], q[1] - S[r][1])))
        if not pts:
            return S[r][0], S[r][1]
        return sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)

    order = sorted(small, key=lambda r: -len(geo[r].rot[0][0]))
    for r in order:
        x, y = target(r)
        st = settle(r, x, y, (0, 90, 180, 270)) or settle(r, S[r][0], S[r][1], (0, 90, 180, 270))
        if st is None:
            stuck.append(r); st = S[r]
        S[r] = st; padpos[r] = pads_now(r, st); space.add(rect(r, st), r)
    NC = {n: net_cost(n) for n in small_nets}
    BC = {r: big_cost(r) for r in small}
    total = sum(NC.values()) + sum(BC.values())
    log('optimiser: %d small parts, %d ICs, legal start cost %.0f mm, no legal spot: %s' % (len(small), len(ics), total, stuck))
    # parts illegal at the start may move anywhere legal; they are pulled out first
    nets_of = {r: {n for _, _, n in padpos[r] if n in small_nets} for r in mov}
    dependents = {ic: [r for r in small if group_of.get(r) == group_of.get(ic)] for ic in ics}

    def apply(changes):
        """changes: {ref: new state}; returns delta cost and an undo record."""
        old = {r: (S[r], padpos[r]) for r in changes}
        nets = set()
        for r in changes:
            nets |= nets_of[r]
        brefs = set(r for r in changes if r in BC)
        for r in changes:
            if r in ics:
                brefs.update(dependents[r])
        before = sum(NC[n] for n in nets) + sum(BC[r] for r in brefs)
        for r, st in changes.items():
            S[r] = st; padpos[r] = pads_now(r, st)
        newNC = {n: net_cost(n) for n in nets}
        newBC = {r: big_cost(r) for r in brefs}
        after = sum(newNC.values()) + sum(newBC.values())
        return after - before, (old, newNC, newBC)

    def commit(undo):
        _, newNC, newBC = undo
        NC.update(newNC); BC.update(newBC)

    def revert(undo):
        old, _, _ = undo
        for r, (st, pp) in old.items():
            S[r] = st; padpos[r] = pp

    def snap(v):
        return round(v / GRID) * GRID

    # ---- pin swaps: each group is a list of slots, a slot a list of (ref, pad) that carry the same net
    # (a J13 pin and the same J14 pin); the nets of two slots of a group may be exchanged
    swaps = swaps or []
    def slot_net(slot):
        ref, num = slot[0]
        if ref in geo:
            return geo[ref].rot[0][0][geo[ref].nums.index(num)][2]
        return fpos[(ref, num)][2]

    def set_slot_net(slot, net):
        for ref, num in slot:
            if ref in geo:
                i = geo[ref].nums.index(num)
                for rr in geo[ref].rot:
                    pl = geo[ref].rot[rr][0]
                    pl[i] = (pl[i][0], pl[i][1], net)
                padpos[ref] = pads_now(ref, S[ref])
            else:
                x, y, old = fpos[(ref, num)]
                if old:
                    fixedpads[old].remove((x, y, ref))
                if net:
                    fixedpads.setdefault(net, []).append((x, y, ref))
                fpos[(ref, num)] = (x, y, net)

    for g in swaps:
        for slot in g:
            n = slot_net(slot)
            if n and n not in small_nets:
                small_nets[n] = set()
                NC[n] = net_cost(n)
    total = sum(NC.values()) + sum(BC.values())
    swapped = 0

    def try_swap(g, T):
        nonlocal total, swapped
        a, b = random.sample(g, 2)
        na, nb = slot_net(a), slot_net(b)
        if na == nb:
            return
        nets = [n for n in (na, nb) if n]
        before = sum(NC[n] for n in nets)
        set_slot_net(a, nb); set_slot_net(b, na)
        new = {n: net_cost(n) for n in nets}
        d = sum(new.values()) - before
        if d <= 0 or random.random() < math.exp(-d / T):
            NC.update(new); total += d; swapped += 1
        else:
            set_slot_net(a, na); set_slot_net(b, nb)

    smalls = list(small)
    bysig = {}
    for r in smalls:
        bysig.setdefault(P[r]['fp'], []).append(r)
    T0, T1 = 6.0, 0.02
    acc = 0
    for it in range(iters):
        frac = it / iters
        T = T0 * (T1 / T0) ** frac
        sig = max(0.4, 12.0 * (1 - frac) ** 2)
        u = random.random()
        if swaps and random.random() < 0.08:
            try_swap(random.choice(swaps), T)
            continue
        if u < 0.04 and icmove:
            # an IC alone: turn it or nudge it
            r = random.choice(icmove)
            st = S[r]
            v = random.random()
            if v < 0.4:
                new = [st[0], st[1], (st[2] + random.choice((90, 180, 270))) % 360]
            elif v < 0.8:
                new = [snap(st[0] + random.gauss(0, 0.8)), snap(st[1] + random.gauss(0, 0.8)), st[2]]
            else:                        # a long jump, so an IC can reach a free spot far away
                js = max(1.0, 30.0 * (1 - frac) ** 2)
                new = [snap(st[0] + random.gauss(0, js)), snap(st[1] + random.gauss(0, js)), random.choice((0, 90, 180, 270))]
            changes = {r: new}
        elif u < 0.10 and icmove:
            # an IC with its own group's parts, as one block: shift it, or turn it about the IC
            r = random.choice(icmove)
            st = S[r]
            mem = [r] + cluster[r]
            if random.random() < 0.7:
                gs = max(0.5, 10.0 * (1 - frac) ** 2)
                dx, dy = snap(random.gauss(0, gs)), snap(random.gauss(0, gs))
                changes = {m: [snap(S[m][0] + dx), snap(S[m][1] + dy), S[m][2]] for m in mem}
            else:
                k = random.choice((1, 2, 3))
                changes = {}
                for m in mem:
                    dx, dy = S[m][0] - st[0], S[m][1] - st[1]
                    for _ in range(k):
                        dx, dy = R90(dx, dy)
                    changes[m] = [snap(st[0] + dx), snap(st[1] + dy), (S[m][2] + 90 * k) % 360]
        elif u < 0.25:
            r = random.choice(smalls)
            peers = bysig[P[r]['fp']]
            if len(peers) < 2:
                continue
            r2 = random.choice(peers)
            if r2 == r or regions[r] != regions[r2]:
                continue
            a, b = S[r], S[r2]
            changes = {r: [b[0], b[1], random.choice((b[2], a[2], (b[2] + 180) % 360))],
                       r2: [a[0], a[1], random.choice((a[2], b[2], (a[2] + 180) % 360))]}
        else:
            r = random.choice(smalls)
            st = S[r]
            rot = st[2] if random.random() < 0.7 else random.choice((0, 90, 180, 270))
            changes = {r: [snap(st[0] + random.gauss(0, sig)), snap(st[1] + random.gauss(0, sig)), rot]}
        # legality: take the moving parts out, test, put back
        for r in changes:
            space.remove(rect(r, S[r]), r)
        ok = all(legal(r, st, tuple(changes)) for r, st in changes.items())
        if ok and len(changes) == 2:
            (ra, sa), (rb, sb) = changes.items()
            A, B = rect(ra, sa), rect(rb, sb)
            ok = not (A[0] < B[2] and B[0] < A[2] and A[1] < B[3] and B[1] < A[3])
        if not ok:
            for r in changes:
                space.add(rect(r, S[r]), r)
            continue
        d, undo = apply(changes)
        if d <= 0 or random.random() < math.exp(-d / T):
            commit(undo); total += d; acc += 1
        else:
            revert(undo)
        for r in changes:
            space.add(rect(r, S[r]), r)
        if it % 50000 == 0:
            log('  it %6d T %.3f cost %.0f' % (it, T, total))
    # polish: each small part tries every legal spot within 8 mm of where it is and 5 mm of its ideal point
    # (0.5 mm steps) and every rotation, best kept
    PO = [(i * 0.5, j * 0.5) for i in range(-16, 17) for j in range(-16, 17)]
    PT = [(i * 0.5, j * 0.5) for i in range(-10, 11) for j in range(-10, 11)]
    for rnd in range(3):
        gain = 0.0
        for r in small:
            space.remove(rect(r, S[r]), r)
            x0, y0, r0 = S[r]
            tx, ty = target(r)              # also spots around the part's ideal point (the middle of its pads' targets)
            cands = [(x0 + dx, y0 + dy) for dx, dy in PO] + [(tx + dx, ty + dy) for dx, dy in PT]
            for cx, cy in cands:
                for rot in (0, 90, 180, 270):
                    st = [snap(cx), snap(cy), rot]
                    if not legal(r, st, (r,)):
                        continue
                    d, undo = apply({r: st})
                    if d < -1e-6:
                        commit(undo); gain -= d
                    else:
                        revert(undo)
            space.add(rect(r, S[r]), r)
        log('  polish round %d: -%.1f' % (rnd + 1, gain))
        if gain < 1:
            break
    # exact total
    total = sum(net_cost(n) for n in small_nets) + sum(big_cost(r) for r in small)
    # apply to the board
    for r in mov:
        fp = fps[r]
        fp.SetOrientationDegrees(S[r][2])
        fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(S[r][0] + ox), pcbnew.FromMM(S[r][1] + oy)))
    bad = [r for r in mov if r not in stuck and not legal(r, S[r], (r,) + tuple(stuck))]
    log('optimiser: end cost %.0f mm, moves accepted %d, illegal at end: %s' % (total, acc, bad))
    if swaps:
        log('optimiser: pin swaps accepted %d' % swapped)
    assign = {}
    for g in swaps:
        for slot in g:
            for ref, num in slot:
                assign.setdefault(ref, {})[num] = slot_net(slot)
    return total, assign
