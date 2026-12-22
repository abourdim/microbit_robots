// Two-layer grid router with rip-up. router in.txt out.txt [seconds]   (g++ -O2 -o router router.cpp)
// in: PAD net layers(1=F,2=B) smd n x y ... | HOLE x y r net | TRK net layer x1 y1 x2 y2 w | VIA net x y d drill fixed
//     EDGE x1 y1 x2 y2 | KEEP layer n x y ... | NET net width min   (net 0 = no net; nets without NET line are left alone)
// out: the TRK and VIA items that remain or are new, same format
#include <bits/stdc++.h>
using namespace std;
typedef double D; const D G=.1,X0=62,Y0=4,CL=.206,EC=.5,VR=.3,VH=.15; const int W=1420,H=1640,N=W*H;
struct P{D x,y;}; struct Pad{int net,lay,smd;vector<P>p;}; struct Trk{int net,l;P a,b;D w;bool via,fix,dead;D drill;}; struct Hole{P c;D r;int net;};
map<int,int>gp,gt; // items that the pour already joins: index -> group
vector<Pad>pads,keep;vector<Hole>holes;vector<Trk>T;vector<pair<P,P>>edge;map<int,pair<D,D>>nets;map<int,int>hist;
D sd(P p,P a,P b){D dx=b.x-a.x,dy=b.y-a.y,l=dx*dx+dy*dy,t=l?((p.x-a.x)*dx+(p.y-a.y)*dy)/l:0;t=max(0.,min(1.,t));return hypot(p.x-a.x-t*dx,p.y-a.y-t*dy);}
bool in(const vector<P>&q,P p){bool c=0;for(size_t i=0,j=q.size()-1;i<q.size();j=i++)if((q[i].y>p.y)!=(q[j].y>p.y)&&p.x<(q[j].x-q[i].x)*(p.y-q[i].y)/(q[j].y-q[i].y)+q[i].x)c=!c;return c;}
D pd(const vector<P>&q,P p){if(in(q,p))return 0;D m=1e9;for(size_t i=0,j=q.size()-1;i<q.size();j=i++)m=min(m,sd(p,q[j],q[i]));return m;}
bool cr(P a,P b,P c,P d){auto o=[](P a,P b,P c){return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);};return o(a,b,c)*o(a,b,d)<0&&o(c,d,a)*o(c,d,b)<0;}
D ss(P a,P b,P c,P d){if(cr(a,b,c,d))return 0;return min(min(sd(a,c,d),sd(b,c,d)),min(sd(c,a,b),sd(d,a,b)));}
D ps(const vector<P>&q,P a,P b){if(in(q,a)||in(q,b))return 0;D m=1e9;for(size_t i=0,j=q.size()-1;i<q.size();j=i++)m=min(m,ss(a,b,q[j],q[i]));return m;}
P at(int i){return {X0+(i%W)*G,Y0+(i/W)*G};}
template<class F>void box(D x0,D y0,D x1,D y1,F f){int a=max(0,(int)ceil((x0-X0)/G)),b=min(W-1,(int)floor((x1-X0)/G)),c=max(0,(int)ceil((y0-Y0)/G)),d=min(H-1,(int)floor((y1-Y0)/G));for(int y=c;y<=d;y++)for(int x=a;x<=b;x++)f(y*W+x);}
void rp(const vector<P>&q,D r,vector<unsigned char>&m,unsigned char v){D a=1e9,b=1e9,c=-1e9,d=-1e9;for(auto&p:q)a=min(a,p.x),b=min(b,p.y),c=max(c,p.x),d=max(d,p.y);box(a-r,b-r,c+r,d+r,[&](int i){if(m[i]<v&&pd(q,at(i))<=r)m[i]=v;});}
void rs(P a,P b,D r,vector<unsigned char>&m,unsigned char v){box(min(a.x,b.x)-r,min(a.y,b.y)-r,max(a.x,b.x)+r,max(a.y,b.y)+r,[&](int i){if(m[i]<v&&sd(at(i),a,b)<=r)m[i]=v;});}
bool lnk(const Trk&s,const Trk&t){return min(sd(t.a,s.a,s.b),sd(t.b,s.a,s.b))<s.w/2-.005||min(sd(s.a,t.a,t.b),sd(s.b,t.a,t.b))<t.w/2-.005;}
bool onl(const Trk&t,int l){return t.via||t.l==l;}
D tol(const Trk&t){return t.via?1:max(.002,hypot(t.a.x-t.b.x,t.a.y-t.b.y)/3);}
struct Isl{vector<int>pad,trk;};
vector<Isl> islands(int n){vector<pair<int,int>>it;for(size_t i=0;i<pads.size();i++)if(pads[i].net==n)it.push_back({0,i});for(size_t i=0;i<T.size();i++)if(!T[i].dead&&T[i].net==n)it.push_back({1,i});
 vector<int>u(it.size());iota(u.begin(),u.end(),0);function<int(int)>f=[&](int i){return u[i]==i?i:u[i]=f(u[i]);};
 {map<int,int>w;for(size_t i=0;i<it.size();i++){auto&g=it[i].first?gt:gp;auto k=g.find(it[i].second);if(k!=g.end()){if(w.count(k->second))u[f(i)]=f(w[k->second]);else w[k->second]=i;}}}
 for(size_t i=0;i<it.size();i++)for(size_t j=0;j<i;j++){if(f(i)==f(j))continue;bool c=0;auto A=it[j],B=it[i];if(A.first&&!B.first)swap(A,B);
  if(A.first==0&&B.first==0){auto&a=pads[A.second],&b=pads[B.second];if(a.lay&b.lay)for(auto&p:a.p)if(in(b.p,p))c=1;}
  else if(A.first==0){auto&a=pads[A.second];auto&t=T[B.second];for(int l=0;l<2;l++)if((a.lay>>l&1)&&onl(t,l)&&(in(a.p,t.a)||in(a.p,t.b)))c=1;}
  else{auto&s=T[A.second],&t=T[B.second];for(int l=0;l<2;l++)if(onl(s,l)&&onl(t,l)&&lnk(s,t))c=1;}
  if(c)u[f(i)]=f(j);}
 map<int,Isl>m;for(size_t i=0;i<it.size();i++)(it[i].first?m[f(i)].trk:m[f(i)].pad).push_back(it[i].second);vector<Isl>r;for(auto&k:m)if(k.second.pad.size())r.push_back(k.second);else for(int x:k.second.trk)T[x].dead=1;return r;}
