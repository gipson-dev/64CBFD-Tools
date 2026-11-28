"""Qualify the complete mixed owner and two independent scheduling guards."""
from pathlib import Path
from tools.experiments import game_type_parameter_defaults_151216f8_packet as target_packet
import csv,hashlib,io,json,struct,subprocess,sys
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
FN='func_151216F8';OWNER='generated_14D110'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,path):
 p=path.with_suffix('.assembled.s');p.write_text(text)
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I',str(R/'conker/include'),'-o',str(path),str(p)],capture_output=True,text=True);assert q.returncode==0,q.stderr
def symbols(refs):return{n:int(n.split('_',1)[1],16)for rr in refs.values()for _,n in rr}
def main():
 target_packet.prepare()
 source=target_packet.MANIFEST['selected_source'];before_source=(B/'conker/src/game/generated_14D110.c').read_text()
 assert hashlib.sha256(source.encode()).hexdigest()=='02833e695b447061a348163a250a5e41f77a62c6982068f4e24f39b048245e43'
 before,bd=compile_owner(R,O,before_source,'before-qualified');after,ad=compile_owner(R,O,source,'selected-owner');assert bd==ad==''
 assert same_functions(before,after,(FN,))==4
 assert normalized_pools(before)==normalized_pools(after)
 assembly=(B/'conker/asm/14D110.s').read_text();body=assembly.split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0]
 original='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\nglabel '+FN+'\n'+body+'endlabel '+FN+'\n.size '+FN+',.-'+FN+'\n'
 (O/'original-target.s').write_text(original);truth_obj=O/'original-target.o';assemble(original,truth_obj)
 raw,refs=payload(after,FN);truth,tr=payload(truth_obj,FN);assert len(raw)==len(truth)==460 and refs==tr and len(refs)==4
 words=list(struct.unpack('>115I',raw));retail=list(struct.unpack('>115I',truth));diff=[i for i in range(115)if words[i]!=retail[i]];assert diff==[38,39]
 assert words[38:40]==[0x8c8e0084,0x44819000]and retail[38:40]==list(reversed(words[38:40]))
 # mtc1 AT,F18 has no memory effect or GPR write. lw T6,0x84(A0) does
 # not read F18 or change AT. Their normal-completion states commute exactly.
 swapped=words[:];swapped[38],swapped[39]=swapped[39],swapped[38];assert swapped==retail
 bound=bound_blob(truth,tr,symbols(tr));rom=(R/'conker/conker.us.bin').read_bytes();assert struct.pack('>115I',*bound)==rom[0x14eba8:0x14ed74]
 base=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=base.decode().splitlines()[0].split(',');out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n')
 for i in diff:writer.writerow(dict(filename=OWNER,function=FN,offset=f'0x{i*4:X}',expected=f'0x{words[i]:08X}',replacement=f'0x{retail[i]:08X}',expected_relocations='-',replacement_relocations='-',note='Normalize independent type-default flag load and FP constant schedule',insert_after='',insert_after_relocations='',omit='false'))
 additions=out.getvalue().encode();(O/'guard-additions.csv').write_bytes(additions);(O/'selected-guards.csv').write_bytes(base+additions)
 where=O/'qualified-owner';where.mkdir(exist_ok=True);hashes={}
 for mode,obj in(('before',before),('selected',after)):
  guards=B/'conker/retail_word_patches.us.csv'if mode=='before'else O/'selected-guards.csv'
  for kind in('generic','generated'):
   emitted=pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards)if kind=='generic'else pg.emit_padded_assembly(obj,B/'conker/asm/14D110.s',filename=OWNER,word_patches_path=guards)
   path=where/(mode+'-'+kind+'.o');assemble(emitted,path)
   if mode=='before':assert path.read_bytes()==(B/'conker/build/src/game/generated_14D110.c.o').read_bytes(),('before owner',kind)
   else:
    assert payload(path,FN)==(truth,tr)
    assert same_functions(path,where/('before-'+kind+'.o'),(FN,))==4
    assert normalized_pools(path)==normalized_pools(where/('before-'+kind+'.o'))
   hashes[mode+'-'+kind]=sha(path)
 assert(where/'selected-generic.o').read_bytes()==(where/'selected-generated.o').read_bytes()
 a,z=function_span(source,FN);aa,zz=function_span(before_source,FN);assert source[z:].lstrip()==before_source[zz:].lstrip()
 q=dict(body_words=115,slot_words=115,alignment_words=0,frame=0,new_guards=2,direct_bound_words=113,normalized_payload_and_bindings_exact=True,independent_schedule_indices=diff,
  raw_normal_completion_commutation=True,raw_fault_full_state_parity_claimed=False,raw_and_padded_neighbors=4,external_bindings=4,compiler_pools_unchanged=True,both_before_objects_equal_frozen=True,both_complete_padders_equal=True,
  mixed_owner_GLOBAL_ASM_bodies_retained=source.count('#pragma GLOBAL_ASM'),Makefile_unchanged=True,diagnostics=0,source_sha256=sha(O/'selected-source.c'),raw_sha256=hashlib.sha256(raw).hexdigest(),padded_sha256=sha(where/'selected-generic.o'),guards_sha256=sha(O/'selected-guards.csv'),padder_hashes=hashes,source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'objects.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
