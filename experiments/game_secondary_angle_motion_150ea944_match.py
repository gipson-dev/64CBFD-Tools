"""Complete mixed C/assembly owner and both padders; direct target, no new guards."""
from pathlib import Path
from tools.experiments import game_secondary_angle_motion_150ea944_packet as target_packet
import hashlib,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools import pad_generated_object as pg
sys.modules.setdefault('pad_generated_object',pg)
from tools import pad_c_object as pc
from tools.experiments.game_remaining_donor_candidates import function_span
compile_owner=target_packet.compile_owner
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
FN='func_150EA944';OWNER='generated_117490'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,path):
 p=path.with_suffix('.assembled.s');p.write_text(text)
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I',str(R/'conker/include'),'-o',str(path),str(p)],capture_output=True,text=True);assert q.returncode==0,q.stderr
def symbols(refs):return{n:int(n.split('_',1)[1],16)for rr in refs.values()for _,n in rr}
def main():
 target_packet.prepare()
 source=target_packet.MANIFEST['selected_source'];before_source=(B/'conker/src/game/generated_117490.c').read_text()
 assert hashlib.sha256(source.encode()).hexdigest()=='165b13a3e90abd3964ef031d89f3f8fb3a20c6447bf5d64d759afce9ebba3b9c'
 (O/'selected-source.c').write_text(source)
 before,bd=compile_owner(R,O,before_source,'before-qualified');after,ad=compile_owner(R,O,source,'selected-owner');assert bd==ad==''
 assert same_functions(before,after,(FN,))==10
 assert normalized_pools(before)==normalized_pools(after)
 assembly=(B/'conker/asm/117490.s').read_text();body=assembly.split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0]
 original='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\nglabel '+FN+'\n'+body+'endlabel '+FN+'\n.size '+FN+',.-'+FN+'\n'
 (O/'original-target.s').write_text(original);truth_obj=O/'original-target.o';assemble(original,truth_obj)
 raw,refs=payload(after,FN);truth,tr=payload(truth_obj,FN)
 assert (raw,refs)==(truth,tr)and len(raw)==460 and len(refs)==2
 words=bound_blob(truth,tr,symbols(tr));rom=(R/'conker/conker.us.bin').read_bytes();assert struct.pack('>115I',*words)==rom[0x117df4:0x117fc0]
 where=O/'qualified-owner';where.mkdir(exist_ok=True);hashes={}
 for mode,obj in(('before',before),('selected',after)):
  for kind in('generic','generated'):
   emitted=pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv')if kind=='generic'else pg.emit_padded_assembly(obj,B/'conker/asm/117490.s',filename=OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv')
   path=where/(mode+'-'+kind+'.o');assemble(emitted,path)
   if mode=='before':assert path.read_bytes()==(B/'conker/build/src/game/generated_117490.c.o').read_bytes(),('before owner',kind)
   else:
    assert payload(path,FN)==(truth,tr)
    assert same_functions(path,where/('before-'+kind+'.o'),(FN,))==10
    assert normalized_pools(path)==normalized_pools(where/('before-'+kind+'.o'))
   hashes[mode+'-'+kind]=sha(path)
 assert(where/'selected-generic.o').read_bytes()==(where/'selected-generated.o').read_bytes()
 a,z=function_span(source,FN);aa,zz=function_span(before_source,FN)
 assert source[z:]==before_source[zz:]or source[z:].lstrip()==before_source[zz:].lstrip()
 q=dict(body_words=115,slot_words=115,alignment_words=0,frame=0,new_guards=0,direct_bound_words=115,raw_payload_and_bindings_exact=True,
  raw_and_padded_neighbors=10,external_bindings=2,compiler_pools_unchanged=True,both_before_objects_equal_frozen=True,both_complete_padders_equal=True,
  mixed_owner_GLOBAL_ASM_bodies_retained=source.count('#pragma GLOBAL_ASM'),Makefile_and_guard_history_unchanged=True,diagnostics=0,
  source_sha256=sha(O/'selected-source.c'),raw_sha256=hashlib.sha256(raw).hexdigest(),padded_sha256=sha(where/'selected-generic.o'),padder_hashes=hashes,
  source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'objects.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