bool hitpad(const Trk&t){for(auto&p:pads)if(p.net!=t.net||!p.net)for(int l=0;l<2;l++)if((p.lay>>l&1)&&onl(t,l)&&ps(p.p,t.a,t.b)<t.w/2+.2-.0002)return 1;for(auto&h:holes)if(h.net!=t.net&&sd(h.c,t.a,t.b)<h.r+.249+t.w/2)return 1;
 if(t.via)for(auto&h:holes)if(hypot(h.c.x-t.a.x,h.c.y-t.a.y)<h.r+t.drill/2+.245)return 1;return 0;}
void clean(){for(bool go=1;go;){go=0;for(auto&t:T)if(!t.dead&&!gt.count(&t-&T[0])&&(nets.count(t.net)||!t.via)){auto con=[&](P e,int need){int c=0;for(auto&p:pads)if(p.net==t.net)for(int l=0;l<2;l++)if((p.lay>>l&1)&&onl(t,l)&&(in(p.p,e)||0)){c+=4;break;}
   unsigned ls=0;for(auto&s:T)if(!s.dead&&&s!=&t&&s.net==t.net)for(int l=0;l<2;l++)if(onl(s,l)&&onl(t,l)&&(sd(e,s.a,s.b)<min(tol(t),s.w/2-.005)||min(hypot(e.x-s.a.x,e.y-s.a.y),hypot(e.x-s.b.x,e.y-s.b.y))<min(tol(t),t.w/2-.005))){c++;ls|=1<<l;}
   return t.via?(c>=4||(ls==3)):c>=need;};
  if(t.via?!con(t.a,1):(!con(t.a,1)||!con(t.b,1))){t.dead=1;go=1;}}}}
