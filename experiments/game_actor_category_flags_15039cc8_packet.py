"""Pinned one-owner/guard packet with separate before and installed phases."""
from pathlib import Path
import hashlib,json,os,struct
TOOLROOT=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get('CBFD_CONSUMER_ROOT',Path(__file__).resolve().parents[2])).resolve()
MANIFEST=json.loads(Path(__file__).with_name('game_actor_category_flags_15039cc8_manifest.json').read_bytes())
OUT=ROOT/MANIFEST['build'];_CHECKED=False
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def installed():
 live=sha(ROOT/MANIFEST['source'])==MANIFEST['selected_sha256']
 for n,v in MANIFEST['proposals'].items():assert sha(ROOT/n)==(v['sha256']if live else MANIFEST['inputs'][n]),('Mixed source/guard phase',n)
 return live
def verify_debugger_dependency(spec):
 """Reuse exact Make derivations; audit every section and bounded epoch field."""
 old=(OUT/'baseline'/spec['path']).read_bytes();new=(ROOT/spec['path']).read_bytes()
 assert hashlib.sha256(old).hexdigest()==MANIFEST['inputs'][spec['path']]
 assert hashlib.sha256(new).hexdigest()==spec['after_sha256']
 q=json.loads((OUT/'dependent-debugger-audit.json').read_bytes())
 assert q['full_object_accounted_by_debug_payload_and_exact_extent_fields']
 H=struct.Struct('>16sHHIIIIIHHHHHH');S=struct.Struct('>10I')
 def sections(data):
  h=H.unpack_from(data);ss=[S.unpack_from(data,h[6]+i*h[11])for i in range(h[12])];st=ss[h[13]];strings=data[st[4]:st[4]+st[5]]
  return h,{strings[v[0]:].split(b'\0')[0].decode():(v,data[v[4]:v[4]+v[5]])for v in ss}
 oh,a=sections(old);nh,b=sections(new)
 assert a.keys()==b.keys()and oh[:6]==nh[:6]and nh[6]==oh[6]+92 and oh[7:]==nh[7:]
 dh=a['.mdebug'][0];end=dh[4]+dh[5];assert not(dh[2]&2)
 predicted=bytearray(old[:dh[4]]+b['.mdebug'][1]+old[end:]);struct.pack_into('>I',predicted,32,nh[6])
 for index,(name,(head,data))in enumerate(a.items()):
  other,after=b[name];expected=list(head)
  if name=='.mdebug':expected[5]+=92;struct.pack_into('>I',predicted,nh[6]+index*S.size+20,expected[5])
  else:
   assert data==after,('Dependent debugger payload',name)
   if head[4]>=end:expected[4]+=92;struct.pack_into('>I',predicted,nh[6]+index*S.size+16,expected[4])
  assert tuple(expected)==other,('Dependent debugger section header',name)
 assert predicted==new, 'Unaccounted dependent object byte'
 for row,expected in zip(q['independent_actual_Make_derivations'],[old,new]):
  assert row['canonical_cwd_and_argv_preserved']and row['complete_object_equal_after_44_exact_compilation_epoch_fields']
  data=bytearray((OUT/('debugger-'+row['phase']+'-derived.o')).read_bytes());fields=row['compilation_epoch_fields'];assert len(fields['offsets'])==44 and fields['bytes_each']==10
  assert fields['verified_against_actual_build_clock']and int(fields['observed_Make_start'])<=int(fields['derived'])<=int(fields['observed_Make_end'])
  _,parts=sections(data);head=parts['.mdebug'][0]
  for at in fields['offsets']:
   assert head[4]<=at<at+10<=head[4]+head[5]and not(head[2]&2)
   assert data[at-1:at]==b'\0'and data[at+10:at+11]==b'\0'and data[at:at+10]==fields['derived'].encode()
   data[at:at+10]=fields['expected'].encode()
  assert data==expected,'Dependent Make derivation changed beyond pinned epoch fields'

def prepare():
 global _CHECKED
 live=installed();allowed={n:v['sha256']for n,v in MANIFEST['proposals'].items()}
 allowed.update({MANIFEST['object']:MANIFEST['padded_sha256'],'conker/build/conker.us.elf':MANIFEST['predicted_ELF_sha256']})
 dependency=MANIFEST['dependent_debugger'];allowed[dependency['path']]=dependency['after_sha256']
 if not _CHECKED:
  if live:verify_debugger_dependency(dependency)
  for n,d in MANIFEST['inputs'].items():
   path=TOOLROOT/n[6:]if n.startswith('tools/')else ROOT/n
   frozen=OUT/'baseline'/n
   if frozen.is_file():assert sha(frozen)==d,('Frozen baseline',n)
   assert sha(path)==(allowed.get(n,d)if live else d),('Current input phase',n)
  for n,d in MANIFEST['qualified_inputs'].items():assert sha(OUT/'qualified-inputs'/n)==d,('Qualified snapshot',n)
 for n,d in MANIFEST['task_files'].items():assert sha(TOOLROOT/n)==d,('Task source',n)
 for n,v in MANIFEST['proposals'].items():assert sha(OUT/v['path'])==v['sha256'],('Proposed file',n)
 for n,d in MANIFEST['private_artifacts'].items():assert sha(OUT/n)==d,('Pinned private artifact',n)
 assert sha(OUT/'selected-owner.o')==MANIFEST['raw_owner_sha256']
 _CHECKED=True;return live
