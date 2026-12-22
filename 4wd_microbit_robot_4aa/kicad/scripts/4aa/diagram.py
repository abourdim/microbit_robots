import json,sys,numpy as np,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,FancyBboxPatch
g=json.load(open(sys.argv[1])); P=json.load(open(sys.argv[2])); out=sys.argv[3]
m=np.load(sys.argv[4]); S=.25; X0=60
fp={f['ref']:f for f in g['fp']}
new=set(P['new']); moved=set(P['place'])-new
fig,ax=plt.subplots(figsize=(12,14.5),dpi=120)
ax.imshow(np.where(m,1.0,0.86),cmap='gray',vmin=0,vmax=1,extent=[X0,X0+m.shape[1]*S,m.shape[0]*S,0])
cols=['#e45756','#4c78a8','#54a24b','#b279a2','#f58518','#72b7b2','#9d755d','#eeca3b','#ff9da6','#79706e']
for i,(name,refs,_) in enumerate(P['groups']):
    bbs=[fp[r]['bb'] for r in refs if r in fp]
    x0=min(b[0] for b in bbs)-.4;y0=min(b[1] for b in bbs)-.4;x1=max(b[2] for b in bbs)+.4;y1=max(b[3] for b in bbs)+.4
    c=cols[i%len(cols)]
    ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc=c,alpha=.13,ec=c,lw=1.4))
    ax.text(x0+.3,y0-.4,name,fontsize=6.3,color=c,weight='bold',va='bottom')
H=[101,51.5,163,109.5]
ax.add_patch(Rectangle((H[0],H[1]),62,58,fc='#f2e3c6',ec='#c47c00',lw=2,alpha=.85))
ax.text(132,78,'4 × AA holder\nBH-AA-B5BJ008 (C5290187, in stock)\n62 × 58 mm, on top, 2 zip ties',ha='center',va='center',fontsize=10,color='#7a4b00',weight='bold')
for sx in (99.25,164.75):
    for sy in (68,93):
        ax.add_patch(FancyBboxPatch((sx-1.25,sy-2.5),2.5,5,boxstyle='round,pad=0,rounding_size=1.2',fc='white',ec='#c47c00',lw=1.2))
ax.text(164.75,98.5,'zip-tie\nslots',fontsize=5.5,color='#c47c00',ha='center')
for r,f in fp.items():
    if f['side']!='F' or r=='BT1' or r in ('U1',): continue
    l,t,rr,b=f['bb']
    c='#1a7f37' if r in new else ('#1f4e9c' if r in moved else '#888')
    lw=1.1 if (r in new or r in moved) else .5
    ax.add_patch(Rectangle((l,t),rr-l,b-t,fill=False,ec=c,lw=lw))
    if (rr-l)*(b-t)<400 and (r in new or r in moved): ax.text((l+rr)/2,(t+b)/2,r,fontsize=4.2,ha='center',va='center',color=c)
ax.add_patch(Rectangle((106,109.5),52,43,fill=False,ec='#555',ls='--',lw=1))
ax.text(156.5,153.8,'micro:bit above (on standoffs)',fontsize=6,color='#555',ha='right')
ax.plot([],[],color='#1a7f37',lw=2,label='new part (4×AA power)'); ax.plot([],[],color='#1f4e9c',lw=2,label='moved part'); ax.plot([],[],color='#888',lw=2,label='unchanged')
ax.legend(loc='lower left',fontsize=7,bbox_to_anchor=(0,-0.06),ncol=3,frameon=False)
ax.set_xlim(64,201); ax.set_ylim(170,3); ax.set_aspect('equal'); ax.grid(alpha=.2); ax.tick_params(labelsize=7)
ax.set_xlabel('mm',fontsize=7)
ax.set_title('4wd_microbit_robot_4aa: proposed placement, top side (all parts on top, unrouted)',fontsize=11)
plt.savefig(out,bbox_inches='tight')
