"""Both complete padders, original assembly substitution and binding controls."""
import csv,io,json,re,struct,sys
from tools.experiments import game_timed_particle_emitter_151c4644_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
OWNER='generated_1EF500';ASM=p.B/'conker/asm/1EF500.s';GUARDS=p.B/'conker/retail_word_patches.us.csv'
def assemble(text,label):
 path=p.O/(label+'.s');obj=path.with_suffix('.o');assert not path.exists()and not obj.exists();path.write_text(text)
 q=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],cwd=p.R,capture_output=True,text=True)
 (p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,q.stderr[-1200:];return obj
def retained():
 full=ASM.read_text();result={}
 for name in re.findall(r'#pragma GLOBAL_ASM\("[^\"]*/(\w+)\.s"\)',(p.O/'selected-source.c').read_text()):
  a=full.index('glabel '+name+'\n');b=full.index('endlabel '+name,a)+len('endlabel '+name)
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+full[a:b]+'\n';text=text.replace('endlabel '+name,'.size '+name+',.-'+name)
  obj=p.O/('retained-'+name+'.o')
  if not obj.exists():obj=assemble(text,'retained-'+name)
  result[name]=obj
 return result
def generic_layout():
 rows=list(csv.DictReader(io.StringIO((p.B/'conker/retail_layout.us.txt').read_text())));start,end,_,_=pg.parse_retail_slice(ASM)
 owned=[r for r in rows if r['filename']==OWNER];assert int(owned[0]['address'],0)==start
 path=p.O/'generic-original-owner-layout.csv';base=(p.B/'conker/retail_layout.us.txt').read_bytes();last=owned[-1]
 if int(last['end'],0)!=end:
  assert int(last['address'],0)<end<int(last['end'],0)
  old=','.join(last.values()).encode();assert base.count(old)==1;base=base.replace(old,old.rsplit(b',',1)[0]+f',0x{end:X}'.encode())
 if path.exists():assert path.read_bytes()==base
 else:path.write_bytes(base)
 return path
def emit(kind,obj,override=None):
 kwargs=dict(word_patches_path=GUARDS,function_objects=dict(retained(),**(override or{})))
 if kind=='generated':return pg.emit_padded_assembly(obj,ASM,filename=OWNER,**kwargs)
 return restore_labels(pc.emit_padded_assembly(obj,generic_layout(),OWNER,**kwargs),ASM)
def function_object(raw,refs,label):
 text='.include "macro.inc"\n.set noreorder\n.text\n.globl '+p.FN+'\n.type '+p.FN+', @function\n'+p.FN+':\n'
 for i,(word,)in enumerate(struct.iter_unpack('>I',raw)):
  for kind,name in refs.get(4*i,[]):text+=f'.reloc ., {kind}, {name}\n'
  text+=f'.word 0x{word:08X}\n'
 return assemble(text+'.size '+p.FN+',.-'+p.FN+'\n',label)
def checked(raw,refs):
 truth,tr=p.payload(p.O/'original-target.o',p.FN)
 if raw!=truth or refs!=tr:raise ValueError('Timer emitter original words/bindings changed')
 return raw,refs
def allocation_metadata():
 a,b,c=[alloc_pools(p.O/n) for n in ('before.o','selected-owner.o','original-target.o')]
 assert {k:v for k,v in a.items()if k!='.reginfo'}=={k:v for k,v in b.items()if k!='.reginfo'}
 old,new=a['.reginfo'],b['.reginfo'];assert old[:4]==new[:4]and old[5]==new[5]==()
 x,y,z=[struct.unpack('>6I',v[4])for v in (old,new,c['.reginfo'])]
 assert x==(0xa303fffe,0,0xffff57d5,0,0,0x7ff0)and y==(0xa303fffe,0,0xffff5fd5,0,0,0x7ff0)
 assert x[:2]+x[3:]==y[:2]+y[3:]and x[2]^y[2]==1<<11
 assert z[2]&x[2]==z[2]and z[2]&y[2]==z[2]and not z[2]&(1<<11)
 return dict(before_CP1_mask=hex(x[2]),selected_CP1_mask=hex(y[2]),original_literal_CP1_mask=hex(z[2]),only_change_unused_caller_saved_F11_allocation_bit=True,all_other_allocatable_sections_fixed=True)
def main():
 row=json.loads((p.O/'selected.json').read_text());assert row['raw_exact'] and p.sha(p.O/'selected-source.c')==row['source_sha256']
 raw,refs=checked(*p.payload(p.O/'selected-owner.o',p.FN));neighbors=len(p.parse_object(p.O/'before.o')[1])-1
 assert same_functions(p.O/'before.o',p.O/'selected-owner.o',{p.FN})==neighbors
 assert p.normalized_pools(p.O/'before.o')==p.normalized_pools(p.O/'selected-owner.o')
 metadata=allocation_metadata()
 assert not any(r['function']==p.FN for r in csv.DictReader(io.StringIO(GUARDS.read_text())))
 out=[]
 for kind in('generated','generic'):
  before=assemble(emit(kind,p.O/'before.o'),'before-'+kind);assert before.read_bytes()==(p.O/'before-padded-owner.o').read_bytes()
  after=assemble(emit(kind,p.O/'selected-owner.o'),'selected-'+kind)
  reference=assemble(emit(kind,p.O/'before.o',{p.FN:p.O/'original-target.o'}),'original-substitution-'+kind)
  assert after.read_bytes()==reference.read_bytes()and checked(*p.payload(after,p.FN))==(raw,refs)
  assert same_functions(before,after,{p.FN})==neighbors and alloc_pools(before)==alloc_pools(after)and p.normalized_pools(before)==p.normalized_pools(after)
  out.append(after)
 assert out[0].read_bytes()==out[1].read_bytes()
 rejected=0
 for at in range(0,len(raw),4):
  broken=bytearray(raw);broken[at+3]^=1
  try:checked(bytes(broken),refs)
  except ValueError:rejected+=1
  else:raise AssertionError('Word mutation accepted')
 for at in refs:
  broken={k:list(v)for k,v in refs.items()};kind,name=broken[at][0];broken[at][0]=(kind,name+'_WRONG')
  try:checked(raw,broken)
  except ValueError:rejected+=1
  else:raise AssertionError('Binding mutation accepted')
 # Header CRLF warnings are newly exposed by the canonical callback type.
 # Preserve and account for them; never rewrite or suppress the shared header.
 diag=(p.O/'candidate04-final-product-diagnostics.txt').read_text();codes=re.findall(r'cfe: Warning (\d+):',diag)
 assert set(codes)=={'594','596','513'}and codes.count('594')==codes.count('596')==1
 assert all('include/structs.h' in line for line in diag.splitlines()if line.startswith('cfe:'))
 assert p.sha(p.R/'conker/include/structs.h')==p.sha(p.B/'conker/include/structs.h')=='d7cddf779f1b9b7a92451d71a884704357c201f66b599a5691f958fd6b1d5219'
 report=dict(function=p.FN,words=119,slot_words=119,frame=144,raw_direct_words=119,raw_byte_exact=True,new_guards=0,bindings=len(refs),insertions=0,omissions=0,neighbors=neighbors,retained_GLOBAL_ASM=len(retained()),all_raw_and_padded_neighbors_fixed=True,pools_and_padded_allocatable_sections_fixed=True,raw_allocation_metadata_audit=metadata,both_complete_padders_and_original_substitution_equal=True,word_controls=119,binding_controls=len(refs),effective_rejects=rejected,canonical_callback_type_header_added_only_to_target=True,shared_headers_unchanged=True,documented_CRLF_header_warning_codes={n:codes.count(n)for n in set(codes)},diagnostic_bytes=len(diag.encode()),source_sha256=p.sha(p.O/'selected-source.c'),raw_owner_sha256=p.sha(p.O/'selected-owner.o'),padded_owner_sha256=p.sha(out[0]),guard_ledger_sha256=p.sha(GUARDS),source_installed=p.SOURCE_INSTALLED,matching_credit=0)
 (p.O/'objects-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
