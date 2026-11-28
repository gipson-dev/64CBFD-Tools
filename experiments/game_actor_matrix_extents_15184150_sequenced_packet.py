"""Frozen source/ABI packet for the actor matrix extents, func_15184150."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
TOOLROOT=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get('CBFD_CONSUMER_ROOT',Path(__file__).resolve().parents[2])).resolve()
MANIFEST=json.loads(Path(__file__).with_name('game_actor_matrix_extents_15184150_sequenced_manifest.json').read_bytes())
OUT=ROOT/MANIFEST['build'];FUNCTION=MANIFEST['function'];OWNER=MANIFEST['filename']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
_CHECKED=False
def installed():
 value=sha(ROOT/MANIFEST['source'])
 assert value in (MANIFEST['inputs'][MANIFEST['source']],MANIFEST['selected_sha256']),('Unknown source',value)
 return value==MANIFEST['selected_sha256']
def prepare():
 global _CHECKED
 live=installed();allowed={MANIFEST['source']:MANIFEST['selected_sha256'],MANIFEST['object']:MANIFEST['padded_sha256'],'conker/build/conker.us.elf':MANIFEST['predicted_ELF_sha256'],'conker/retail_word_patches.us.csv':MANIFEST['guards_sha256'],'conker/Makefile':MANIFEST['selected_makefile_sha256']}
 for n,d in MANIFEST['inputs'].items():
  path=TOOLROOT/n[6:] if n.startswith('tools/') else ROOT/n
  if not _CHECKED and (OUT/'baseline'/n).is_file():assert sha(OUT/'baseline'/n)==d,('Frozen',n)
  if not _CHECKED or n in allowed:assert sha(path)==(allowed[n] if live and n in allowed else d),('Phase',n)
 for n,d in MANIFEST['task_files'].items():assert sha(TOOLROOT/n)==d,('Task file',n)
 OUT.mkdir(parents=True,exist_ok=True)
 source=OUT/'selected-source.c'
 if not source.exists():source.write_text(MANIFEST['selected_source'])
 assert sha(source)==MANIFEST['selected_sha256']
 selection=OUT/'selected.json'
 if not selection.exists():selection.write_text(json.dumps(MANIFEST['selection'],indent=2)+'\n')
 assert json.loads(selection.read_bytes())==MANIFEST['selection']
 guards=OUT/'selected-guards.csv'
 if not guards.exists():guards.write_bytes((OUT/'committed-guard-origin.csv').read_bytes()+MANIFEST['guard_tail'].encode())
 assert sha(OUT/'committed-guard-origin.csv')==MANIFEST['guard_origin_sha256']
 assert sha(guards)==MANIFEST['guards_sha256']
 makefile=OUT/'selected-Makefile'
 if not makefile.exists():makefile.write_bytes((OUT/'baseline/conker/Makefile').read_bytes())
 assert sha(makefile)==MANIFEST['selected_makefile_sha256']
 parent=OUT/'func_15184DF0-original.bin'
 blob=(ROOT/'conker/conker.us.bin').read_bytes()[0x1b22a0:0x1b2454]
 assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_parent_sha256']
 if not parent.exists():parent.write_bytes(blob)
 assert sha(parent)==MANIFEST['original_parent_sha256']
 _CHECKED=True;return live
