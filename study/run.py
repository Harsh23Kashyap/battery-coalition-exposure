"""Serial complete source cohort. No aggregate inspection before terminal manifest."""
from pathlib import Path
import csv,json,hashlib,platform,time,traceback
import numpy as np
import pandas as pd
from released_functions import calculate
from alternative import graph,maxflow
ROOT=Path(__file__).resolve().parents[1]
PAIRS=[('LFP','Lithium'),('NCM','Lithium'),('NCM','Cobalt'),('NCM','Nickel'),('NCM','Manganese')]
RULES=[('proportional','prop'),('minimum','min'),('known_maximum','max_no_miss'),('extreme_maximum','max_miss')]
def main():
 data=json.loads((ROOT/'inputs/manifest.json').read_text());countries=data['countries'];out=ROOT/'results';out.mkdir(exist_ok=True);rowsfile=out/'first-cells.jsonl';assert not rowsfile.exists(),'Preserve first attempt; explicit repair/resumption required'
 inputs={}
 for r in data['files']:
  path=ROOT/r['path'];assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256'];inputs[r['material']]=list(csv.DictReader(path.open()))
 begin=time.time();count=0
 try:
  with rowsfile.open('x') as handle:
   for chemistry,mineral in PAIRS:
    frame=pd.DataFrame(inputs[mineral]);frame['Value']=frame['Value'].astype(float);total=float(frame.loc[frame['Target']==chemistry,'Value'].sum())
    for mask in range(256):
     selected=[c for j,c in enumerate(countries) if mask>>j&1]
     for rule,limit in RULES:
      value=float(calculate(frame,chemistry,mineral,selected,limit));assert np.isfinite(value)
      row={'chemistry':chemistry,'mineral':mineral,'mask':mask,'rule':rule,'value':value};handle.write(json.dumps(row,separators=(',',':'))+'\n');count+=1
     alternative=maxflow(graph(inputs[mineral],chemistry,selected),chemistry)/total
     handle.write(json.dumps({'chemistry':chemistry,'mineral':mineral,'mask':mask,'rule':'stage_cap_sensitivity','value':alternative},separators=(',',':'))+'\n');count+=1;handle.flush()
     (out/'progress.json').write_text(json.dumps({'status':'running','completed_cells':count,'total_cells':6400,'pair':chemistry+'-'+mineral,'mask':mask,'seconds':time.time()-begin})+'\n')
  manifest={'status':'complete','cells':count,'expected':6400,'seconds':time.time()-begin,'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'rows_sha256':hashlib.sha256(rowsfile.read_bytes()).hexdigest()};assert count==6400;(out/'terminal.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(manifest),flush=True)
 except Exception:
  (out/'failure.txt').write_text(traceback.format_exc());(out/'terminal.json').write_text(json.dumps({'status':'failed','completed_cells':count,'error':traceback.format_exc()},indent=2)+'\n');raise
if __name__=='__main__':main()
