import pcbnew,sys,math
b=pcbnew.LoadBoard(sys.argv[1]); FM=pcbnew.FromMM; M=pcbnew.ToMM
gnd=b.FindNet('GND'); zs=[z for z in b.Zones() if z.GetNetname()=='GND']
for z in zs:
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL); z.SetLocalClearance(FM(0.25)); z.SetMinThickness(FM(0.2))
filler=pcbnew.ZONE_FILLER(b)
def fills():
    filler.Fill(b.Zones()); return [ (z.GetLayer(), z.GetFilledPolysList(z.GetLayer())) for z in zs]
def inside_all(F,x,y,r):
    pts=[(x,y)]+[(x+r*math.cos(a*math.pi/4),y+r*math.sin(a*math.pi/4)) for a in range(8)]
    for L,poly in F:
        for px,py in pts:
            if not poly.Contains(pcbnew.VECTOR2I(FM(px),FM(py))): return False
    return True
F=fills()
bb=b.GetBoardEdgesBoundingBox(); n=0
step=float(sys.argv[3]) if len(sys.argv)>3 else 3.0
y=M(bb.GetTop())+1
vias=[]
while y<M(bb.GetBottom()):
    x=M(bb.GetLeft())+1
    while x<M(bb.GetRight()):
        if inside_all(F,x,y,0.6): vias.append((x,y))
        x+=step
    y+=step
for x,y in vias:
    v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(FM(x),FM(y))); v.SetWidth(FM(0.6)); v.SetDrill(FM(0.3)); v.SetNet(gnd); b.Add(v)
print('vias',len(vias))
filler.Fill(b.Zones()); b.Save(sys.argv[2])
