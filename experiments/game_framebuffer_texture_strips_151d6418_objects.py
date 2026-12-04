"""Both whole-owner padders equal an independent direct original-ASM reference."""
import json,sys
from tools.experiments import game_framebuffer_texture_strips_151d6418_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_203340';ASM=p.B/'conker/asm/203340.s';BASE_GUARDS=p.B/'conker/retail_word_patches.us.csv';GUARDS=BASE_GUARDS
def assemble(text,label):
 path=p.O/(label+'.s');obj=path.with_suffix('.o')
 if path.exists() or obj.exists():assert path.read_bytes()==text.encode() and obj.is_file();return obj
 path.write_bytes(text.encode());r=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_bytes((r.stdout+r.stderr).encode());assert r.returncode==0 and not r.stderr,r.stderr[-2000:];return obj
def emit(kind,obj,override=None):
 args=dict(word_patches_path=GUARDS,function_objects=dict(override or {}))
 if kind=='generated':return pg.emit_padded_assembly(obj,ASM,filename=OWNER,**args)
 assert not pg.parse_retail_slice(ASM)[3]
 return pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,**args)
def checked(raw,refs,truth,tr):
 assert len(raw)==len(truth)==728 and p.hashlib.sha256(truth).hexdigest()=='cd5e65e68818466b09cf139b5996575a831a180514025a5a26a91f2826c566c7'
 if (raw,refs)!=(truth,tr):raise ValueError('Direct framebuffer strip body or bindings changed')
 return raw
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN)
 if (raw,refs)!=(truth,tr):raise ValueError('Direct strip recovery differs from independent original assembly')
 assert len(raw)==728 and len(refs)==4 and not any(row['function']==p.FN for row in __import__('csv').DictReader(GUARDS.open()))
 raw_neighbors=same_functions(p.O/'before.o',p.O/'selected-owner.o',{p.FN});assert raw_neighbors==4
 assert p.normalized_pools(p.O/'before.o')==p.normalized_pools(p.O/'selected-owner.o')
 old_alloc,new_alloc=alloc_pools(p.O/'before.o'),alloc_pools(p.O/'selected-owner.o')
 assert {k:v for k,v in old_alloc.items() if k!='.reginfo'}=={k:v for k,v in new_alloc.items() if k!='.reginfo'}
 old_reg,new_reg=old_alloc['.reginfo'],new_alloc['.reginfo'];original_reg=alloc_pools(p.O/'original-target.o')['.reginfo']
 assert old_reg[:4]==new_reg[:4] and old_reg[5]==new_reg[5]==() and old_reg[4][4:]==new_reg[4][4:]
 old_mask,new_mask,original_mask=[p.struct.unpack_from('>I',r[4])[0] for r in (old_reg,new_reg,original_reg)]
 assert (old_mask,new_mask)==(0xa307dffe,0xe3fffffe) and new_mask==old_mask|original_mask
 result=[]
 for kind in ('generated','generic'):
  before=assemble(emit(kind,p.O/'before.o'),'before-'+kind);assert before.read_bytes()==(p.B/'conker/build/src/game/generated_203340.c.o').read_bytes()
  selected=assemble(emit(kind,p.O/'selected-owner.o'),'selected-'+kind);reference=assemble(emit(kind,p.O/'before.o',{p.FN:p.O/'original-target.o'}),'original-substitution-'+kind)
  assert selected.read_bytes()==reference.read_bytes() and p.payload(selected,p.FN)==(truth,tr)
  assert same_functions(before,selected,{p.FN})==4 and p.normalized_pools(before)==p.normalized_pools(selected);result.append(selected)
 assert result[0].read_bytes()==result[1].read_bytes()
 out=dict(function=p.FN,source_sha256=p.sha(p.O/'selected-source.c'),raw_object_sha256=p.sha(p.O/'selected-owner.o'),raw_payload_sha256=p.hashlib.sha256(raw).hexdigest(),padded_object_sha256=p.sha(result[0]),raw_words=182,retail_words=182,frame=64,raw_byte_exact=True,guard_rows_added=0,insertions=0,omissions=0,bindings=4,neighbors=4,all_raw_and_padded_neighbors_fixed=True,all_other_allocatable_sections_fixed=True,compiler_GPR_mask_union_explicitly_audited=dict(before=hex(old_mask),after=hex(new_mask),original_target=hex(original_mask)),both_complete_padders_equal=True,independent_original_substitution_equal=True,default_profile_preserved=True,guard_ledger_SHA256=p.sha(GUARDS),source_installed=False,matching_credit=0)
 (p.O/'objects-screen.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
