"""Six-file typed ABI packet; private qualification is not production credit."""
from pathlib import Path
import hashlib,json,os
TOOLROOT=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get('CBFD_CONSUMER_ROOT',Path(__file__).resolve().parents[2])).resolve()
MANIFEST=json.loads(Path(__file__).with_name('game_resource_slot_initializer_1500ac14_manifest.json').read_bytes())
OUT=ROOT/MANIFEST['build'];B=OUT/'baseline';_CHECKED=False
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def installed():
 values={n:sha(ROOT/n)if(ROOT/n).is_file()else'missing'for n in MANIFEST['proposals']}
 live=values[MANIFEST['source']]==MANIFEST['proposals'][MANIFEST['source']]['sha256']
 for n,v in values.items():assert v==(MANIFEST['proposals'][n]['sha256']if live else MANIFEST['inputs'].get(n,'missing')),('Mixed proposal phase',n)
 return live
def prepare():
 global _CHECKED
 live=installed();allowed={n:v['sha256']for n,v in MANIFEST['proposals'].items()}
 if live:
  accepted=json.loads((OUT/'production-inputs.json').read_bytes());assert accepted['strict_image_equal']and accepted['all_changed_objects_audited']
  allowed.update(accepted['fingerprints'])
 for n,d in MANIFEST['inputs'].items():
  path=TOOLROOT/n[6:]if n.startswith('tools/')else ROOT/n
  if not _CHECKED:
   if(B/n).is_file():assert sha(B/n)==d,('Frozen baseline',n)
   assert sha(path)==(allowed.get(n,d)if live else d),('Current input phase',n)
 for n,d in MANIFEST['task_files'].items():assert sha(TOOLROOT/n)==d,('Task file',n)
 if not _CHECKED:
  for n,d in MANIFEST['qualified_inputs'].items():assert sha(OUT/'qualified-inputs'/n)==d,('Qualified snapshot',n)
  for n,d in MANIFEST['header_cache'].items():assert sha(OUT/n)==d,('Header qualification reuse',n)
 for n,v in MANIFEST['proposals'].items():assert sha(OUT/v['path'])==v['sha256'],('Proposal',n)
 assert sha(OUT/'selected-owner.o')==MANIFEST['raw_owner_sha256']
 _CHECKED=True;return live
def header_receipt():
 prepare();q=json.loads((OUT/'qualified-inputs/header-metadata-audit.json').read_bytes())
 assert q['all206_header_dependents_audited']and q['no_changed_dependent_excluded']
 assert q['before_sha256']==q['after_sha256']==MANIFEST['inputs']['conker/build/conker.us.elf']
 return dict(header_owners=206,fresh_header_compiles=0,fingerprinted_header_audit_reused=True,all_code_data_named_bindings_and_complete_links_qualified=True,no_exclusions=True)
