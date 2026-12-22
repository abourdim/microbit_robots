import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM
x0,y0,x1,y1=[float(v) for v in sys.argv[3].split(',')]
nets=set(); n=0
for t in list(b.GetTracks()):
    bb=t.GetBoundingBox()
    if M(bb.GetRight())>x0 and M(bb.GetLeft())<x1 and M(bb.GetBottom())>y0 and M(bb.GetTop())<y1 and (t.GetNetname()!='GND' or t.GetClass()=='PCB_TRACK'):
        nets.add(t.GetNetname()); b.Remove(t); n+=1
print('ripped',n,' '.join(sorted(nets)))
open('rip4_nets.txt','w').write('\n'.join(sorted(nets)))
b.Save(sys.argv[2])
