"""All 305 header-owner sections and complete ECOFF records, with no exclusions."""
from pathlib import Path
import ast,collections,hashlib,json,re,struct,types
from tools.experiments import game_actor_interaction_request_150597fc_compile as q
from tools.experiments.game_record_address_relocator_match import dependent_sections
H=q.PACKET/'header-baseline';S=q.PACKET/'header-shadow';OVER=q.PACKET/'header-overlay'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def section_audit(old,new):
 # Reuse the established complete section/named-relocation audit without its
 # unrelated target module's import-time packet bindings.
 src=q.TOOLROOT/'experiments/game_channel_command_poller_header_audit.py';tree=ast.parse(src.read_text());fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='audit_owner')
 ns=dict(collections=collections,struct=struct,same_functions=q.same_functions,symbol_rows=q.symbol_rows,dependent_sections=dependent_sections,match=types.SimpleNamespace(sha=lambda b:hashlib.sha256(b).hexdigest()))
 exec(compile(ast.Module(body=[fn],type_ignores=[]),str(src),'exec'),ns);result=ns['audit_owner'](old,new)
 assert not any(result['symbol_changes'].values()),result['symbol_changes']
 assert q.normalized_pools(old)==q.normalized_pools(new)
 return result
def debug_canonical(data,overlay=False,phase='old',shadow=S,over=OVER):
 sections=dependent_sections(data)
 if '.mdebug' not in sections:return None
 sh,raw=sections['.mdebug'];h=struct.unpack_from('>HH23I',raw);assert h[0]==0x7009 and not sh[2]&2
 intervals={}
 def table(count,offset,size):
  length=h[count]*size;at=h[offset]
  if not length:return b''
  assert sh[4]<=at and at+length<=sh[4]+sh[5],(count,offset,at,length,sh)
  intervals[count]=(at,at+length)
  return data[at:at+length]
 strings=table(15,16,1);tokens=strings.rstrip(b'\0').split(b'\0');records=[];struct_records=0
 prefix=shadow.relative_to(q.C).as_posix().encode()+b'/';over_bytes=over.relative_to(q.C).as_posix().encode()+b'/'
 def clean(value):
  value=value.replace(prefix,b'build/').replace(over_bytes,b'include/')
  if overlay:value=value.replace(b'-I '+over.relative_to(q.C).as_posix().encode()+b' ',b'')
  return value
 for i,value in enumerate(tokens):
  if value!=b'</4Debug/>':continue
  assert i+3<len(tokens) and re.fullmatch(rb'\d{10}',tokens[i+2]) and tokens[i+3].isdigit()
  filename=clean(tokens[i+1]);size=int(tokens[i+3]);records.append((filename,size));tokens[i+2]=b'<compiler-time>'
  if filename==b'include/structs.h' or filename.endswith(b'/include/structs.h'):
   wanted=(q.O/'proposed-structs.h') if phase=='new' else H/'conker/include/structs.h';assert size==wanted.stat().st_size,(size,wanted.stat().st_size)
   tokens[i+3]=b'<qualified-structs-size>';struct_records+=1
 assert records
 tokens=[clean(v) for v in tokens]
 # String indexes and file-string extents may move; resolve each symbol/file
 # name and compare all remaining descriptor fields and every auxiliary table.
 def name(at):
  assert 0<=at<len(strings);value=strings[at:].split(b'\0',1)[0]
  if re.fullmatch(rb'\d{10}',value):return b'<compiler-time>'
  # File-size symbols are represented below through the complete token list.
  return clean(value)
 fdr=table(19,20,72);syms=table(9,10,12);files=[];symbols=[];seen=set()
 for i in range(h[19]):
  f=struct.unpack_from('>10I2H7I',fdr,72*i);assert f[2]+f[3]<=len(strings)
  files.append((f[0],name(f[2]+f[1]),*f[4:]))
  for j in range(f[4],f[4]+f[5]):
   assert j not in seen;seen.add(j);a,b,c=struct.unpack_from('>3I',syms,12*j);symbols.append((j,name(f[2]+a),b,c))
 assert seen==set(range(h[9]))
 fixed=tuple(h[i] for i in (0,1,2,3,5,7,9,11,13,17,19,21,23))
 other=[table(a,b,n) for a,b,n in ((3,4,1),(5,6,8),(7,8,52),(11,12,12),(13,14,4),(21,22,4),(23,24,16))]
 external=table(17,18,1);covered=sh[4]+96
 for start,end in sorted(intervals.values()):
  assert start>=covered and not any(data[covered:start]);covered=end
 assert not any(data[covered:sh[4]+sh[5]])
 return dict(fixed=fixed,tokens=tokens,external_strings=external,files=files,symbols=symbols,other_tables=other,struct_records=struct_records)

def main():
 rows=[];functions=0;identical=0
 for n,row in q.MANIFEST['header_objects'].items():
  before=H/n;after=q.O/'header-shadow'/n.removeprefix('conker/build/')
  assert sha(before)==row['before_sha256'] and sha(after)==row['after_sha256']
  result=section_audit(before,after);functions+=result['functions_fixed'];identical+=result['identical']
  a=debug_canonical(before.read_bytes());b=debug_canonical(after.read_bytes(),True,'new')
  if a!=b:
   assert n=='conker/build/src/debugger_258ED0.c.o'
   ref=q.O/'controlled-debugger-after.o'
   assert b==debug_canonical(ref.read_bytes(),True,'new',q.PACKET/'header-controlled',q.PACKET/'header-controlled-overlay')
  rows.append(result)
 assert len(rows)==305 and functions==2345 and identical==304
 control=q.O/'controlled-debugger-before.o';old=H/'conker/build/src/debugger_258ED0.c.o'
 assert debug_canonical(old.read_bytes())==debug_canonical(control.read_bytes(),True,'old',q.PACKET/'header-controlled',q.PACKET/'header-controlled-overlay')
 controls=[]
 for n in ('controlled-debugger-before.o','controlled-debugger-after.o'):
  data=bytearray((q.O/n).read_bytes());at=dependent_sections(data)['.mdebug'][0][4];data[at]^=1
  try:debug_canonical(bytes(data),True,'new' if 'after' in n else 'old',q.PACKET/'header-controlled',q.PACKET/'header-controlled-overlay')
  except AssertionError:controls.append(n)
  else:raise AssertionError('Corrupt ECOFF metadata accepted')
 return q.report('header-shadow-qualification',dict(owners=305,compiler_invocations=312,functions_fixed=2345,identical_objects=304,all_code_data_symbols_and_bindings_unchanged=True,metadata_comparison_exclusions=0,original_actual_recipe_receipts_reused_with_exact_objects=True,controlled_type_record_change_closed=True,effective_metadata_controls=controls,source_installed=False,matching_credit=0))
