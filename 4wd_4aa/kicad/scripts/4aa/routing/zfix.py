import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); FM=pcbnew.FromMM; M=pcbnew.ToMM
for z in b.Zones():
  o=z.Outline().Outline(0)
  for i in range(o.PointCount()):
    p=o.CPoint(i)
    if M(p.y)>160: o.SetPoint(i,pcbnew.VECTOR2I(p.x,FM(166.0)))
b.Save(sys.argv[2])
