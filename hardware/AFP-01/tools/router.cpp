// Grid search for low-speed breakouts. Critical nets and placement live in routes.py.
// Inputs are mm. Copper raster includes off-grid allowance. Vias never enter lands.
#include <bits/stdc++.h>
using namespace std;
constexpr int W=1801,H=641,N=W*H;
struct Item{string net;int layer;double x,y,u,v,t;bool pad;};
vector<Item> items;
struct Pin{int x,y,l;string ref;};
map<string,vector<Pin>>pins;
int id(int x,int y,int l=0){return l*N+y*W+x;}
int xx(int i){return i%W;}
int yy(int i){return (i%N)/W;}
unsigned char blocked[2*N],novia[N],nearby[2*N];
int parent[2*N],dist0[2*N],seen[2*N],goal[2*N],epoch;
void paint(const Item&o,string net,double width){
 bool same=o.net==net;
 if(same&&!o.pad&&o.layer!=2)return;
 double delta=o.pad?0:o.t/2;
 double m=delta+1.1;
 double a=o.u-o.x,b=o.v-o.y,ab=max(1e-12,a*a+b*b);
 int j1=max(0,(int)((min(o.y,o.v)-m)*10)),j2=min(H-1,(int)((max(o.y,o.v)+m)*10));
 int i1=max(0,(int)((min(o.x,o.u)-m)*10)),i2=min(W-1,(int)((max(o.x,o.u)+m)*10));
 for(int j=j1;j<=j2;j++)for(int i=i1;i<=i2;i++){
  double x=i*.1-o.x,y=j*.1-o.y;
  double t=clamp((a*x+b*y)/ab,0.,1.);
  double dx=o.pad?max({-x,x-a,0.}):x-a*t,dy=o.pad?max({-y,y-b,0.}):y-b*t;
  double d=sqrt(dx*dx+dy*dy)-delta;
  int p=id(i,j);
  if(d < (same?(o.pad?.47:.6):.535))novia[p]=1;
  if(same)continue;
  for(int l=0;l<2;l++)if(o.layer==2||o.layer==l){
   if(d<width/2+.207)blocked[p+N*l]=1;
   if(d<width/2+.36)nearby[p+N*l]=1;
  }
 }
}
void reset(string net,double width){
 memset(blocked,0,sizeof blocked);memset(novia,0,sizeof novia);memset(nearby,0,sizeof nearby);
 for(auto&o:items)paint(o,net,width);
}
void emit(string n,int l,double w,int a,int b){
 Item o{n,l,xx(a)*.1,yy(a)*.1,xx(b)*.1,yy(b)*.1,w,false};
 cout<<n<<' '<<l<<' '<<w<<' '<<o.x<<' '<<o.y<<' '<<o.u<<' '<<o.v<<'\n';
 items.push_back(o);
 if(l==2)paint(o,n,w);
}
using Entry=array<int,3>;
int astar(string net,double width,Pin p,vector<int>&tree,bool ground){
 ++epoch;
 int left=W,right=0,up=H,down=0;
 for(int i:tree){
  goal[i]=epoch;
  left=min(left,xx(i));right=max(right,xx(i));up=min(up,yy(i));down=max(down,yy(i));
 }
 auto heuristic=[&](int i){
   if(ground)return 0;
   int dx=max({left-xx(i),xx(i)-right,0}),dy=max({up-yy(i),yy(i)-down,0});
   return 10*max(dx,dy)+4*min(dx,dy);
 };
 priority_queue<Entry,vector<Entry>,greater<Entry>>q;
 auto push=[&](int i,int cost,int prev){
  if(seen[i]==epoch&&dist0[i]<=cost)return;
  seen[i]=epoch;dist0[i]=cost;parent[i]=prev;
  q.push({cost+heuristic(i),-cost,i});
 };
 for(int l=0;l<=min(1,p.l);l++){int i=id(p.x,p.y,l);if(!blocked[i])push(i,0,-1);}
 const int steps[]={1,W+1,W,W-1,-1,-W-1,-W,-W+1};
 while(!q.empty()){
  auto [f,neg,i]=q.top();q.pop();
  int g=-neg;if(dist0[i]!=g)continue;
  if(ground?!novia[i%N]:goal[i]==epoch)return i;
  if(ground&&g>650)continue;
  if(xx(i)<8||xx(i)>W-9||yy(i)<8||yy(i)>H-9)continue;
  for(int j=0;j<8;j++){
   int k=i+steps[j];if(blocked[k])continue;
   int turn=0;
   if(parent[i]>=0&&abs(i-parent[i])!=N&&i-parent[i]!=steps[j]){
    turn=(i-parent[i]==steps[(j+1)%8]||i-parent[i]==steps[(j+7)%8])?35:130;
   }
   push(k,g+10+4*(j%2)+turn+nearby[k]*2,i);
  }
  if(!ground&&!novia[i%N])push(i<N?i+N:i-N,g+680,i);
 }
 return -1;
}
void route(string n,double w){
 auto rest=pins[n];if(rest.empty())return;
 bool ground=n=="GND";
 reset(n,w);
 vector<int>tree;
 auto insert=[&](Pin p){for(int l=0;l<=min(p.l,1);l++)tree.push_back(id(p.x,p.y,l));};
 if(!ground){insert(rest.front());rest.erase(rest.begin());}
 while(!rest.empty()){
  int best=INT_MAX,k=0;
  for(int j=0;j<(int)rest.size();j++)for(int t:tree){
   int score=abs(rest[j].x-xx(t))+abs(rest[j].y-yy(t));
   if(score<best){best=score;k=j;}
  }
  Pin p=rest[k];rest.erase(rest.begin()+k);
  int i=astar(n,w,p,tree,ground);
  if(i<0){cerr<<"NO PATH "<<n<<" "<<p.ref<<" ("<<p.x<<","<<p.y<<")\n";continue;}
  if(ground)emit(n,2,.65,i,i);
  else insert(p);
  int start=i;
  while(parent[i]>=0){
   int step=parent[i]-i;
   if(!ground)tree.push_back(i);
   i=parent[i];
   if(parent[i]<0||parent[i]-i!=step){
     bool via=abs(step)==N;
     emit(n,via?2:start/N,via?.65:w,start,i);start=i;
   }
  }
 }
}
int main(){
 string cmd,n,ref;
 while(cin>>cmd>>n){
  if(cmd=="ROUTE"){double w;cin>>w;route(n,w);continue;}
  Item o;o.net=n;o.pad=cmd=="PAD";
  cin>>o.layer>>o.x>>o.y>>o.u>>o.v>>o.t>>ref;
  items.push_back(o);
  if(o.pad&&ref!="-")pins[n].push_back({(int)round((o.x+o.u)*5),(int)round((o.y+o.v)*5),o.layer,ref});
 }
}