bool route(int n,D w,vector<Isl>&I,int s,bool rip,vector<Trk>&nw,D&len){
 vector<unsigned char>B[2],V(N,0);for(int l=0;l<2;l++)B[l].assign(N,0);
 auto pen=[&](int m){return (unsigned char)min(60,2+3*hist[m]);};
 for(auto&t:T)if(!t.dead&&t.net!=n){unsigned char v=(rip&&nets.count(t.net)&&!t.fix)?pen(t.net):(rip&&!t.fix?40:255);for(int l=0;l<2;l++)if(onl(t,l))rs(t.a,t.b,t.w/2+w/2+CL,B[l],v);rs(t.a,t.b,t.w/2+VR+CL,V,v);if(t.via)rs(t.a,t.a,t.drill/2+VH+.255,V,255);}
 else if(!t.dead&&t.via)rs(t.a,t.a,t.drill/2+VH+.255,V,255);
 for(auto&p:pads){if(p.net!=n||!n){for(int l=0;l<2;l++)if(p.lay>>l&1)rp(p.p,w/2+CL,B[l],255);rp(p.p,VR+CL,V,255);}else rp(p.p,p.smd?.32:.0,V,255);}
 for(auto&h:holes){if(h.net!=n)for(int l=0;l<2;l++)rs(h.c,h.c,h.r+.255+w/2,B[l],255);rs(h.c,h.c,h.r+VH+.255,V,255);}
 for(auto&e:edge){for(int l=0;l<2;l++)rs(e.first,e.second,EC+w/2,B[l],255);rs(e.first,e.second,EC+VR,V,255);}
 for(auto&k:keep){rp(k.p,w/2+.1,B[k.lay-1],255);rp(k.p,VR+.1,V,255);}
 vector<unsigned char>S[2],E[2];for(int l=0;l<2;l++)S[l].assign(N,0),E[l].assign(N,0);
 auto mark=[&](Isl&i,vector<unsigned char>*M){for(int p:i.pad)for(int l=0;l<2;l++)if(pads[p].lay>>l&1){D a=1e9,b=1e9,c=-1e9,d=-1e9;for(auto&q:pads[p].p)a=min(a,q.x),b=min(b,q.y),c=max(c,q.x),d=max(d,q.y);D m=min(.12,min(c-a,d-b)/4);auto&q=pads[p].p;box(a,b,c,d,[&](int i){if(in(q,at(i))){D e=1e9;for(size_t x=0,y=q.size()-1;x<q.size();y=x++)e=min(e,sd(at(i),q[y],q[x]));if(e>=m)M[l][i]=1;}});}
  for(int t:i.trk)for(int l=0;l<2;l++)if(onl(T[t],l))rs(T[t].a,T[t].b,.06,M[l],1);};
 mark(I[s],S);int bx0=W,bx1=0,by0=H,by1=0;for(size_t k=0;k<I.size();k++)if((int)k!=s)mark(I[k],E);
 for(int l=0;l<2;l++)for(int i=0;i<N;i++)if(B[l][i]==255)S[l][i]=E[l][i]=0;
 for(int l=0;l<2;l++)for(int i=0;i<N;i++)if(E[l][i])bx0=min(bx0,i%W),bx1=max(bx1,i%W),by0=min(by0,i/W),by1=max(by1,i/W);
 auto h=[&](int i){int x=i%W,y=i/W;D a=max({bx0-x,0,x-bx1}),c=max({by0-y,0,y-by1});return max(a,c)+.414*min(a,c);};
 vector<float>d(2*N,1e9);vector<int>pr(2*N,-1);typedef pair<float,int>Q;priority_queue<Q,vector<Q>,greater<Q>>q;
 for(int l=0;l<2;l++)for(int i=0;i<N;i++)if(S[l][i]){d[l*N+i]=0;q.push({(float)h(i),l*N+i});}
 int end=-1;vector<char>done(2*N,0);static const int DX[8]={1,1,0,-1,-1,-1,0,1},DY[8]={0,1,1,1,0,-1,-1,-1};
 while(q.size()){int s=q.top().second;q.pop();if(done[s])continue;done[s]=1;int l=s/N,i=s%N;if(E[l][i]){end=s;break;}int x=i%W,y=i/W;int pp=pr[s],pdx=9,pdy=9;if(pp>=0&&pp/N==l)pdx=x-pp%N%W,pdy=y-pp%N/W;
  for(int k=0;k<8;k++){int nx=x+DX[k],ny=y+DY[k];if(nx<0||ny<0||nx>=W||ny>=H)continue;int j=ny*W+nx,b=B[l][j];if(b==255)continue;D c=(k&1?1.414:1)*(1+b*1.5);if(pdx!=9&&(pdx!=DX[k]||pdy!=DY[k]))c+=(pdx*DX[k]+pdy*DY[k]<=0)?4:.4;float v=d[s]+c;int t=l*N+j;if(v<d[t]){d[t]=v;pr[t]=s;q.push({(float)(v+h(j)),t});}}
  if(V[i]<255&&B[1-l][i]<255){float v=d[s]+14+V[i]*8;int t=(1-l)*N+i;if(v<d[t]){d[t]=v;pr[t]=s;q.push({(float)(v+h(i)),t});}}}
 if(end<0)return 0;len=d[end]*G;vector<int>pa;for(int s=end;s>=0;s=pr[s])pa.push_back(s);
 if(pa.size()==1){P e=at(pa[0]%N),g=e;g.x+=.05;nw.push_back({n,pa[0]/N,e,g,w,0,0,0,0});}
 size_t i=0;while(i+1<pa.size()){int l=pa[i]/N;if(pa[i+1]/N!=l){P c=at(pa[i]%N);nw.push_back({n,0,c,c,2*VR,1,0,0,2*VH});i++;continue;}int dx=pa[i+1]%N%W-pa[i]%N%W,dy=pa[i+1]%N/W-pa[i]%N/W;size_t j=i+1;while(j+1<pa.size()&&pa[j+1]/N==l&&pa[j+1]%N%W-pa[j]%N%W==dx&&pa[j+1]%N/W-pa[j]%N/W==dy)j++;nw.push_back({n,l,at(pa[i]%N),at(pa[j]%N),w,0,0,0,0});i=j;}
 return 1;}
