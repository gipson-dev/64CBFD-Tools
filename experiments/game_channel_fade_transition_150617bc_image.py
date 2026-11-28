"""Independent before-C plus original-ASM whole-ELF prediction, no exclusions."""
from pathlib import Path
from tools.experiments import game_channel_fade_transition_150617bc_packet as target_packet
import hashlib,json,re,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools import pad_generated_object as pg
sys.modules.setdefault('pad_generated_object',pg)
from tools import pad_c_object as pc
from tools.experiments.game_resource_record_query_150eb484_image import predict_metadata
compile_owner=target_packet.compile_owner
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_actor_transform_position_match import diagnostic_rows
from tools.check_game_data_layout import audit_layout
FN='func_150617BC';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,path):
 src=path.with_suffix('.s');src.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I',str(R/'conker/include'),'-o',str(path),str(src)],capture_output=True,text=True);assert q.returncode==0,q.stderr
def link(where,obj,label):
 text=(B/'conker/build/conker.ld').read_text();needle='build/src/game_83300.c.o';assert text.count(needle)==1;text=text.replace(needle,obj.relative_to(R/'conker').as_posix());script=where/(label+'.ld');script.write_text(text);elf=where/(label+'.elf');q=subprocess.run(['mips-linux-gnu-ld','-T',script.relative_to(R/'conker').as_posix(),*['-T'+n for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(R/'conker').as_posix()],cwd=R/'conker',capture_output=True,text=True);assert q.returncode==0,q.stderr;return elf
def main():
 target_packet.prepare()
 where=O/'image-qualification';where.mkdir(exist_ok=True);old,diag=compile_owner(R,where,(B/'conker/src/game_83300.c').read_text(),'reference-before');assert diagnostic_rows(diag)==diagnostic_rows((O/'before-qualified-diagnostics.txt').read_text())
 text=pc.emit_padded_assembly(old,B/'conker/retail_layout.us.txt','game_83300',word_patches_path=B/'conker/retail_word_patches.us.csv');oldobj=where/'reference-before.padded.o';assemble(text,oldobj);assert oldobj.read_bytes()==(B/'conker/build/src/game_83300.c.o').read_bytes()
 start=text.index('.globl '+FN+'\n');next_match=re.search(r'^\.globl func_[0-9A-F]+\n',text[start+1:],re.M);assert next_match;end=start+1+next_match.start();assert text[end:].startswith('.globl func_1506196C\n')
 full=(B/'conker/asm/nonmatchings/game_83300/func_150617BC.s').read_text();body=full.split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0];replacement='.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+body+'.size '+FN+',.-'+FN+'\n';reference_obj=where/'reference-after.o';assemble(text[:start]+replacement+text[end:],reference_obj)
 assert same_functions(oldobj,reference_obj,(FN,))==88 and normalized_pools(oldobj)==normalized_pools(reference_obj)
 reference=link(where,reference_obj,'reference');before=(B/'conker/build/conker.us.elf').read_bytes();wanted=bytearray(before);offset=elf_slot_offset(wanted,0x150617bc,432);wanted[offset:offset+432]=(R/'conker/conker.us.bin').read_bytes()[0x8ec6c:0x8ee1c]
 rows=[(pos,v)for pos,n,v,_ in symbol_rows(wanted)if n==FN];assert len(rows)==1;pos,v=rows[0];assert v[1:3]==(0x150617bc,12);struct.pack_into('>I',wanted,pos+8,432)
 prediction,moved=predict_metadata(bytes(wanted),reference.read_bytes());path=where/'predicted.elf';path.write_bytes(prediction);actual=link(where,O/'make-owner/src/game_83300.c.o','linked');assert actual.read_bytes()==prediction
 data=audit_layout(actual,R/'conker');assert data['exact']and data['owner_count']==720 and data['different_owner_count']==0
 q=dict(reference_uses_frozen_before_C_and_original_ASM_only=True,reference_target_is_middle_owner_function=True,metadata_permuted_records=moved,predicted_ELF_sha256=sha(path),changed_bytes=sum(a!=b for a,b in zip(before,prediction)),exclusions=0,protected_data_audit=data,strict_predicted_ELF_equal=True,neighbors=88,source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'private-image.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='metadata_permuted_records'}),flush=True);return q
if __name__=='__main__':main()
