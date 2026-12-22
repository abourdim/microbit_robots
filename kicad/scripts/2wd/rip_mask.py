"""rip_mask.py board : delete signal tracks that run under bare-copper art (mask openings); prints their nets and widths"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); out = {}
art = {c: [d.GetEffectiveShape() for d in b.GetDrawings() if d.GetLayer() == m] for c, m in ((pcbnew.F_Cu, pcbnew.F_Mask), (pcbnew.B_Cu, pcbnew.B_Mask))}
for t in list(b.GetTracks()):
    if t.GetClass() == 'PCB_TRACK' and t.GetNetname() != 'GND' and any(a.Collide(t.GetEffectiveShape(), pcbnew.FromMM(.05)) for a in art[t.GetLayer()]):
        out[t.GetNetname()] = pcbnew.ToMM(t.GetWidth()); b.Delete(t)
pcbnew.SaveBoard(sys.argv[1], b)
for n, w in out.items(): print('RIP', n, w)
