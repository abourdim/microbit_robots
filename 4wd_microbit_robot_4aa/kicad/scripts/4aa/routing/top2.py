import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); M=pcbnew.ToMM; FM=pcbnew.FromMM; V=pcbnew.VECTOR2I
def place(r,x,y,a):
    f=b.FindFootprintByReference(r)
    if f.IsFlipped(): f.Flip(f.GetPosition(),False)
    f.SetOrientationDegrees(a); f.SetPosition(V(FM(x),FM(y)))
place('F1',101.2,139.5,90); place('C22',161.71,142.55,180); place('C9',147.0,140.0,0); place('C11',96.0,106.0,90)
B=pcbnew.B_SilkS; F=pcbnew.F_SilkS
for d in list(b.GetDrawings()):
    if isinstance(d,pcbnew.PCB_TEXT) and d.GetLayer()==B and d.GetText() in ('BATTERY IN','screw','JST','ON/OFF','+','-') and M(d.GetPosition().y)>140 and 100<M(d.GetPosition().x)<165:
        b.Remove(d)
def txt(s,x,y,sz=0.7):
    t=pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(F); t.SetTextSize(V(FM(sz),FM(sz))); t.SetTextThickness(FM(sz*0.15)); t.SetPosition(V(FM(x),FM(y))); b.Add(t)
txt('+',103.46,144.75); txt('-',106.0,144.75); txt('+',157.0,143.45); txt('-',159.0,143.45)
b.Save(sys.argv[2])
