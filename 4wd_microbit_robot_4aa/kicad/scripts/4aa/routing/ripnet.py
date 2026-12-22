import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); n=0
for t in list(b.GetTracks()):
    if t.GetNetname() in sys.argv[3:]: b.Remove(t); n+=1
print('ripped',n); b.Save(sys.argv[2])
