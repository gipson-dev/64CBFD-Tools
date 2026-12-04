"""Direct125-word body, separate alignment word and unchanged typed caller owner."""
import csv,json,sys
from tools.experiments import game_framebuffer_capture_pass_151d6778_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_203340';ASM=p.B/'conker/asm/203340.s';BASE_GUARDS=p.B/'conker/retail_word_patches.us.csv';GUARDS=BASE_GUARDS
def assemble(text,label):
 path=p.O/(label+'.s');obj=path.with_suffix('.o')
 if path.exists() or obj.exists():assert path.read_bytes()==text.encode() and obj.is_file();return obj
 path.write_bytes(text.encode());r=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_bytes((r.stdout+r.stderr).encode());assert r.returncode==0 and not r.stderr,r.stderr[-1800:];return obj
def emit(kind,obj,override=None):
 args=dict(word_patches_path=GUARDS,function_objects=dict(override or {}))
 if kind=='generated':return pg.emit_padded_assembly(obj,ASM,filename=OWNER,**args)
 return pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,**args)
def checked(raw,refs,truth,tr):
 assert len(truth)==500 and len(tr)==28 and p.sha(p.O/'original-target.bin')=='86f788108ae257785bdf53f0b2823a1ad1e9e96e666641647cadfae4b2464667'
 if (raw,refs)!=(truth,tr):raise ValueError('Direct capture-pass words or bindings changed')
 return raw
def audit_allocatable(before,after,original):
 a,b,c=[alloc_pools(path) for path in (before,after,original)]
 assert {k:v for k,v in a.items() if k!='.reginfo'}=={k:v for k,v in b.items() if k!='.reginfo'}
 old,new=a['.reginfo'],b['.reginfo'];assert old[:4]==new[:4] and old[5]==new[5]==()
 x,y,z=[p.struct.unpack('>6I',row[4]) for row in (old,new,c['.reginfo'])]
 assert x==(0xe3fffffe,0,0,0,0,0x7ff0) and y==(0xe3fffffe,0,0xd0ff1,0,0,0x7ff0)
 assert z[2]==0x50551 and y[2]&z[2]==z[2] and y[2]>>20==0
 return dict(before_CP1_mask=hex(x[2]),after_IDO_allocation_CP1_mask=hex(y[2]),original_literal_FP_register_mask=hex(z[2]),literal_mask_included=True,only_caller_saved_FP_registers=True,all_GPR_other_CPR_and_GP_metadata_fixed=True,all_other_allocatable_sections_fixed=True)
def caller():
 name='conker/src/game_45B80.c';text=(p.B/name).read_text();old='s32  func_151D6778(s32 arg0);';new='Gfx *func_151D6778(Gfx *commands);';assert text.count(old)==1;text=text.replace(old,new)
 old='(Gfx *)func_151D6778((s32)commands)';new='func_151D6778(commands)';assert text.count(old)==2;text=text.replace(old,new)
 (p.O/'selected-caller-source.c').write_bytes(text.encode());before,bd=p.compile_owner(p.R,p.O,(p.B/name).read_text(),'caller-before',flags=p.FLAGS);after,ad=p.compile_owner(p.R,p.O,text,'caller-selected',flags=p.FLAGS)
 (p.O/'caller-before-diagnostics.txt').write_bytes(bd.encode());(p.O/'caller-selected-diagnostics.txt').write_bytes(ad.encode());assert bd.replace('caller-before.c','CALLER.c')==ad.replace('caller-selected.c','CALLER.c')
 assert same_functions(before,after,set())==16 and p.normalized_pools(before)==p.normalized_pools(after) and alloc_pools(before)==alloc_pools(after)
 objects=[]
 for label,obj in [('before',before),('selected',after)]:
  result=assemble(pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt','game_45B80',word_patches_path=BASE_GUARDS),'caller-'+label+'-padded');assert result.read_bytes()==(p.B/'conker/build/src/game_45B80.c.o').read_bytes();objects.append(result)
 return dict(source=name,source_sha256=p.sha(p.O/'selected-caller-source.c'),all16_raw_functions_and_bindings_fixed=True,pools_and_all_allocatable_sections_fixed=True,both_padded_objects_equal_baseline=True,raw_before_sha256=p.sha(before),raw_after_sha256=p.sha(after),padded_sha256=p.sha(objects[0]),prototype_and_two_calls_repaired=True,diagnostics_identical_after_exact_source_filename_normalization=True,existing_diagnostics_bytes=len(bd.encode()),before_diagnostics_SHA256=p.sha(p.O/'caller-before-diagnostics.txt'),after_diagnostics_SHA256=p.sha(p.O/'caller-selected-diagnostics.txt'),shared_CRLF_header_unchanged=True)
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);checked(raw,refs,truth,tr);assert not any(r['function']==p.FN for r in csv.DictReader(GUARDS.open()))
 assert same_functions(p.O/'before.o',p.O/'selected-owner.o',{p.FN})==4 and p.normalized_pools(p.O/'before.o')==p.normalized_pools(p.O/'selected-owner.o')
 metadata=audit_allocatable(p.O/'before.o',p.O/'selected-owner.o',p.O/'original-target.o')
 result=[]
 for kind in ('generated','generic'):
  before=assemble(emit(kind,p.O/'before.o'),'before-'+kind);assert before.read_bytes()==(p.B/'conker/build/src/game/generated_203340.c.o').read_bytes()
  selected=assemble(emit(kind,p.O/'selected-owner.o'),'selected-'+kind);reference=assemble(emit(kind,p.O/'before.o',{p.FN:p.O/'original-target.o'}),'original-substitution-'+kind)
  assert selected.read_bytes()==reference.read_bytes() and p.payload(selected,p.FN)==(truth,tr) and same_functions(before,selected,{p.FN})==4 and p.normalized_pools(before)==p.normalized_pools(selected);result.append(selected)
 assert result[0].read_bytes()==result[1].read_bytes();cr=caller()
 slot=(p.O/'original-slot.bin').read_bytes();assert len(slot)==504 and slot[:500]==(p.O/'original-target.bin').read_bytes() and slot[500:]==bytes(4)
 for name in ('conker/src/init_3C40.c','conker/src/game_476D0.c'):
  fp=json.loads((p.B/'fingerprints.json').read_bytes());assert name in fp['inputs'] and p.sha(p.B/name)==fp['inputs'][name]
 out=dict(function=p.FN,source_sha256=p.sha(p.O/'selected-source.c'),raw_object_sha256=p.sha(p.O/'selected-owner.o'),raw_payload_sha256=p.hashlib.sha256(raw).hexdigest(),padded_object_sha256=p.sha(result[0]),raw_words=125,retail_body_words=125,retail_slot_words=126,retained_alignment_words=1,frame=32,raw_byte_exact=True,guard_rows_added=0,insertions=0,omissions=0,bindings=28,neighbors=4,all_raw_and_padded_neighbors_fixed=True,raw_allocation_metadata_audit=metadata,both_complete_padders_equal=True,independent_original_substitution_equal=True,default_profile_preserved=True,caller_declaration=cr,helper_definition_signatures_pinned=True,guard_ledger_SHA256=p.sha(GUARDS),source_installed=False,matching_credit=0)
 (p.O/'objects-screen.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
