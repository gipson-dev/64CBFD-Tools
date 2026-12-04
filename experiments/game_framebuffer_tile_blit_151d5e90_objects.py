"""Qualify the independent stack-store swap, both owners and both full padders."""
import csv,io,json,sys
from tools.experiments import game_framebuffer_tile_blit_151d5e90_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_203340';ASM=p.B/'conker/asm/203340.s';BASE_GUARDS=p.B/'conker/retail_word_patches.us.csv';GUARDS=p.O/'retail_word_patches.us.csv'
SWAP={81:(0xafa3008c,0xafa50084),82:(0xafa50084,0xafa3008c)}
def assemble(text,label):
 path=p.O/(label+'.s');obj=path.with_suffix('.o')
 if path.exists() or obj.exists():assert path.read_bytes()==text.encode() and obj.is_file();return obj
 path.write_bytes(text.encode());r=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_bytes((r.stdout+r.stderr).encode());assert r.returncode==0 and not r.stderr,r.stderr[-2000:];return obj
def emit(kind,obj,override=None,guards=GUARDS):
 args=dict(word_patches_path=guards,function_objects=dict(override or {}))
 if kind=='generated':return pg.emit_padded_assembly(obj,ASM,filename=OWNER,**args)
 return pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,**args)
def checked(raw,refs,truth,tr):
 assert len(truth)==800 and p.hashlib.sha256(truth).hexdigest()=='6ec95cf223086553f258dd4b9c563af23a538b07bff3ab8cfd798b223ef2de6e'
 if len(raw)!=800 or len(refs)!=4 or refs!=tr:raise ValueError('Tile body length or bindings changed')
 words=list(p.struct.unpack('>200I',raw));retail=list(p.struct.unpack('>200I',truth));differences={i for i in range(200) if words[i]!=retail[i]}
 if differences!=set(SWAP):raise ValueError('Tile body changed outside its two proved stack stores')
 for i,(before,after) in SWAP.items():
  if words[i]!=before or retail[i]!=after:raise ValueError('Independent stack spill preimage changed')
  words[i]=after
 assert words==retail
 # Both instructions store one GPR without modifying any GPR or HI/LO.
 # Their SP-relative, word-aligned destinations differ by eight modulo2^32.
 # They are disjoint for every aligned SP; no intervening instruction or entry.
 assert SWAP[81][0]==SWAP[82][1] and SWAP[81][1]==SWAP[82][0]
 for before,_ in SWAP.values():assert before>>26==43 and before>>21&31==29
 assert (0x8c-0x84)&0xffffffff==8
 for i,w in enumerate(retail):
  op=w>>26
  if op in (1,4,5,6,7,20,21,22,23):
   dest=i+1+(((w&65535)^32768)-32768);assert dest not in (81,82)
 assert not any(w>>26 in (2,3) or w>>26==0 and w&63 in (8,9) and w!=0x03e00008 for w in retail)
 assert not any(int(e['target'],16)==0x151d5e90+4*82 for e in json.loads((p.O/'read-only-census.json').read_bytes())['incoming_control_edges'])
 return p.struct.pack('>200I',*words)
def make_guards():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);checked(raw,refs,truth,tr)
 base=BASE_GUARDS.read_bytes();assert not any(row['function']==p.FN for row in csv.DictReader(io.StringIO(base.decode())))
 out=io.StringIO(newline='');w=csv.writer(out,lineterminator='\n')
 for i,(before,after) in SWAP.items():w.writerow([OWNER,p.FN,hex(i*4),f'0x{before:08X}',f'0x{after:08X}','-','-','Normalize independent framebuffer-tile row and height stack spills','','','false'])
 GUARDS.write_bytes(base+out.getvalue().encode());assert GUARDS.read_bytes().startswith(base)
