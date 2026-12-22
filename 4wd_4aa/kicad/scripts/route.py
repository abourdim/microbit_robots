"""Wire the pins of each schematic box: a grid maze router (2.54 mm grid, orthogonal wires).

Rules that keep the drawing electrically exact in KiCad:
- a wire never passes over a pin end, a symbol body or another net's label text;
- two nets may cross only at right angles, both running straight through the crossing cell,
  so no wire end ever lands on another net's wire;
- a pin is left only outward (along its own direction).
A pin that cannot be reached keeps its label, so connectivity never depends on the router."""
import heapq

G = 2.54
STATS = {'offgrid': [], 'failed': [], 'routed': 0}
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def cell(x, y):
    cx, cy = x / G, y / G
    rx, ry = round(cx), round(cy)
    if abs(cx - rx) > 1e-3 or abs(cy - ry) > 1e-3:
        return None
    return rx, ry


class Box:
    def __init__(self, x0, y0, x1, y1):
        self.c0 = (int(-(-x0 // G)) + 1, int(-(-y0 // G)) + 1)        # stay a cell inside the dashed frame
        self.c1 = (int(x1 // G) - 1, int(y1 // G) - 1)
        self.hard = set()          # nobody passes
        self.owned = {}            # cell -> net that may use it (label text, pin ends)
        self.use = {}              # cell -> {net: set of axes 'h'/'v'}
        self.edges = {}            # net -> set of frozenset({a, b})
        self.nodes = {}            # net -> set of cells that are pins / bends / junctions (no crossing there)
        self.pin_dir = {}          # pin cell -> outward step

    def inside(self, c):
        return self.c0[0] <= c[0] <= self.c1[0] and self.c0[1] <= c[1] <= self.c1[1]

    def free_for(self, c, net):
        if c in self.hard:
            return False
        o = self.owned.get(c)
        return o is None or o == net


def axis(d):
    return 'h' if d[1] == 0 else 'v'


def route_box(rect, bparts, pins_sch, OUT, POWER, nets, CH, extra_label_len, also_out=()):
    """Returns (wires [(x0,y0,x1,y1)], junctions [(x,y)], nolabel {(ref,pin)}) for one box."""
    B = Box(*rect)
    term = {}                                   # net -> [(cell, outward, ref, pin)]
    offgrid = set()
    labels_out = {}                             # net -> True if the net also leaves the box
    in_box = {p['ref'] for p in bparts}
    for p in bparts:
        ox, oy = p['_at']
        pl = [(num, ox + dx, oy + dy, a) for num, dx, dy, a in pins_sch(p)]
        cells = []
        for num, x, y, a in pl:
            c = cell(x, y)
            if c is None:
                offgrid.add((p['ref'], num)); continue
            cells.append((c, OUT[a]))
        if cells:
            xs = [c[0] for c, _ in cells]; ys = [c[1] for c, _ in cells]
            l, r, t, b = min(xs), max(xs), min(ys), max(ys)
            sides = {d for _, d in cells}
            if len(cells) >= 3:
                if (-1, 0) not in sides: l -= 2
                if (1, 0) not in sides: r += 2
                if (0, -1) not in sides: t -= 2
                if (0, 1) not in sides: b += 2
            # a 2-pin part blocks only its body line between the pin ends (the bbox below)
            for i in range(l, r + 1):
                for j in range(t, b + 1):
                    B.hard.add((i, j))
        skip = p.get('_skip', set())
        for num, x, y, a in pl:
            c = cell(x, y)
            if c is None:
                continue
            d = OUT[a]
            B.hard.add(c)
            net = p['pins'].get(num)
            if net in POWER:                  # power symbol drawn outward from the pin
                for k in range(1, 3):
                    B.hard.add((c[0] + d[0] * k, c[1] + d[1] * k))
                continue
            if not net or num in skip:
                continue
            B.pin_dir[c] = d
            term.setdefault(net, []).append((c, d, p['ref'], num))
            if net in also_out or any(m[0] not in in_box for m in nets[net]):
                labels_out[net] = True

    # label of a net that leaves the box: on its first pin, text outward and above the wire line
    label_pin = {}
    for net, ts in term.items():
        if labels_out.get(net) or len(ts) == 1:
            c, d, ref, num = ts[0]
            label_pin[net] = (ref, num)
            L = int((len(net) * CH + extra_label_len) / G) + 1
            for k in range(0, L + 1):
                base = (c[0] + d[0] * k, c[1] + d[1] * k)
                side = (0, -1) if d[1] == 0 else (-1, 0)
                for s in (0,):                       # text sits between this grid line and the next
                    cc = (base[0] + side[0] * s, base[1] + side[1] * s)
                    if cc not in B.hard:
                        B.owned[cc] = net
    # the outward cell of every pin belongs to that pin's net
    for net, ts in term.items():
        for c, d, ref, num in ts:
            oc = (c[0] + d[0], c[1] + d[1])
            if oc not in B.hard:
                B.owned.setdefault(oc, net)

    # stacked pins (same point, same net) are one terminal; the others follow the first
    stacked = {}
    for net in list(term):
        uniq = {}
        for t_ in term[net]:
            if t_[0] in uniq:
                stacked.setdefault((uniq[t_[0]][2], uniq[t_[0]][3]), []).append((t_[2], t_[3]))
            else:
                uniq[t_[0]] = t_
        term[net] = list(uniq.values())
    routed = set()
    order = sorted(term, key=lambda n: (len(term[n]), n))
    for net in order:
        ts = term[net]
        if len(ts) < 2:
            continue
        tree_pins = {ts[0][0]}
        tree_wire = set()
        B.edges.setdefault(net, set()); B.nodes.setdefault(net, set()).add(ts[0][0])
        ok_any = False
        for c, d, ref, num in ts[1:]:
            path = astar(B, net, c, d, tree_pins, tree_wire)
            if path is None:
                STATS['failed'].append((net, ref, num)); continue
            ok_any = True
            commit(B, net, path)
            tree_pins.add(c)
            tree_wire.update(path[1:-1])
            if path[-1] not in tree_pins:
                tree_wire.add(path[-1])
            routed.add((ref, num))
        if ok_any:
            routed.add((ts[0][2], ts[0][3]))

    # pins that need no label: routed pins of nets that stay in the box, and routed pins other
    # than the label pin of nets that leave it
    nolabel = set()
    for first, others in stacked.items():      # a stacked pin is drawn by its first pin's label or wire
        nolabel.update(others)
    for net, ts in term.items():
        for c, d, ref, num in ts:
            if (ref, num) in routed and label_pin.get(net) != (ref, num):
                nolabel.add((ref, num))
        if not labels_out.get(net) and any((r, n) in routed for _, _, r, n in ts):
            pass
    # a fully routed net that stays in the box has no label at all, but a net that is only partly
    # routed needs a label on the tree too: keep the first pin's label in that case
    for net, ts in term.items():
        if labels_out.get(net):
            continue
        rt = [(r, n) for _, _, r, n in ts if (r, n) in routed]
        un = [(r, n) for _, _, r, n in ts if (r, n) not in routed]
        if rt and un:
            nolabel.discard(rt[0])
    STATS['offgrid'] += sorted(offgrid)
    wires, juncs = segments(B)
    return wires, juncs, nolabel


def astar(B, net, start, sdir, tree_pins, tree_wire):
    """Path of cells from start pin to the net's tree (a tree pin entered from outward, or a plain tree wire cell)."""
    first = (start[0] + sdir[0], start[1] + sdir[1])
    if not B.inside(first) or not B.free_for(first, net) or other_use(B, first, net):
        return None
    if first in tree_wire and first not in B.nodes.get('#x', ()):
        return [start, first]
    h = lambda c: min(abs(c[0] - t[0]) + abs(c[1] - t[1]) for t in (tree_pins | tree_wire))
    pq = [(h(first) + 1, 1, first, sdir, (start,))]
    seen = {}
    n = 0
    while pq and n < 60000:
        n += 1
        f, g, c, d, path = heapq.heappop(pq)
        key = (c, d)
        if seen.get(key, 1e9) <= g:
            continue
        seen[key] = g
        path = path + (c,)
        crossing = bool(other_use(B, c, net))
        for nd in DIRS:
            if nd == (-d[0], -d[1]):
                continue
            if crossing and nd != d:
                continue                       # go straight through a crossing
            nc = (c[0] + nd[0], c[1] + nd[1])
            # goal: a tree pin entered against its outward direction
            if nc in tree_pins:
                pd = B.pin_dir.get(nc)
                if pd and nd == (-pd[0], -pd[1]) and not crossing:
                    return list(path) + [nc]
                continue
            if nc in tree_wire and not crossing:
                if nc not in B.crossings(net):
                    return list(path) + [nc]
                continue
            if not B.inside(nc) or not B.free_for(nc, net):
                continue
            ou = other_use(B, nc, net)
            if ou:
                # crossing allowed: one other net, straight there, perpendicular to us, not a node
                if len(ou) > 1:
                    continue
                onet, axes = next(iter(ou.items()))
                if axes != {('v' if axis(nd) == 'h' else 'h')} or nc in B.nodes.get(onet, ()):
                    continue
                nxt = (nc[0] + nd[0], nc[1] + nd[1])
                if not B.inside(nxt) or not B.free_for(nxt, net) or nxt in B.hard:
                    continue
            if nc in path:
                continue
            ng = g + 1 + (3 if nd != d else 0) + (2 if ou else 0)
            heapq.heappush(pq, (ng + h(nc), ng, nc, nd, path))
    return None


def other_use(B, c, net):
    u = B.use.get(c)
    if not u:
        return {}
    return {k: v for k, v in u.items() if k != net}


def _crossings(self, net):
    return {c for c, u in self.use.items() if net in u and len(u) > 1}


Box.crossings = _crossings


def commit(B, net, path):
    E = B.edges[net]
    for a, b in zip(path, path[1:]):
        E.add(frozenset((a, b)))
        ax = 'h' if a[1] == b[1] else 'v'
        B.use.setdefault(a, {}).setdefault(net, set()).add(ax)
        B.use.setdefault(b, {}).setdefault(net, set()).add(ax)
    # nodes: ends, bends and the joint
    nodes = B.nodes[net]
    nodes.add(path[0]); nodes.add(path[-1])
    for a, b, c in zip(path, path[1:], path[2:]):
        if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]):
            nodes.add(b)


def segments(B):
    wires, juncs = [], []
    for net, E in B.edges.items():
        adj = {}
        for e in E:
            a, b = tuple(e)
            adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
        def is_break(c):
            ns = adj[c]
            if len(ns) != 2 or c in B.pin_dir:
                return True
            a, b = list(ns)
            return not (a[0] == b[0] == c[0] or a[1] == b[1] == c[1])
        done = set()
        for c in adj:
            if not is_break(c):
                continue
            for nb in adj[c]:
                e = frozenset((c, nb))
                if e in done:
                    continue
                prev, cur = c, nb
                done.add(e)
                while not is_break(cur):
                    nxt = [x for x in adj[cur] if x != prev][0]
                    done.add(frozenset((cur, nxt)))
                    prev, cur = cur, nxt
                wires.append((c[0] * G, c[1] * G, cur[0] * G, cur[1] * G))
        for c, ns in adj.items():
            if len(ns) + (1 if c in B.pin_dir else 0) >= 3:
                juncs.append((c[0] * G, c[1] * G))
    return wires, juncs
