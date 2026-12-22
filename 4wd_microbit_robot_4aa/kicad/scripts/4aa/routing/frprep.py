import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM
x0,y0,x1,y1=map(float,sys.argv[4].split(','))
for z in b.Zones(): z.UnFill()
nl=nu=0
for t in b.GetTracks():
    bb=t.GetBoundingBox()
    inside=M(bb.GetLeft())>x0 and M(bb.GetRight())<x1 and M(bb.GetTop())>y0 and M(bb.GetBottom())<y1
    t.SetLocked(not inside)
    if inside: nu+=1
    else: nl+=1
print('locked',nl,'free',nu)
b.Save(sys.argv[2])
print(pcbnew.ExportSpecctraDSN(b,sys.argv[3]))
