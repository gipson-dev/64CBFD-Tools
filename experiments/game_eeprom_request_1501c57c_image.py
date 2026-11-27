"""Independent full image from frozen before-C and the complete original last routine."""
from pathlib import Path
from tools.experiments import game_eeprom_request_1501c57c_packet as target_packet
import hashlib,json,re,struct,subprocess,sys
from tools import pad_generated_object as pg
sys.modules.setdefault('pad_generated_object',pg)
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import restore_labels
from tools.experiments.game_resource_record_query_150eb484_image import predict_metadata
compile_owner=target_packet.compile_owner
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_actor_transform_position_match import diagnostic_rows
from tools.check_game_data_layout import audit_layout
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';FN='func_1501C57C';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,path):
 src=path.with_suffix('.s');src.write_text(text);p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I',str(R/'conker/include'),'-o',str(path),str(src)],capture_output=True,text=True);assert p.returncode==0,p.stderr
def link(where,obj,label):
 text=(B/'conker/build/conker.ld').read_text();needle='build/src/game/generated_48FD0.c.o';assert text.count(needle)==1;text=text.replace(needle,obj.relative_to(R/'conker').as_posix());script=where/(label+'.ld');script.write_text(text);elf=where/(label+'.elf');p=subprocess.run(['mips-linux-gnu-ld','-T',script.relative_to(R/'conker').as_posix(),*['-T'+n for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(R/'conker').as_posix()],cwd=R/'conker',capture_output=True,text=True);assert p.returncode==0,p.stderr;return elf
def main():
 target_packet.prepare()
 where=O/'image-qualification';where.mkdir(exist_ok=True);old,diag=compile_owner(R,where,(B/'conker/src/game/generated_48FD0.c').read_text(),'reference-before');assert diagnostic_rows(diag)=={}
 text=restore_labels(pc.emit_padded_assembly(old,B/'conker/retail_layout.us.txt','generated_48FD0',word_patches_path=B/'conker/retail_word_patches.us.csv'),B/'conker/asm/48FD0.s');oldobj=where/'reference-before.padded.o';assemble(text,oldobj);assert oldobj.read_bytes()==(B/'conker/build/src/game/generated_48FD0.c.o').read_bytes()
 start=text.index('.globl '+FN+'\n');assert not re.search(r'\.globl func_',text[start+len('.globl '+FN+'\n'):])
 full=(B/'conker/asm/48FD0.s').read_text();body=full.split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0];body=re.sub(r'^([ \t]*)jlabel[ \t]+([^ \t\r\n]+)[ \t]*$',r'\1.globl \2\n\1\2:',body,flags=re.M)
 replacement='.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+body+'.size '+FN+',.-'+FN+'\n.space 12,0\n';reference_obj=where/'reference-after.o';assemble(text[:start]+replacement,reference_obj);assert same_functions(oldobj,reference_obj,(FN,))==7 and normalized_pools(oldobj)==normalized_pools(reference_obj)
 reference=link(where,reference_obj,'reference');before=(B/'conker/build/conker.us.elf').read_bytes();wanted=bytearray(before);offset=elf_slot_offset(wanted,0x1501c57c,436);wanted[offset:offset+436]=(R/'conker/conker.us.bin').read_bytes()[0x49a2c:0x49be0];rows=[(pos,value)for pos,name,value,_ in symbol_rows(wanted)if name==FN];assert len(rows)==1;pos,value=rows[0];assert value[1:3]==(0x1501c57c,12);struct.pack_into('>I',wanted,pos+8,424)
 prediction,moved=predict_metadata(bytes(wanted),reference.read_bytes());path=where/'predicted.elf';path.write_bytes(prediction);actual=link(where,O/'make-owner/src/game/generated_48FD0.c.o','linked');assert actual.read_bytes()==prediction
 q=dict(reference_uses_frozen_before_C_and_original_ASM_only=True,metadata_permuted_records=moved,predicted_ELF_sha256=sha(path),changed_bytes=sum(a!=b for a,b in zip(before,prediction)),exclusions=0,protected_data_audit=audit_layout(actual,R/'conker'),strict_predicted_ELF_equal=True,neighbors=7,both_retained_jump_tables_unchanged=True,source_installed=target_packet.installed(),matching_credit=0);(O/'private-image.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='metadata_permuted_records'}),flush=True);return q
if __name__=='__main__':main()
