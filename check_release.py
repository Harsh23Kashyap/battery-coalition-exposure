from pathlib import Path
import gzip,json,hashlib,re,sys
ROOT=Path(__file__).resolve().parent
for name in ['FREEZE.json','CHECKER_EXTENSION_FREEZE.json']:
 for path,expected in json.loads((ROOT/name).read_text()).items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected,path
for path,expected in json.loads((ROOT/'results/first-outcome-hashes.json').read_text()).items():assert hashlib.sha256((ROOT/'results'/path).read_bytes()).hexdigest()==expected,path
sys.path.insert(0,str(ROOT/'study'))
from project_site import build
index=json.loads((ROOT/'website/index.json').read_text());compressed=(ROOT/'website/study.json.gz').read_bytes();raw=gzip.decompress(compressed);assert hashlib.sha256(compressed).hexdigest()==index['compressed_sha256'];assert hashlib.sha256(raw).hexdigest()==index['projection_sha256'];assert json.loads(raw)==build()
for path,sha in json.loads((ROOT/'science-seal.json').read_text()).items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha,path
html=(ROOT/'website/index.html').read_text();ids=re.findall(r'\bid="([^"]+)"',html);assert len(ids)==len(set(ids))
for url in re.findall(r'(?:href|src)="([^\"]+)"',html):
 if not url.startswith(('https:','http:','mailto:','#')):assert (ROOT/'website'/url).is_file(),url
for path in re.findall(r"url\(['\"]?([^)'\"]+)",(ROOT/'website/style.css').read_text()):
 if not path.startswith('#'):assert (ROOT/'website'/path).is_file(),path
files={str(p.relative_to(ROOT/'website')):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'website').rglob('*') if p.is_file()};assert files==json.loads((ROOT/'publication-manifest.json').read_text())['runtime_files']
print('Frozen methods/inputs, first outcomes, sealed science, public projection and all runtime assets pass.')
