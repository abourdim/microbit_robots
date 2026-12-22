import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
def place(r,x,y,a,top=True):
    f=b.FindFootprintByReference(r)
    if f.IsFlipped()==top: f.Flip(f.GetPosition(),False)
    f.SetOrientationDegrees(a); f.SetPosition(V(FM(x),FM(y)))
    c=f.GetCourtyard(pcbnew.F_CrtYd if top else pcbnew.B_CrtYd)
    bb=c.BBox() if c.OutlineCount() else f.GetBoundingBox(False,False)
    print(r,[(p.GetNumber(),round(M(p.GetPosition().x),2),round(M(p.GetPosition().y),2)) for p in f.Pads()],'crt',[round(M(v),2) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())])
place('J3',103.46,149.0,0)
place('J1',157.0,145.95,0)
place('SW1',146.5,150.4,0)
b.Save(sys.argv[2])
