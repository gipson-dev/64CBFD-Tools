"""Predict both declared function changes from ABI-only C plus original target ASM."""
from pathlib import Path
from tools.experiments import game_rate_driven_emitter_150e9e34_packet as target_packet
import hashlib,json,re,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments import game_rate_driven_emitter_150e9e34_match as objects
from tools.experiments.game_resource_record_query_150eb484_image import predict_metadata
from tools.experiments.game_remaining_donor_candidates import function_span
compile_owner=target_packet.compile_owner
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.check_game_data_layout import audit_layout
from tools import pad_generated_object as pg
sys.modules.setdefault('pad_generated_object',pg)
from tools import pad_c_object as pc
FN='func_150E9E34';PROVIDER='func_150E9890';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def link(where,obj,label):
 text=(B/'conker/build/conker.ld').read_text();old='build/src/game/generated_116D40.c.o';assert text.count(old)==1;text=text.replace(old,obj.relative_to(R/'conker').as_posix());script=where/(label+'.ld');script.write_text(text);elf=where/(label+'.elf');q=subprocess.run(['mips-linux-gnu-ld','-T',script.relative_to(R/'conker').as_posix(),*['-T'+n for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(R/'conker').as_posix()],cwd=R/'conker',capture_output=True,text=True);assert q.returncode==0,q.stderr;return elf
def main():
 target_packet.prepare()
 where=O/'image-qualification';where.mkdir(exist_ok=True);before_source=(B/'conker/src/game/generated_116D40.c').read_text()
 # Recover only the provider's argument words independently of the selected
 # target and its literal binder. Pointer spelling does not affect O32 homes.
 a,z=function_span(before_source,PROVIDER);reference_source=before_source[:a]+'''s32 func_150E9890(void *position, void *velocity, f32 scale, u32 mode, u32 identity) {
    return 0;
}'''+before_source[z:]
 old,diag=compile_owner(R,where,before_source,'reference-before');assert not diag
 oldtext=pc.emit_padded_assembly(old,B/'conker/retail_layout.us.txt','generated_116D40',word_patches_path=B/'conker/retail_word_patches.us.csv');oldobj=where/'reference-before.padded.o';objects.assemble(oldtext,oldobj);assert oldobj.read_bytes()==(B/'conker/build/src/game/generated_116D40.c.o').read_bytes()
 interface,diag=compile_owner(R,where,reference_source,'independent-ABI-only');assert not diag;provider_bytes,provider_refs=payload(interface,PROVIDER);assert len(provider_bytes)==28 and not provider_refs
 emitted=pc.emit_padded_assembly(interface,B/'conker/retail_layout.us.txt','generated_116D40',word_patches_path=B/'conker/retail_word_patches.us.csv');start=emitted.index('.globl '+FN+'\n');assert len(re.findall(r'^\.globl ',emitted,re.M))==2 and '.section .text'in emitted and '.section .rodata'not in emitted
 assembly=(B/'conker/asm/116D40.s').read_text();body=assembly.split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0]
 aftertext=emitted[:start]+'.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+body+'.size '+FN+',.-'+FN+'\n.space 8,0\n';reference_obj=where/'reference-after.o';objects.assemble(aftertext,reference_obj)
 reference_elf=link(where,reference_obj,'reference');before=(B/'conker/build/conker.us.elf').read_bytes();wanted=bytearray(before);rom=(R/'conker/conker.us.bin').read_bytes()
 for name,address,content in((PROVIDER,0x150e9890,provider_bytes),(FN,0x150e9e34,rom[0x1172e4:0x117488])):
  offset=elf_slot_offset(before,address,len(content));wanted[offset:offset+len(content)]=content
  rows=[(pos,v)for pos,n,v,_ in symbol_rows(before)if n==name];assert len(rows)==1;pos,v=rows[0];assert v[1:3]==(address,12);struct.pack_into('>I',wanted,pos+8,len(content))
 predicted,moved=predict_metadata(bytes(wanted),reference_elf.read_bytes());path=where/'predicted.elf';path.write_bytes(predicted);actual=link(where,O/'make-owner/src/game/generated_116D40.c.o','actual-selected');assert actual.read_bytes()==predicted
 assert payload(reference_obj,PROVIDER)==payload(O/'qualified-owner/selected-generic.o',PROVIDER)
 data=audit_layout(actual,R/'conker');assert data['exact']and data['owner_count']==720 and data['different_owner_count']==0
 q=dict(reference_uses_frozen_before_C_plus_independent_ABI_only_C_and_original_target_ASM=True,declared_changed_functions=[PROVIDER,FN],provider_ABI_only_matching_credit=0,metadata_permuted_records=moved,predicted_ELF_sha256=sha(path),changed_bytes=sum(a!=b for a,b in zip(before,predicted)),exclusions=0,strict_predicted_ELF_equal=True,protected_data_audit=data,all_changes_include_provider_stub=True,source_installed=target_packet.installed(),matching_credit=0,goal_status='active');(O/'private-image.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='metadata_permuted_records'}),flush=True);return q
if __name__=='__main__':main()
