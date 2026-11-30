"""Pinned one-owner/guard packet with separate before and installed phases."""
from pathlib import Path
import gzip,hashlib,json,os,struct,time
TOOLROOT=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get('CBFD_CONSUMER_ROOT',Path(__file__).resolve().parents[2])).resolve()
MANIFEST=json.loads(Path(__file__).with_name('game_huffman_parents_151f8994_manifest.json').read_bytes())
OUT=ROOT/MANIFEST['build'];WORK=OUT/'replay';_CHECKED=False
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def installed():
 live=sha(ROOT/MANIFEST['source'])==MANIFEST['selected_sha256']
 for n,v in MANIFEST['proposals'].items():assert (sha(ROOT/n)if(ROOT/n).is_file()else None)==(v['sha256']if live else v['before_sha256']),('Mixed source/guard phase',n)
 return live
def validate_receipt(q,live):
 assert q['source_installed']==live and q['all_inputs_valid']
 assert q['consumer_root_basename']==ROOT.name
 assert q['tools_relative_to_consumer']==TOOLROOT.relative_to(ROOT).as_posix()
 assert q['manifest_sha256']==sha(Path(__file__).with_name('game_huffman_parents_151f8994_manifest.json'))
 assert q['native_checker_sha256']==MANIFEST['private_artifacts']['preflight_native.py']
 assert q['input_mapping_sha256']==hashlib.sha256(json.dumps(MANIFEST['inputs'],sort_keys=True).encode()).hexdigest()
 assert q['checked_inputs']==len(MANIFEST['inputs']) and q['checked_qualified_snapshots']==len(MANIFEST['qualified_inputs'])
 assert 0<=time.time()-q['created_unix']<180

def prepare():
 global _CHECKED
 live=installed();allowed={n:v['sha256']for n,v in MANIFEST['proposals'].items()}
 allowed.update({n:v['sha256']for n,v in MANIFEST['predicted_progress'].items()});allowed.update({MANIFEST['object']:MANIFEST['padded_sha256'],'conker/build/conker.us.elf':MANIFEST['predicted_ELF_sha256']})
 if live and MANIFEST.get('accepted_auxiliary_inputs'):
  proof=json.loads((OUT/'graph-audit-for-final-source.json').read_bytes());aux=MANIFEST['accepted_auxiliary_inputs']
  assert aux=={'graphify-out/graph.json':proof['sha256']}and proof['lost_ids']==0 and proof['matching_credit']==1
  allowed.update(aux)
 if not _CHECKED:
  fingerprints=json.loads((OUT/'baseline/fingerprints.json').read_bytes())
  for n,row in fingerprints.get('archived_copies',{}).items():
   archive=OUT/'baseline'/row['path'];assert sha(archive)==row['archive_sha256'];digest=hashlib.sha256();size=0
   with gzip.open(archive,'rb')as stream:
    for chunk in iter(lambda:stream.read(1048576),b''):digest.update(chunk);size+=len(chunk)
   assert digest.hexdigest()==row['logical_sha256']==MANIFEST['inputs'][n]and size==row['logical_bytes']
  receipt=os.environ.get('CBFD_INPUT_PREFLIGHT')
  if receipt:
   p=Path(receipt);assert p.parent.resolve()==OUT.resolve()
   assert sha(p)==os.environ['CBFD_INPUT_PREFLIGHT_SHA256']
   q=json.loads(p.read_bytes());assert q['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
   validate_receipt(q,live)
  else:
   for n,d in MANIFEST['inputs'].items():
    path=TOOLROOT/n[6:]if n.startswith('tools/')else ROOT/n
    frozen=OUT/'baseline'/n
    if frozen.is_file():assert sha(frozen)==d,('Frozen baseline',n)
    assert sha(path)==(allowed.get(n,d)if live else d),('Current input phase',n)
  for n,d in MANIFEST['qualified_inputs'].items():assert sha(OUT/'qualified-inputs'/n)==d,('Qualified snapshot',n)
 for n,d in MANIFEST['task_files'].items():assert sha(TOOLROOT/n)==d,('Task source',n)
 for n,v in MANIFEST['proposals'].items():assert sha(OUT/v['path'])==v['sha256'],('Proposed file',n)
 for n,d in MANIFEST['private_artifacts'].items():assert sha(OUT/n)==d,('Pinned private artifact',n)
 assert sha(OUT/'qualified-owner.o')==MANIFEST['raw_owner_sha256']
 WORK.mkdir(exist_ok=True)
 for n,d in MANIFEST['qualified_inputs'].items():
  destination=WORK/n
  if not destination.exists():
   import shutil
   destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(OUT/'qualified-inputs'/n,destination)
 _CHECKED=True;return live
