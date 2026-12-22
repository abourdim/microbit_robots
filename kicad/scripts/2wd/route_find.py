"""two-layer grid A* between the copper islands of the dumped net (system python, PIL + numpy): route_find.py in.json out.json"""
import json, sys, heapq
import numpy as np
from PIL import Image, ImageDraw
d = json.load(open(sys.argv[1])); G = 0.1; X0, Y0, X1, Y1 = 62, 4, 204, 168; W, H = int((X1 - X0) / G), int((Y1 - Y0) / G)
w = d['w']; EC = 0.5; VR = 0.3
P = lambda p: [((x - X0) / G, (y - Y0) / G) for x, y in p]
def ras(polys, extra=()):
    im = Image.new('1', (W, H)); dr = ImageDraw.Draw(im)
    for p in polys:
        if len(p) > 2: dr.polygon(P(p), fill=1, outline=1)
    for (e, r) in extra:
        for a, c in zip(e, e[1:] + e[:1]): dr.line(P([a, c]), fill=1, width=int(2 * r / G) + 1)
    return im
def hol(im, r):
    dr = ImageDraw.Draw(im)
    for x, y, h in d['holes']:
        R = (h + r) / G; X, Y = P([(x, y)])[0]; dr.ellipse([X - R, Y - R, X + R, Y + R], fill=1)
    return np.array(im)
B = [np.array(ras(d['obs'][i], [(e, EC + w / 2) for e in d['edge']])) for i in (0, 1)]
VB = hol(ras(d['vobs'], [(e, EC + VR) for e in d['edge']]), 0.15 + 0.25)
new = []
own = d['own']
def crop(o):
    pts = [q for p in o['p'] for q in P(p)]; x0 = int(min(q[0] for q in pts)); y0 = int(min(q[1] for q in pts)); x1 = int(max(q[0] for q in pts)) + 2; y1 = int(max(q[1] for q in pts)) + 2
    im = Image.new('1', (x1 - x0, y1 - y0)); dr = ImageDraw.Draw(im)
    for p in o['p']: dr.polygon([(x - x0, y - y0) for x, y in P(p)], fill=1, outline=1)
    return x0, y0, x1, y1, np.array(im)
m = [crop(o) for o in own]; par = list(range(len(own)))
def rt(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
first = {}
for i, o in enumerate(own):
    if o['id'] in first: par[rt(i)] = rt(first[o['id']])
    else: first[o['id']] = i
for i in range(len(own)):
    a = m[i]
    for j in range(i):
        c = m[j]
        if own[i]['l'] != own[j]['l'] or a[0] >= c[2] or c[0] >= a[2] or a[1] >= c[3] or c[1] >= a[3] or rt(i) == rt(j): continue
        x0, y0, x1, y1 = max(a[0], c[0]), max(a[1], c[1]), min(a[2], c[2]), min(a[3], c[3])
        if (a[4][y0 - a[1]:y1 - a[1], x0 - a[0]:x1 - a[0]] & c[4][y0 - c[1]:y1 - c[1], x0 - c[0]:x1 - c[0]]).any(): par[rt(i)] = rt(j)
g = {}
for i in range(len(own)): g.setdefault(rt(i), []).append(i)
gs = sorted(g.values(), key=len)
haspad = [q for q in gs if any(own[i]['pad'] for i in q)]; print('islands', len(gs), 'with pads', len(haspad)); gs = haspad
masks = [[np.zeros((H, W), bool), np.zeros((H, W), bool)] for _ in gs]
for k, q in enumerate(gs):
    for i in q: x0, y0, x1, y1, z = m[i]; masks[k][own[i]['l']][y0:y1, x0:x1] |= z
fail = 0
while len(masks) > 1:
    S = masks[0]; T = [sum(q[l] for q in masks[1:]) > 0 for l in (0, 1)]
    dist = {}; pq = []; prev = {}
    for l in (0, 1):
        for y, x in zip(*np.nonzero(S[l])): dist[(l, y, x)] = 0; pq.append((0, (int(l), int(y), int(x))))
    ty = np.concatenate([np.nonzero(T[l])[0] for l in (0, 1)]); tx = np.concatenate([np.nonzero(T[l])[1] for l in (0, 1)])
    bx = (tx.min(), tx.max(), ty.min(), ty.max())
    def h(y, x):
        a = max(bx[0] - x, 0, x - bx[1]); c = max(bx[2] - y, 0, y - bx[3]); return max(a, c) + .414 * min(a, c)
    pq = [(h(s[1], s[2]), s) for _, s in pq]; heapq.heapify(pq); end = None; done = set()
    while pq:
        f, s = heapq.heappop(pq)
        if s in done: continue
        done.add(s); l, y, x = s
        if T[l][y, x]: end = s; break
        for dy, dx, c in ((0, 1, 1), (0, -1, 1), (1, 0, 1), (-1, 0, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414), (0, 0, 25)):
            n = (l, y + dy, x + dx) if c != 25 else (1 - l, y, x)
            if not (0 <= n[1] < H and 0 <= n[2] < W): continue
            if c == 25:
                if VB[y, x]: continue
            elif B[l][n[1], n[2]] and not (T[l][n[1], n[2]] or S[l][n[1], n[2]]): continue
            q = prev.get(s); turn = 0 if q is None or (y - q[1], x - q[2]) == (dy, dx) else .3
            v = dist[s] + c + turn
            if v < dist.get(n, 1e9): dist[n] = v; prev[n] = s; heapq.heappush(pq, (v + h(n[1], n[2]), n))
    if not end:
        print('NO ROUTE for one island, size', len(gs[order[0]]) if 'order' in globals() else '', 'at', [round(X0 + G * float(np.mean(np.nonzero(S[0] | S[1])[1])), 1), round(Y0 + G * float(np.mean(np.nonzero(S[0] | S[1])[0])), 1)])
        fail += 1; masks.pop(0); continue
    path = [end]
    while path[-1] in prev: path.append(prev[path[-1]])
    print('route length mm', round(dist[end] * G, 1))
    run = [path[0]]
    for a, c, e in zip(path, path[1:], path[2:]):
        if (c[0] - a[0], c[1] - a[1], c[2] - a[2]) != (e[0] - c[0], e[1] - c[1], e[2] - c[2]): run.append(c)
    run.append(path[-1]); q = lambda s: [round(X0 + s[2] * G, 3), round(Y0 + s[1] * G, 3)]
    for a, c in zip(run, run[1:]):
        new.append({'via': q(a)} if a[0] != c[0] else {'l': a[0], 'a': q(a), 'b': q(c)})
    k = next(i for i in range(1, len(masks)) if masks[i][end[0]][end[1], end[2]])
    for l in (0, 1): masks[0][l] = masks[0][l] | masks[k][l]
    for l, y, x in path: masks[0][l][y, x] = True
    masks.pop(k)
json.dump(new, open(sys.argv[2], 'w')); print('items', len(new), 'failed islands', fail); sys.exit(1 if fail and not new else 0)
