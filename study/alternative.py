"""Authored stage-cap graph. This is a sensitivity, not a physical correction."""
from collections import defaultdict,deque
UNCERTAIN=['Missing Refined Material Trade','Unknown Raw Material Source_mine','Unaccounted for Additional Refining Production','Trade from countries with no refining','Trade from countries with no mining']
STAGES=['_mine','_ref_poss','_ref','_cath_poss','']
def graph(rows,chemistry,countries):
 edge={(r['Source'],r['Target']):float(r['Value']) for r in rows};out=defaultdict(list);incoming=defaultdict(list)
 for (s,t),v in edge.items():out[s].append(t);incoming[t].append(s)
 def reachable(start,adj):
  seen=set();todo=[start]
  while todo:
   n=todo.pop()
   if n not in seen:seen.add(n);todo.extend(adj[n])
  return seen
 ancestors=reachable(chemistry,incoming);focal=set(countries)|set(UNCERTAIN);nodes=set()
 for c in focal:
  for suffix in STAGES:nodes.update(reachable(c+suffix,out)&ancestors)
 nodes.add('supersource');capacity={k:v for k,v in edge.items() if k[0] in nodes and k[1] in nodes}
 total=lambda source:sum(v for (s,t),v in edge.items() if s==source)
 mine=sum(total(c+'_mine') for c in countries);ref=mine+sum(total(c+'_ref') for c in countries);cath=ref+sum(edge.get((c+'_cath_poss',chemistry),0.) for c in countries);caps=[mine,ref,ref,cath,cath]
 for c in focal:
  for j,suffix in enumerate(STAGES):
   node=c+suffix
   if node not in nodes:continue
   cap=caps[j]
   if node in UNCERTAIN:cap=mine if node in ['Unknown Raw Material Source_mine','Trade from countries with no mining'] else ref
   capacity['supersource',node]=min(total(node),cap)
 return capacity

def maxflow(capacity,target):
 # Independent authored Dinic implementation; source still uses its unchanged Edmonds-Karp.
 labels=sorted({n for edge in capacity for n in edge}|{'supersource',target});index={n:i for i,n in enumerate(labels)};graph=[[] for _ in labels]
 def add(a,b,v):
  forward=[b,v,len(graph[b])];reverse=[a,0.,len(graph[a])];graph[a].append(forward);graph[b].append(reverse)
 for (s,t),v in capacity.items():
  if v>0:add(index[s],index[t],v)
 source=index['supersource'];sink=index[target];result=0.
 while True:
  level=[-1]*len(labels);level[source]=0;q=deque([source])
  while q:
   u=q.popleft()
   for v,cap,_ in graph[u]:
    if cap>1e-10 and level[v]<0:level[v]=level[u]+1;q.append(v)
  if level[sink]<0:break
  position=[0]*len(labels)
  def send(u,limit):
   if u==sink:return limit
   while position[u]<len(graph[u]):
    e=graph[u][position[u]];v,cap,rev=e
    if cap>1e-10 and level[v]==level[u]+1:
     amount=send(v,min(limit,cap))
     if amount>1e-10:e[1]-=amount;graph[v][rev][1]+=amount;return amount
    position[u]+=1
   return 0.
  while True:
   amount=send(source,float('inf'))
   if amount<=1e-10:break
   result+=amount
 return result
