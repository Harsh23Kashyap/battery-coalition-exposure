"""Independent complete summary checker and conditional-attribution application oracle."""
from pathlib import Path
from itertools import permutations
import json,math,hashlib
ROOT=Path(__file__).resolve().parents[1]
def main():
 out=ROOT/'results';records=[json.loads(line) for line in (out/'first-cells.jsonl').read_text().splitlines()];raw={(r['chemistry'],r['mineral'],r['mask'],r['rule']):r['value'] for r in records};summary=json.loads((out/'summary.json').read_text());assert len(summary['games'])==10;attributions=[];permutation_count=0
 for game in summary['games']:
  minerals=['Lithium'] if game['chemistry']=='LFP' else ['Lithium','Cobalt','Nickel','Manganese'];values=[max(raw[game['chemistry'],m,k,game['rule']] for m in minerals) for k in range(256)];assert values==game['values'];singleton=[values[1<<j] for j in range(8)];clipped=[]
  for mask,row in enumerate(game['shortcuts']):
   indices=[j for j in range(8) if mask>>j&1];expected=min(1.,sum(singleton[j] for j in indices));largest=max([singleton[j] for j in indices] or [0.]);assert abs(row['clipped_sum']-expected)<1e-12;assert abs(row['largest_singleton']-largest)<1e-12;assert row['exact']==values[mask]
   if len(indices)>1:clipped.append((abs(expected-values[mask]),mask,expected-values[mask]))
  maximum=max(r[0] for r in clipped);extreme=min(r[1] for r in clipped if maximum-r[0]<=1e-10);assert abs(maximum-game['worst_clipped_error'])<1e-12;assert extreme==game['worst_clipped_mask'];assert abs(sum(r[0] for r in clipped)/247-game['mean_abs_clipped_error'])<1e-12;assert abs(sum(r[2] for r in clipped)/247-game['mean_signed_clipped_error'])<1e-12
  conditional=[]
  for group in range(256):
   members=[j for j in range(8) if group>>j&1];sums=[0.]*8;count=0
   for order in permutations(members):
    mask=0
    for j in order:new=mask|1<<j;sums[j]+=values[new]-values[mask];mask=new
    count+=1
   values_split=[x/count for x in sums];assert abs(sum(values_split)-(values[group]-values[0]))<1e-9;conditional.append(values_split);permutation_count+=count
  assert all(abs(a-b)<1e-9 for a,b in zip(conditional[255],game['shapley']));assert game['singleton_rank']==sorted(range(8),key=lambda j:(-singleton[j],j));assert game['shapley_rank']==sorted(range(8),key=lambda j:(-game['shapley'][j],j));leave=[values[255]-values[255^(1<<j)] for j in range(8)];assert game['leave_one_out']==leave;assert game['leave_one_out_rank']==sorted(range(8),key=lambda j:(-leave[j],j));attributions.append({'chemistry':game['chemistry'],'rule':game['rule'],'conditional_permutation_oracle':conditional});print('Checked',game['chemistry'],game['rule'],flush=True)
 assert len(summary['stage_sensitivity'])==1280
 for row in summary['stage_sensitivity']:
  a=raw[row['chemistry'],row['mineral'],row['mask'],'extreme_maximum'];b=raw[row['chemistry'],row['mineral'],row['mask'],'stage_cap_sensitivity'];assert row['source']==a and row['alternative']==b and abs(row['source_minus_stage']-(a-b))<1e-12
 (out/'conditional-attribution-oracle.json').write_text(json.dumps(attributions,separators=(',',':'))+'\n');report={'complete':True,'games':10,'source_games':8,'separately_labelled_stage_games':2,'conditional_application_allocations':2560,'permutations':permutation_count,'summary_sha256':hashlib.sha256((out/'summary.json').read_bytes()).hexdigest()};(out/'summary-validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
