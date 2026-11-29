"""Pinned one-owner/guard packet with separate before and installed phases."""
from pathlib import Path
import hashlib,json,os
TOOLROOT=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get('CBFD_CONSUMER_ROOT',Path(__file__).resolve().parents[2])).resolve()
MANIFEST=json.loads(Path(__file__).with_name('game_coordinate_bounds_update_15039ed0_manifest.json').read_bytes())
OUT=ROOT/MANIFEST['build'];_CHECKED=False
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def installed():
 live=sha(ROOT/MANIFEST['source'])==MANIFEST['selected_sha256']
 for n,v in MANIFEST['proposals'].items():assert sha(ROOT/n)==(v['sha256']if live else MANIFEST['inputs'][n]),('Mixed source/guard phase',n)
 return live
def prepare():
 global _CHECKED
 live=installed();allowed={n:v['sha256']for n,v in MANIFEST['proposals'].items()}
 allowed.update({MANIFEST['object']:MANIFEST['padded_sha256'],'conker/build/conker.us.elf':MANIFEST['predicted_ELF_sha256']})
 if not _CHECKED:
  for n,d in MANIFEST['inputs'].items():
   path=TOOLROOT/n[6:]if n.startswith('tools/')else ROOT/n
   frozen=OUT/'baseline'/n
   if frozen.is_file():assert sha(frozen)==d,('Frozen baseline',n)
   assert sha(path)==(allowed.get(n,d)if live else d),('Current input phase',n)
  for n,d in MANIFEST['qualified_inputs'].items():assert sha(OUT/'pair-qualified-inputs'/n)==d,('Qualified snapshot',n)
 for n,d in MANIFEST['task_files'].items():assert sha(TOOLROOT/n)==d,('Task source',n)
 for n,v in MANIFEST['proposals'].items():assert sha(OUT/v['path'])==v['sha256'],('Proposed file',n)
 for n,d in MANIFEST['private_artifacts'].items():assert sha(OUT/n)==d,('Pinned private artifact',n)
 assert sha(OUT/'selected-owner.o')==MANIFEST['raw_owner_sha256']
 _CHECKED=True;return live
