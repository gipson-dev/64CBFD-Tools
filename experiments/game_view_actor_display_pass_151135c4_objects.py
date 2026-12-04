"""Qualify the independent stack-store swap, both owners and both full padders."""
import csv,io,json,sys
from tools.experiments import game_view_actor_display_pass_151135c4_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
OWNER='generated_13D350';ASM=p.B/'conker/asm/13D350.s';BASE_GUARDS=p.B/'conker/retail_word_patches.us.csv';GUARDS=p.O/'retail_word_patches.us.csv'
CYCLE=tuple(range(60,69))
def assemble(text,label):
 path=p.O/(label+'.s');obj=path.with_suffix('.o')
 if path.exists() or obj.exists():assert path.read_bytes()==text.encode() and obj.is_file();return obj
 path.write_bytes(text.encode());r=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_bytes((r.stdout+r.stderr).encode());assert r.returncode==0 and not r.stderr,r.stderr[-2000:];return obj
def emit(kind,obj,override=None,guards=GUARDS):
 retained={}
 full=ASM.read_text()
 for name in ('func_15114CC4','func_15114D24'):
  a=full.index('glabel '+name+'\n');b=full.index('endlabel '+name,a)+len('endlabel '+name)
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+full[a:b]+'\n';text=text.replace('endlabel '+name,'.size '+name+',.-'+name)
  retained[name]=assemble(text,'retained-'+name)
 args=dict(word_patches_path=guards,function_objects=dict(retained,**(override or {})))
 if kind=='generated':return pg.emit_padded_assembly(obj,ASM,filename=OWNER,**args)
 return restore_labels(pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,**args),ASM)
def checked(raw,refs,truth,tr):
 assert len(truth)==528 and p.sha(p.O/'original-target.bin')=='6fb32e0fd223bedc26d5844fd52346f3a6bce2d1bb0a3d5d11cbd414abf33bf0'
 if len(raw)!=528 or len(refs)!=23:raise ValueError('Display-pass body length/bindings changed')
 words=list(p.struct.unpack('>132I',raw));retail=list(p.struct.unpack('>132I',truth))
 if not(words[:60]==retail[:60] and words[69:]==retail[69:] and words[60]==retail[68]==0x00008825 and words[61:69]==retail[60:68]):raise ValueError('Display-pass body changed outside its complete independent cycle')
 wanted={at+4 if 240<=at<272 else at:binding for at,binding in tr.items()}
 if refs!=wanted:raise ValueError('A binding did not follow its independently moved instruction')
 # One S1-zero crosses eight invariant setup words. None reads/writes RAM,
 # branches/calls, writes S1 or reads its previous value. Empty-path epilogue
 # restores S1; later code has no S1 use outside the skipped counted loop.
 for w in retail[60:68]:
  op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31
  assert op in (9,15) or op==0 and w&63==33
  assert (rt if op else rd)!=17 and (op==15 or rs!=17) and (op!=0 or rt!=17)
 for i,w in enumerate(retail):
  op=w>>26
  if op in (1,4,5,6,7,20,21,22,23):assert i+1+(((w&65535)^32768)-32768) not in range(61,69)
 return truth

def make_guards():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);checked(raw,refs,truth,tr)
 base=BASE_GUARDS.read_bytes();assert not any(row['function']==p.FN for row in csv.DictReader(io.StringIO(base.decode())))
 out=io.StringIO(newline='');writer=csv.writer(out,lineterminator='\n')
 def binding(rows):return ';'.join(kind+':'+name for kind,name in rows) if rows else '-'
 for i in CYCLE:
  before=p.struct.unpack_from('>I',raw,4*i)[0];after=p.struct.unpack_from('>I',truth,4*i)[0]
  writer.writerow([OWNER,p.FN,hex(4*i),f'0x{before:08X}',f'0x{after:08X}',binding(refs.get(4*i,[])),binding(tr.get(4*i,[])),'Normalize independent view-draw cursor initialization and invariant root setup schedule','','','false'])
 GUARDS.write_bytes(base+out.getvalue().encode());assert GUARDS.read_bytes().startswith(base)

