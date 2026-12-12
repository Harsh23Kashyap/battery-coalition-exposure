"""Independent graph/LP oracle. Imports neither runner nor released functions."""
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
import csv,json,hashlib,math
import numpy as np
from scipy.optimize import linprog
ROOT=Path(__file__).resolve().parents[1]
UNKNOWN={'Missing Refined Material Trade','Unknown Raw Material Source_mine','Unaccounted for Additional Refining Production','Trade from countries with no refining','Trade from countries with no mining'}
SUFFIX=('_mine','_ref_poss','_ref','_cath_poss','')
def network(rows,target,selected,rule):
 edges={(r['Source'],r['Target']):float(r['Value']) for r in rows};incoming=defaultdict(set);outgoing=defaultdict(set)
 for a,b in edges:incoming[b].add(a);outgoing[a].add(b)
 def closure(seeds,adj):
  known=set(seeds)
  while True:
   nextset=known|{v for u in known for v in adj[u]}
   if nextset==known:return known
   known=nextset
 ancestors=closure({target},incoming);total=sum(v for (a,b),v in edges.items() if b==target)
 if rule=='minimum':
  nodes={u for u in ancestors if u.split('_')[0] not in selected};capacities={(a,b):v for (a,b),v in edges.items() if a in nodes and b in nodes}
  for a in set(s for s,t in edges):
   parts=a.split('_')
   if a in nodes and ((len(parts)>1 and parts[1]=='mine') or a in UNKNOWN):capacities['supersource',a]=total
 else:
  countries=set(selected)|(UNKNOWN if rule in ['extreme_maximum','stage_cap_sensitivity'] else set());starts={c+suffix for c in countries for suffix in SUFFIX};nodes=closure(starts,outgoing)&ancestors;capacities={(a,b):v for (a,b),v in edges.items() if a in nodes and b in nodes}
  mine=sum(v for (a,b),v in edges.items() if a in {c+'_mine' for c in selected});ref=mine+sum(v for (a,b),v in edges.items() if a in {c+'_ref' for c in selected});cath=ref+sum(v for (a,b),v in edges.items() if b==target and a in {c+'_cath_poss' for c in selected});limits=(mine,ref,ref,cath,cath)
  for c in countries:
   for stage,suffix in enumerate(SUFFIX):
    node=c+suffix
    if node not in nodes:continue
    limit=limits[stage]
    if rule=='stage_cap_sensitivity' and node in UNKNOWN:limit=mine if node in {'Unknown Raw Material Source_mine','Trade from countries with no mining'} else ref
    capacities['supersource',node]=min(sum(v for (a,b),v in edges.items() if a==node),limit)
 return capacities,total

def solve_lp(capacities,target,total):
 edges=[(a,b,v/total) for (a,b),v in capacities.items() if v>0];nodes=sorted({n for a,b,v in edges for n in (a,b)}-{'supersource',target});idx={n:i for i,n in enumerate(nodes)}
 if not any(a=='supersource' for a,b,v in edges):return 0.,{'cut':[],'value':0.,'capacity_residual':0.,'conservation_residual':0.,'cut_gap':0.}
 A=np.zeros((len(nodes),len(edges)));objective=np.zeros(len(edges))
 for j,(a,b,v) in enumerate(edges):
  if a in idx:A[idx[a],j]+=1
  if b in idx:A[idx[b],j]-=1
  if a=='supersource':objective[j]=-1
 solution=linprog(objective,A_eq=A,b_eq=np.zeros(len(nodes)),bounds=[(0,v) for a,b,v in edges],method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9});assert solution.success,solution.message
 flow=solution.x;value=float(-solution.fun);capres=max(0.,max(float(x-v) for x,(a,b,v) in zip(flow,edges)),max(float(-x) for x in flow));cons=float(np.max(np.abs(A@flow))) if len(nodes) else 0.;residual=defaultdict(set)
 for x,(a,b,v) in zip(flow,edges):
  if v-x>1e-11:residual[a].add(b)
  if x>1e-11:residual[b].add(a)
 reached={'supersource'}
 while True:
  newer=reached|{v for u in reached for v in residual[u]}
  if newer==reached:break
  reached=newer
 assert target not in reached
 cut=[{'source':a,'target':b,'capacity':v*total} for a,b,v in edges if a in reached and b not in reached];cutvalue=sum(e['capacity'] for e in cut)/total;gap=abs(cutvalue-value);assert max(capres,cons,gap)<1e-7,(capres,cons,gap)
 return value,{'cut':cut,'value':value,'capacity_residual':capres,'conservation_residual':cons,'cut_gap':gap}

def proportional(rows,target,selected):
 incoming=defaultdict(list)
 for r in rows:
  if r['Source'] not in UNKNOWN:incoming[r['Target']].append((r['Source'],float(r['Value'])))
 @lru_cache(None)
 def value(node):
  terms=incoming[node];den=sum(v for _,v in terms)
  if not den:return 0.
  return sum(v/den*(1. if source.split('_')[0] in selected else value(source)) for source,v in terms)
 return value(target)

def main():
 out=ROOT/'results';terminal=json.loads((out/'terminal.json').read_text());assert terminal['status']=='complete';raw=(out/'first-cells.jsonl').read_bytes();assert hashlib.sha256(raw).hexdigest()==terminal['rows_sha256'];cells=[json.loads(r) for r in raw.splitlines()];assert len(cells)==6400;manifest=json.loads((ROOT/'inputs/manifest.json').read_text());inputs={}
 for record in manifest['files']:
  path=ROOT/record['path'];assert hashlib.sha256(path.read_bytes()).hexdigest()==record['sha256'];inputs[record['material']]=list(csv.DictReader(path.open()))
 seen=set();maxerror=0.;maximum={'capacity_residual':0.,'conservation_residual':0.,'cut_gap':0.};proofs=out/'independent-certificates.jsonl'
 with proofs.open('w') as handle:
  for count,row in enumerate(cells,1):
   key=(row['chemistry'],row['mineral'],row['mask'],row['rule']);assert key not in seen;seen.add(key);selected={c for j,c in enumerate(manifest['countries']) if row['mask']>>j&1};rows=inputs[row['mineral']]
   if row['rule']=='proportional':expected=proportional(rows,row['chemistry'],selected);certificate=None
   else:
    graph,total=network(rows,row['chemistry'],selected,row['rule']);expected,certificate=solve_lp(graph,row['chemistry'],total)
    if row['rule']=='minimum':expected=1-expected
    for k in maximum:maximum[k]=max(maximum[k],certificate[k])
   error=abs(expected-row['value']);maxerror=max(maxerror,error);assert error<1e-7,(key,expected,row['value']);handle.write(json.dumps({'key':key,'expected':expected,'error':error,'certificate':certificate},separators=(',',':'))+'\n')
   if count%100==0:print('Validated',count,'of6400',flush=True)
 report={'complete':True,'source_cells':5120,'alternative_cells':1280,'max_fraction_error':maxerror,'max_certificate_fraction_residuals':maximum,'first_rows_sha256':terminal['rows_sha256'],'certificate_rows':6400};(out/'independent-validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
