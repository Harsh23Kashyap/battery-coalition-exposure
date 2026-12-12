"""Registered complete-cohort summaries, without selection of favorable outcomes."""
from pathlib import Path
import json,math,hashlib
ROOT=Path(__file__).resolve().parents[1]
RULES=['proportional','minimum','known_maximum','extreme_maximum','stage_cap_sensitivity']
def main():
 out=ROOT/'results';terminal=json.loads((out/'terminal.json').read_text());assert terminal['status']=='complete';assert json.loads((out/'independent-validation.json').read_text())['complete'];records=[json.loads(x) for x in (out/'first-cells.jsonl').read_text().splitlines()];cells={(r['chemistry'],r['mineral'],r['mask'],r['rule']):r['value'] for r in records};games=[]
 for chemistry in ['LFP','NCM']:
  minerals=['Lithium'] if chemistry=='LFP' else ['Lithium','Cobalt','Nickel','Manganese']
  for rule in RULES:
   values=[max(cells[chemistry,m,mask,rule] for m in minerals) for mask in range(256)];single=[values[1<<i] for i in range(8)];errors=[]
   for mask in range(256):
    members=[i for i in range(8) if mask>>i&1];largest=max((single[i] for i in members),default=0.);clipped=min(1.,sum(single[i] for i in members));errors.append({'mask':mask,'size':len(members),'largest_singleton':largest,'clipped_sum':clipped,'exact':values[mask],'clipped_minus_exact':clipped-values[mask],'largest_minus_exact':largest-values[mask]})
   multi=[r for r in errors if r['size']>=2];assert len(multi)==247;worst=max(abs(r['clipped_minus_exact']) for r in multi);worstrow=min((r for r in multi if worst-abs(r['clipped_minus_exact'])<=1e-10),key=lambda r:r['mask']);shapley=[sum((values[mask|1<<i]-values[mask])/(8*math.comb(7,mask.bit_count())) for mask in range(256) if not mask>>i&1) for i in range(8)];eff=sum(shapley)-(values[255]-values[0]);assert abs(eff)<1e-10;leave=[values[255]-values[255^(1<<i)] for i in range(8)];games.append({'chemistry':chemistry,'rule':rule,'values':values,'shortcuts':errors,'worst_clipped_error':worst,'worst_clipped_mask':worstrow['mask'],'mean_abs_clipped_error':sum(abs(r['clipped_minus_exact']) for r in multi)/247,'mean_signed_clipped_error':sum(r['clipped_minus_exact'] for r in multi)/247,'shapley':shapley,'shapley_efficiency_residual':eff,'leave_one_out':leave,'singleton':single,'singleton_rank':sorted(range(8),key=lambda i:(-single[i],i)),'shapley_rank':sorted(range(8),key=lambda i:(-shapley[i],i)),'leave_one_out_rank':sorted(range(8),key=lambda i:(-leave[i],i))})
 stage=[]
 for chemistry,mineral in [('LFP','Lithium'),('NCM','Lithium'),('NCM','Cobalt'),('NCM','Nickel'),('NCM','Manganese')]:
  for mask in range(256):
   diff=cells[chemistry,mineral,mask,'extreme_maximum']-cells[chemistry,mineral,mask,'stage_cap_sensitivity'];assert diff>=-1e-7;stage.append({'chemistry':chemistry,'mineral':mineral,'mask':mask,'source_minus_stage':diff,'source':cells[chemistry,mineral,mask,'extreme_maximum'],'alternative':cells[chemistry,mineral,mask,'stage_cap_sensitivity']})
 payload={'source_commit':'6fbf2a5697dbcb027572f294657c029ea176b39f','first_cells_sha256':terminal['rows_sha256'],'countries':json.loads((ROOT/'inputs/manifest.json').read_text())['countries'],'games':games,'primary':next(g for g in games if g['chemistry']=='NCM' and g['rule']=='proportional'),'stage_sensitivity':stage,'scope':'Historical fixed-model exposure/attribution; no disruption probability, causal importance, current market or physically validated correction.'};(out/'summary.json').write_text(json.dumps(payload,separators=(',',':'))+'\n');print('Primary worst absolute shortcut error',payload['primary']['worst_clipped_error'],'mask',payload['primary']['worst_clipped_mask']);print('Stagechanged',sum(r['source_minus_stage']>1e-9 for r in stage),'of1280')
if __name__=='__main__':main()