def caller():
 name='conker/src/game_45B80.c';text=(p.B/name).read_text();old='s32  func_151135C4(s32 arg0, s32 arg1, s16 arg2);';new='Gfx *func_151135C4(Gfx *commands, s32 mode, s16 view);';assert text.count(old)==1;text=text.replace(old,new)
 for old,new,count in [('(Gfx *)func_151135C4((s32)commands, 1, view)','func_151135C4(commands, 1, view)',1),('(Gfx *)func_151135C4((s32)commands, 0, view)','func_151135C4(commands, 0, view)',2)]:assert text.count(old)==count;text=text.replace(old,new)
 (p.O/'selected-caller-source.c').write_bytes(text.encode());before,bd=p.compile_owner(p.R,p.O,(p.B/name).read_text(),'caller-before',flags=p.FLAGS);after,ad=p.compile_owner(p.R,p.O,text,'caller-selected',flags=p.FLAGS)
 (p.O/'caller-before-diagnostics.txt').write_bytes(bd.encode());(p.O/'caller-selected-diagnostics.txt').write_bytes(ad.encode())
 assert bd.replace('caller-before.c','CALLER.c')==ad.replace('caller-selected.c','CALLER.c')
 assert same_functions(before,after,set())==16 and p.normalized_pools(before)==p.normalized_pools(after) and alloc_pools(before)==alloc_pools(after)
 objects=[]
 for label,obj in [('before',before),('selected',after)]:
  result=assemble(pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt','game_45B80',word_patches_path=BASE_GUARDS),'caller-'+label+'-padded');assert result.read_bytes()==(p.B/'conker/build/src/game_45B80.c.o').read_bytes();objects.append(result)
 return dict(source=name,source_sha256=p.sha(p.O/'selected-caller-source.c'),all16_raw_functions_and_bindings_fixed=True,pools_and_all_allocatable_sections_fixed=True,both_padded_objects_equal_baseline=True,raw_before_sha256=p.sha(before),raw_after_sha256=p.sha(after),padded_sha256=p.sha(objects[0]),prototype_and_three_calls_repaired=True,diagnostics_identical_after_exact_source_filename_normalization=True,existing_diagnostics_bytes=len(bd.encode()),before_diagnostics_SHA256=p.sha(p.O/'caller-before-diagnostics.txt'),after_diagnostics_SHA256=p.sha(p.O/'caller-selected-diagnostics.txt'),shared_CRLF_header_unchanged=True)
def main():
 make_guards();raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);checked(raw,refs,truth,tr)
 neighbors=len(p.parse_object(p.O/'before.o')[1])-1;assert neighbors>4
 assert same_functions(p.O/'before.o',p.O/'selected-owner.o',{p.FN})==neighbors and p.normalized_pools(p.O/'before.o')==p.normalized_pools(p.O/'selected-owner.o') and alloc_pools(p.O/'before.o')==alloc_pools(p.O/'selected-owner.o')
 result=[]
 for kind in ('generated','generic'):
  before=assemble(emit(kind,p.O/'before.o',guards=BASE_GUARDS),'before-labeled-'+kind);assert before.read_bytes()==(p.B/'conker/build/src/game/generated_13D350.c.o').read_bytes()
  selected=assemble(emit(kind,p.O/'selected-owner.o'),'selected-labeled-'+kind);reference=assemble(emit(kind,p.O/'before.o',{p.FN:p.O/'original-target.o'},guards=BASE_GUARDS),'original-substitution-labeled-'+kind)
  assert selected.read_bytes()==reference.read_bytes() and p.payload(selected,p.FN)==(truth,tr) and same_functions(before,selected,{p.FN})==neighbors and p.normalized_pools(before)==p.normalized_pools(selected);result.append(selected)
 assert result[0].read_bytes()==result[1].read_bytes()
 for kind,obj in zip(('generated','generic'),result):(p.O/('selected-'+kind+'.o')).write_bytes(obj.read_bytes())
 cr=caller()
 out=dict(function=p.FN,source_sha256=p.sha(p.O/'selected-source.c'),raw_object_sha256=p.sha(p.O/'selected-owner.o'),raw_payload_sha256=p.hashlib.sha256(raw).hexdigest(),padded_object_sha256=p.sha(result[0]),raw_words=132,retail_words=132,retail_slot_words=132,alignment_words=0,frame=80,raw_byte_exact=False,guard_rows_added=9,insertions=0,omissions=0,bindings=23,neighbors=neighbors,all_raw_and_padded_neighbors_fixed=True,pools_and_all_allocatable_sections_fixed=True,both_complete_padders_equal=True,independent_original_substitution_equal=True,default_profile_preserved=True,closed_independent_setup_cycle_proved=True,caller_declaration=cr,guard_ledger_SHA256=p.sha(GUARDS),source_installed=False,matching_credit=0)
 (p.O/'objects-screen.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
