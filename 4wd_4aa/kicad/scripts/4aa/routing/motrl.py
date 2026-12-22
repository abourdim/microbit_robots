import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); FM=pcbnew.FromMM; M=pcbnew.ToMM; V=pcbnew.VECTOR2I
for t in b.GetDrawings():
    if isinstance(t,pcbnew.PCB_TEXT) and t.GetText()=='MOT RL':
        print('at',M(t.GetPosition().x),M(t.GetPosition().y),t.GetTextAngleDegrees())
        if M(t.GetPosition().x)<100: t.SetPosition(V(FM(102.6),FM(116.4)))
b.Save(sys.argv[2])
