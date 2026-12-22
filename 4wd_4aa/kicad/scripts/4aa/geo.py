import pcbnew,sys,json
b=pcbnew.LoadBoard(sys.argv[1]); out={'fp':[],'edge':[]}
M=pcbnew.ToMM
for f in b.GetFootprints():
    side='B' if f.IsFlipped() else 'F'
    cy=f.GetCourtyard(pcbnew.B_CrtYd if side=='B' else pcbnew.F_CrtYd)
    bb=cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
    out['fp'].append(dict(ref=f.GetReference(),val=f.GetValue(),side=side,x=M(f.GetPosition().x),y=M(f.GetPosition().y),
      bb=[M(bb.GetLeft()),M(bb.GetTop()),M(bb.GetRight()),M(bb.GetBottom())],
      pads=[[M(p.GetPosition().x),M(p.GetPosition().y),p.GetNetname()] for p in f.Pads()]))
    for d in f.GraphicalItems():
        if d.GetLayer()==pcbnew.Edge_Cuts: out['edge'].append([[M(p.x),M(p.y)] for p in d.GetCorners()] if d.GetShape()==pcbnew.SHAPE_T_RECT else [[M(d.GetStart().x),M(d.GetStart().y)],[M(d.GetEnd().x),M(d.GetEnd().y)]])
for d in b.GetDrawings():
    if d.GetLayer()!=pcbnew.Edge_Cuts: continue
    s=d.GetShape()
    if s==pcbnew.SHAPE_T_SEGMENT: pts=[d.GetStart(),d.GetEnd()]
    elif s in (pcbnew.SHAPE_T_ARC,pcbnew.SHAPE_T_CIRCLE,pcbnew.SHAPE_T_RECT,pcbnew.SHAPE_T_POLY,pcbnew.SHAPE_T_BEZIER):
        poly=pcbnew.SHAPE_POLY_SET(); d.TransformShapeToPolygon(poly,pcbnew.Edge_Cuts,0,5000,pcbnew.ERROR_INSIDE)
        o=poly.Outline(0); pts=[o.CPoint(i) for i in range(o.PointCount())]
        if s==pcbnew.SHAPE_T_ARC:
            sh=d.GetEffectiveShape(); 
            pts=[d.GetStart(),d.GetArcMid(),d.GetEnd()]
            # finer arc
            c=d.GetCenter(); import math
            r=d.GetRadius(); a0=math.atan2(d.GetStart().y-c.y,d.GetStart().x-c.x); 
            ang=d.GetArcAngle().AsRadians()
            pts=[pcbnew.VECTOR2I(int(c.x+r*math.cos(a0+ang*i/16)),int(c.y+r*math.sin(a0+ang*i/16))) for i in range(17)]
        elif s==pcbnew.SHAPE_T_CIRCLE: pts=pts+[pts[0]]
    else: continue
    out['edge'].append([[M(p.x),M(p.y)] for p in pts])
json.dump(out,open(sys.argv[2],'w')); print(len(out['fp']),len(out['edge']))
