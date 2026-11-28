"""Predict both declared function changes from ABI-only C plus original target ASM."""
from pathlib import Path
from tools.experiments import game_actor_ring_proximity_151987cc_packet as target_packet
import hashlib,json,re,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments import game_actor_ring_proximity_151987cc_match as objects
from tools.experiments.game_resource_record_query_150eb484_image import predict_metadata
from tools.experiments.game_remaining_donor_candidates import function_span
compile_owner=target_packet.compile_owner
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.check_game_data_layout import audit_layout
from tools import pad_generated_object as pg
sys.modules.setdefault('pad_generated_object',pg)
from tools import pad_c_object as pc
FN='func_151987CC';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def link(where,obj,label):
 text=(B/'conker/build/conker.ld').read_text();old='build/src/game/generated_1C2C60.c.o';assert text.count(old)==1;text=text.replace(old,obj.relative_to(R/'conker').as_posix());script=where/(label+'.ld');script.write_text(text);elf=where/(label+'.elf');q=subprocess.run(['mips-linux-gnu-ld','-T',script.relative_to(R/'conker').as_posix(),*['-T'+n for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(R/'conker').as_posix()],cwd=R/'conker',capture_output=True,text=True);assert q.returncode==0,q.stderr;return elf
def main():
 target_packet.prepare()
 where=O/'image-qualification';where.mkdir(exist_ok=True);before_source=(B/'conker/src/game/generated_1C2C60.c').read_text()
 old,diag=compile_owner(R,where,before_source,'reference-before');assert not diag
 oldtext=pc.emit_padded_assembly(old,B/'conker/retail_layout.us.txt','generated_1C2C60',word_patches_path=B/'conker/retail_word_patches.us.csv');oldobj=where/'reference-before.padded.o';objects.assemble(oldtext,oldobj);assert oldobj.read_bytes()==(B/'conker/build/src/game/generated_1C2C60.c.o').read_bytes()
 emitted=oldtext;start=emitted.index('.globl '+FN+'\n');end=emitted.index('.globl ',start+7);old_chunk=emitted[start:end];assert re.search(r'\.space\s+(?:0x1A0|416),\s*0',old_chunk)
 assembly=(B/'conker/asm/1C2C60.s').read_text();body=assembly.split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0]
 tail=emitted[end:]
 aftertext=emitted[:start]+'.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+body+'.size '+FN+',.-'+FN+'\n'+tail;reference_obj=where/'reference-after.o';objects.assemble(aftertext,reference_obj)
 reference_elf=link(where,reference_obj,'reference');before=(B/'conker/build/conker.us.elf').read_bytes();wanted=bytearray(before);rom=(R/'conker/conker.us.bin').read_bytes()
 name=FN;address=0x151987cc;content=rom[0x1c5c7c:0x1c5e2c]
 offset=elf_slot_offset(before,address,len(content));wanted[offset:offset+len(content)]=content
 rows=[(pos,v)for pos,n,v,_ in symbol_rows(before)if n==name];assert len(rows)==1;pos,v=rows[0];assert v[1:3]==(address,16);struct.pack_into('>I',wanted,pos+8,len(content))
 predicted,moved=predict_metadata(bytes(wanted),reference_elf.read_bytes());path=where/'predicted.elf';path.write_bytes(predicted);actual=link(where,O/'make-owner/src/game/generated_1C2C60.c.o','actual-selected');assert actual.read_bytes()==predicted
 data=audit_layout(actual,R/'conker');assert data['exact']and data['owner_count']==720 and data['different_owner_count']==0
 q=dict(reference_uses_frozen_before_C_and_original_target_ASM=True,declared_changed_functions=[FN],metadata_permuted_records=moved,predicted_ELF_sha256=sha(path),changed_bytes=sum(a!=b for a,b in zip(before,predicted)),exclusions=0,strict_predicted_ELF_equal=True,protected_data_audit=data,source_installed=target_packet.installed(),matching_credit=0,goal_status='active');(O/'private-image.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='metadata_permuted_records'}),flush=True);return q
if __name__=='__main__':main()
