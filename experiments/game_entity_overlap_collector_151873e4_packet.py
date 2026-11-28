"""Frozen two-owner ABI packet for the direct entity-overlap match."""
from pathlib import Path
import hashlib,json,os
TOOLROOT=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get('CBFD_CONSUMER_ROOT',Path(__file__).resolve().parents[2])).resolve()
MANIFEST=json.loads(Path(__file__).with_name('game_entity_overlap_collector_151873e4_manifest.json').read_bytes())
OUT=ROOT/MANIFEST['build'];FUNCTION=MANIFEST['function'];OWNER=MANIFEST['filename'];_CHECKED=False
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def installed():
 value=sha(ROOT/MANIFEST['source']);assert value in(MANIFEST['inputs'][MANIFEST['source']],MANIFEST['selected_sha256']),('Unknown target source',value)
 live=value==MANIFEST['selected_sha256'];assert sha(ROOT/MANIFEST['provider_source'])==(MANIFEST['provider_selected_sha256']if live else MANIFEST['inputs'][MANIFEST['provider_source']]),'Provider source is in another phase'
 return live
def prepare():
 global _CHECKED
 live=installed();allowed={MANIFEST['source']:MANIFEST['selected_sha256'],MANIFEST['provider_source']:MANIFEST['provider_selected_sha256'],MANIFEST['object']:MANIFEST['padded_sha256'],MANIFEST['provider_object']:MANIFEST['provider_padded_sha256'],'conker/build/conker.us.elf':MANIFEST['predicted_ELF_sha256']}
 for n,d in MANIFEST['inputs'].items():
  path=TOOLROOT/n[6:]if n.startswith('tools/')else ROOT/n
  if not _CHECKED and(OUT/'baseline'/n).is_file():assert sha(OUT/'baseline'/n)==d,('Frozen',n)
  if not _CHECKED or n in allowed:assert sha(path)==(allowed[n]if live and n in allowed else d),('Phase',n)
 for n,d in MANIFEST['task_files'].items():assert sha(TOOLROOT/n)==d,('Task file',n)
 for name,key,digest in [('selected-source.c','selected_source','selected_sha256'),('provider-selected-source.c','provider_selected_source','provider_selected_sha256')]:
  p=OUT/name
  if not p.exists():p.write_bytes(MANIFEST[key].encode())
  assert sha(p)==MANIFEST[digest]
 for name,key in [('selected.json','selection'),('ABI.json','ABI')]:
  p=OUT/name
  if not p.exists():p.write_text(json.dumps(MANIFEST[key],indent=2)+'\n')
  assert json.loads(p.read_bytes())==MANIFEST[key]
 for name,baseline in [('selected-Makefile','conker/Makefile'),('selected-guards.csv','conker/retail_word_patches.us.csv')]:
  p=OUT/name
  if not p.exists():p.write_bytes((OUT/'baseline'/baseline).read_bytes())
  assert sha(p)==MANIFEST['inputs'][baseline]
 rom=(ROOT/'conker/conker.us.bin').read_bytes()
 for name,offset,size,digest in MANIFEST['originals']:
  blob=rom[offset:offset+size];assert hashlib.sha256(blob).hexdigest()==digest
  p=OUT/name
  if not p.exists():p.write_bytes(blob)
  assert sha(p)==digest
 _CHECKED=True;return live
