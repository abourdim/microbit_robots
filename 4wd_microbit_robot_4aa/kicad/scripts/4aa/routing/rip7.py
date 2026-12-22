import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM
x0,y0,x1,y1=[float(v) for v in sys.argv[3].split(',')]
keep={'GND','/BAT_RAW','VMOT','/BAT+','/BAT_REV','/BAT_F'}
for z in b.Zones(): z.UnFill()
nets=set(); n=0
for t in list(b.GetTracks()):
    bb=t.GetBoundingBox(); net=t.GetNetname()
    if net in keep: continue
    if M(bb.GetRight())>x0 and M(bb.GetLeft())<x1 and M(bb.GetBottom())>y0 and M(bb.GetTop())<y1:
        nets.add(net); b.Remove(t); n+=1
print('ripped',n,' '.join(sorted(nets)))
open('rip7_nets.txt','w').write('\n'.join(sorted(nets)))
b.Save(sys.argv[2])