int main(int c,char**v){ifstream f(v[1]);string k;while(f>>k){if(k=="PAD"){Pad p;int m;f>>p.net>>p.lay>>p.smd>>m;p.p.resize(m);for(auto&q:p.p)f>>q.x>>q.y;pads.push_back(p);}else if(k=="KEEP"){Pad p;int m;f>>p.lay>>m;p.net=0;p.p.resize(m);for(auto&q:p.p)f>>q.x>>q.y;keep.push_back(p);}
  else if(k=="HOLE"){Hole h;f>>h.c.x>>h.c.y>>h.r>>h.net;holes.push_back(h);}else if(k=="TRK"){Trk t{};f>>t.net>>t.l>>t.a.x>>t.a.y>>t.b.x>>t.b.y>>t.w;T.push_back(t);}
  else if(k=="VIA"){Trk t{};f>>t.net>>t.a.x>>t.a.y>>t.w>>t.drill>>t.fix;t.b=t.a;t.via=1;T.push_back(t);}else if(k=="EDGE"){P a,b;f>>a.x>>a.y>>b.x>>b.y;edge.push_back({a,b});}else if(k=="GP"||k=="GT"){int i,g;f>>i>>g;(k=="GP"?gp:gt)[i]=g;}else if(k=="NET"){int n;D a,b;f>>n>>a>>b;nets[n]={a,b};}}
 int r0=0;for(auto&t:T)if(hitpad(t))t.dead=1,r0++;clean();printf("tracks on new pads: %d\n",r0);
 deque<int>q;vector<pair<D,int>>o;for(auto&n:nets)o.push_back({-n.second.first,n.first});sort(o.begin(),o.end());for(auto&x:o)q.push_back(x.second);
 auto t0=chrono::steady_clock::now();D lim=c>3?atof(v[3]):50;set<int>bad;int cnt=0;
 while(q.size()){if(chrono::duration<D>(chrono::steady_clock::now()-t0).count()>lim){printf("TIME, left %zu\n",q.size());for(int n:q)bad.insert(n);break;}
  int n=q.front();q.pop_front();for(int guard=0;;guard++){auto I=islands(n);if(I.size()<2)break;if(guard>40){printf("STUCK net %d\n",n);bad.insert(n);break;}int s=0;for(size_t i=1;i<I.size();i++)if(I[i].pad.size()+I[i].trk.size()<I[s].pad.size()+I[s].trk.size())s=i;
   bool ok=0;vector<D>ws;for(D w:{nets[n].first,.8,.6,.4,.25,.2,.15})if(w<=nets[n].first&&w>=nets[n].second-1e-6&&(ws.empty()||w<ws.back()))ws.push_back(w);
   vector<Trk>best;D bl=1e18,bw=0;bool br=0;for(D w:ws){vector<Trk>nw;D len;if(route(n,w,I,s,0,nw,len)){if(len*1.0<bl){best=nw;bl=len;bw=w;br=0;}ok=1;break;}}
   D dir=1e9;for(size_t k=0;k<I.size();k++)if((int)k!=s)for(int a:I[s].pad)for(int c:I[k].pad)dir=min(dir,hypot(pads[a].p[0].x-pads[c].p[0].x,pads[a].p[0].y-pads[c].p[0].y));
   if(!ok||bl>1.4*dir+12){for(D w:ws){vector<Trk>nw;D len;if(route(n,w,I,s,1,nw,len)){if(len*1.3+3<bl){best=nw;bl=len;bw=w;br=1;}ok=1;break;}}}
   if(!ok){auto&p=pads[I[s].pad[0]].p[0];printf("NO ROUTE net %d at %.1f %.1f\n",n,p.x,p.y);bad.insert(n);break;}
   if(getenv("LOG"))printf("net %d w %.2f len %.1f rip %d at %.1f %.1f\n",n,bw,bl,br,best.empty()?0:best[0].a.x,best.empty()?0:best[0].a.y);
   cnt++;if(br){set<int>rr;for(auto&t:T)if(!t.dead&&t.net!=n)for(auto&m:best){bool h=0;for(int l=0;l<2;l++)if(onl(t,l)&&onl(m,l)&&ss(t.a,t.b,m.a,m.b)<t.w/2+m.w/2+.2-.002)h=1;if(h){t.dead=1;rr.insert(t.net);}}for(int x:rr){hist[x]++;if(nets.count(x)&&find(q.begin(),q.end(),x)==q.end())q.push_back(x);}
    T.insert(T.end(),best.begin(),best.end());vector<int>keepd;clean();}else T.insert(T.end(),best.begin(),best.end());(void)bw;}
 }
 for(auto&n:nets)islands(n.first);clean();for(auto&n:nets){auto I=islands(n.first);if(I.size()>1)printf("OPEN net %d islands %zu\n",n.first,I.size());}
 printf("connections routed %d, %.1f s\n",cnt,chrono::duration<D>(chrono::steady_clock::now()-t0).count());
 ofstream g(v[2]);g<<fixed<<setprecision(4);for(auto&t:T)if(!t.dead){if(t.via)g<<"VIA "<<t.net<<" "<<t.a.x<<" "<<t.a.y<<" "<<t.w<<" "<<t.drill<<" "<<t.fix<<"\n";else g<<"TRK "<<t.net<<" "<<t.l<<" "<<t.a.x<<" "<<t.a.y<<" "<<t.b.x<<" "<<t.b.y<<" "<<t.w<<"\n";}}
