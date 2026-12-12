"""Lossless selected-field public projection; no new scientific scoring."""
from pathlib import Path
import csv,gzip,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
def build():
 summary=json.loads((ROOT/'results/summary.json').read_text());raw=[json.loads(x) for x in (ROOT/'results/first-cells.jsonl').read_text().splitlines()];pairs={}
 for r in raw:
  key=f"{r['chemistry']}|{r['mineral']}|{r['rule']}";pairs.setdefault(key,[None]*256)[r['mask']]=r['value']
 assert all(all(v is not None for v in values) for values in pairs.values())
 certificates={}
 for line in (ROOT/'results/independent-certificates.jsonl').read_text().splitlines():
  r=json.loads(line)
  if r['certificate'] is not None:certificates['|'.join(map(str,r['key']))]=r['certificate']
 networks={m:[{'source':r['Source'],'target':r['Target'],'value':float(r['Value'])} for r in csv.DictReader((ROOT/f'inputs/{m}_Sankey_data.csv').open())] for m in ['Lithium','Cobalt','Nickel','Manganese']}
 return {'source_commit':summary['source_commit'],'first_cells_sha256':summary['first_cells_sha256'],'countries':summary['countries'],'games':summary['games'],'pairs':pairs,'certificates':certificates,'networks':networks,'numeric_validation':json.loads((ROOT/'results/independent-validation.json').read_text()),'summary_validation':json.loads((ROOT/'results/summary-validation.json').read_text()),'scope':summary['scope']}
def main():
 p=ROOT/'website';p.mkdir(exist_ok=True);raw=json.dumps(build(),separators=(',',':')).encode();compressed=gzip.compress(raw,mtime=0);(p/'study.json.gz').write_bytes(compressed);(p/'index.json').write_text(json.dumps({'compressed_sha256':hashlib.sha256(compressed).hexdigest(),'projection_sha256':hashlib.sha256(raw).hexdigest(),'first_cells_sha256':json.loads(raw)['first_cells_sha256']},indent=2)+'\n');print('Public bytes',len(raw),'gzip',len(compressed))
if __name__=='__main__':main()