def caller():
 name='conker/src/game_45B80.c';text=(p.B/name).read_text();old='s32  func_151D5E90(s32 arg0, s32 arg1, s32 arg2, s32 arg3);';new='Gfx *func_151D5E90(Gfx *commands, u32 texture_address, u32 unused0, u32 unused1);';assert text.count(old)==1;text=text.replace(old,new)
 for old,new in [('(Gfx *)func_151D5E90((s32)commands, (&D_8002AAEC)[-(s32)D_800BE9C0], 0, 1)','func_151D5E90(commands, (u32)(&D_8002AAEC)[-(s32)D_800BE9C0], 0, 1)'),('(Gfx *)func_151D5E90((s32)commands, D_800BE9C4, 0, 1)','func_151D5E90(commands, (u32)D_800BE9C4, 0, 1)')]:assert text.count(old)==1;text=text.replace(old,new)
 (p.O/'selected-caller-source.c').write_bytes(text.encode());before,bd=p.compile_owner(p.R,p.O,(p.B/name).read_text(),'caller-before',flags=p.FLAGS);after,ad=p.compile_owner(p.R,p.O,text,'caller-selected',flags=p.FLAGS)
 (p.O/'caller-before-diagnostics.txt').write_bytes(bd.encode());(p.O/'caller-selected-diagnostics.txt').write_bytes(ad.encode())
 assert bd.replace('caller-before.c','CALLER.c')==ad.replace('caller-selected.c','CALLER.c')
 assert same_functions(before,after,set())==16 and p.normalized_pools(before)==p.normalized_pools(after) and alloc_pools(before)==alloc_pools(after)
 objects=[]
 for label,obj in [('before',before),('selected',after)]:
  result=assemble(pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt','game_45B80',word_patches_path=BASE_GUARDS),'caller-'+label+'-padded');assert result.read_bytes()==(p.B/'conker/build/src/game_45B80.c.o').read_bytes();objects.append(result)
 return dict(source=name,source_sha256=p.sha(p.O/'selected-caller-source.c'),all16_raw_functions_and_bindings_fixed=True,pools_and_all_allocatable_sections_fixed=True,both_padded_objects_equal_baseline=True,raw_before_sha256=p.sha(before),raw_after_sha256=p.sha(after),padded_sha256=p.sha(objects[0]),prototype_and_two_calls_repaired=True,diagnostics_identical_after_exact_source_filename_normalization=True,existing_diagnostics_bytes=len(bd.encode()),before_diagnostics_SHA256=p.sha(p.O/'caller-before-diagnostics.txt'),after_diagnostics_SHA256=p.sha(p.O/'caller-selected-diagnostics.txt'),shared_CRLF_header_unchanged=True)
def main():
 make_guards();raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);checked(raw,refs,truth,tr)
 assert same_functions(p.O/'before.o',p.O/'selected-owner.o',{p.FN})==4 and p.normalized_pools(p.O/'before.o')==p.normalized_pools(p.O/'selected-owner.o') and alloc_pools(p.O/'before.o')==alloc_pools(p.O/'selected-owner.o')
 result=[]
 for kind in ('generated','generic'):
  before=assemble(emit(kind,p.O/'before.o',guards=BASE_GUARDS),'before-'+kind);assert before.read_bytes()==(p.B/'conker/build/src/game/generated_203340.c.o').read_bytes()
  selected=assemble(emit(kind,p.O/'selected-owner.o'),'selected-'+kind);reference=assemble(emit(kind,p.O/'before.o',{p.FN:p.O/'original-target.o'},guards=BASE_GUARDS),'original-substitution-'+kind)
  assert selected.read_bytes()==reference.read_bytes() and p.payload(selected,p.FN)==(truth,tr) and same_functions(before,selected,{p.FN})==4 and p.normalized_pools(before)==p.normalized_pools(selected);result.append(selected)
 assert result[0].read_bytes()==result[1].read_bytes();cr=caller()
 out=dict(function=p.FN,source_sha256=p.sha(p.O/'selected-source.c'),raw_object_sha256=p.sha(p.O/'selected-owner.o'),raw_payload_sha256=p.hashlib.sha256(raw).hexdigest(),padded_object_sha256=p.sha(result[0]),raw_words=200,retail_words=200,frame=152,raw_byte_exact=False,guard_rows_added=2,insertions=0,omissions=0,bindings=4,neighbors=4,all_raw_and_padded_neighbors_fixed=True,pools_and_all_allocatable_sections_fixed=True,both_complete_padders_equal=True,independent_original_substitution_equal=True,default_profile_preserved=True,adjacent_disjoint_stack_store_swap_proved=True,caller_declaration=cr,guard_ledger_SHA256=p.sha(GUARDS),source_installed=False,matching_credit=0)
 (p.O/'objects-screen.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
