import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); FM=pcbnew.FromMM
x,y,r=map(float,sys.argv[3:6]); nets=sys.argv[6].split(',')
c=pcbnew.VECTOR2I(FM(x),FM(y)); n=0
for t in list(b.GetTracks()):
    if t.GetNetname() in nets and t.GetEffectiveShape(t.GetLayer()).Collide(pcbnew.SHAPE_CIRCLE(c,FM(0.01)),FM(r)): b.Delete(t); n+=1
print('ripped',n); b.Save(sys.argv[2])
