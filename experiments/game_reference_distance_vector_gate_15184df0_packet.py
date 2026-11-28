"""Frozen source/ABI packet for the reference distance/vector gate, func_15184DF0."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
TOOLROOT=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get('CBFD_CONSUMER_ROOT',Path(__file__).resolve().parents[2])).resolve()
MANIFEST=json.loads(Path(__file__).with_name('game_reference_distance_vector_gate_15184df0_manifest.json').read_bytes())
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
 _CHECKED=True;return live
