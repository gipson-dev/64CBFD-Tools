"""Strict original-ASM prediction retaining every original exported case alias."""
from pathlib import Path
from tools.experiments import game_preset_variant_classifier_1518fdc4_packet as target_packet
import hashlib,json,re,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments import game_preset_variant_classifier_1518fdc4_match as objects
from tools.experiments.game_resource_record_query_150eb484_image import predict_metadata,headers
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.check_game_data_layout import audit_layout
FN=objects.FN;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def link(where,obj,label):
 text=(B/'conker/build/conker.ld').read_text();old='build/src/game/generated_1BA1D0.c.o';assert text.count(old)==1;text=text.replace(old,obj.relative_to(R/'conker').as_posix());script=where/(label+'.ld');script.write_text(text);elf=where/(label+'.elf')
 p=subprocess.run(['mips-linux-gnu-ld','-T',script.relative_to(R/'conker').as_posix(),*['-T'+n for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(R/'conker').as_posix()],cwd=R/'conker',capture_output=True,text=True);assert p.returncode==0,p.stderr;return elf
def main():
 target_packet.prepare()
 where=O/'image-qualification';where.mkdir(exist_ok=True);old,diag=objects.compile_owner(R,where,(B/'conker/src/game/generated_1BA1D0.c').read_text(),'reference-before')
 assert objects.diagnostics(diag)==objects.diagnostics((O/'screen-before-diagnostics.txt').read_text())
 emitted=objects.pg.emit_padded_assembly(old,B/'conker/asm/1BA1D0.s',filename=objects.OWNER,rodata_symbol='jtbl_800A7DC0',word_patches_path=B/'conker/retail_word_patches.us.csv')
 oldobj=where/'reference-before.padded.o';objects.assemble(emitted,oldobj);assert oldobj.read_bytes()==(B/'conker/build/src/game/generated_1BA1D0.c.o').read_bytes()
 start=emitted.index('.globl '+FN+'\n');end=emitted.index('.globl func_1519003C\n',start);chunk=emitted[start:end]
 assert sum(int(n,0)for n in re.findall(r'\.space\s+(0x[0-9A-F]+|\d+),\s*0',chunk))==620
 body=(B/'conker/asm/1BA1D0.s').read_text().split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0]
 # Expand only the inspected jlabel macro. Including macro.inc here would
 # introduce unrelated K0BASE/K1BASE/K2BASE absolute symbols into the image.
 body=re.sub(r'^\s*jlabel\s+(\S+)\s*$',lambda m:'.globl '+m[1]+'\n'+m[1]+':',body,flags=re.M)
 aftertext=emitted[:start]+'.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+body+'.size '+FN+',.-'+FN+'\n'+emitted[end:]
 reference_obj=where/'reference-after.o';objects.assemble(aftertext,reference_obj);reference=link(where,reference_obj,'reference')
 before=(B/'conker/build/conker.us.elf').read_bytes();wanted=bytearray(before);content=(R/'conker/conker.us.bin').read_bytes()[0x1bd274:0x1bd4ec]
 offset=elf_slot_offset(before,objects.ENTRY,632);wanted[offset:offset+632]=content
 rows=[(pos,v)for pos,n,v,_ in symbol_rows(before)if n==FN];assert len(rows)==1;pos,v=rows[0];assert v[1:3]==(objects.ENTRY,12);struct.pack_into('>I',wanted,pos+8,632)
 predicted,moved=predict_metadata(bytes(wanted),reference.read_bytes());anchor_cycle=[];path=where/'predicted.elf';path.write_bytes(predicted)
 actual=link(where,O/'make-owner/src/game/generated_1BA1D0.c.o','actual-selected')
 if actual.read_bytes()!=predicted:
  h=headers(predicted);diff={n:sum(a!=b for a,b in zip(predicted[q[4]:q[4]+q[5]],actual.read_bytes()[q[4]:q[4]+q[5]]))for n,q in h.items()if q[1]!=8 and predicted[q[4]:q[4]+q[5]]!=actual.read_bytes()[q[4]:q[4]+q[5]]};(O/'image-diagnostic.json').write_text(json.dumps(diff,indent=2)+'\n')
 assert actual.read_bytes()==predicted
 data=audit_layout(actual,R/'conker');assert data['exact']and data['owner_count']==720 and data['different_owner_count']==0
 q=dict(reference_uses_frozen_before_C_generated_padder_and_original_target_ASM=True,original_case_alias_namespace_preserved=True,declared_changed_functions=[FN],metadata_permuted_records=moved,independently_predicted_anchor_symbol_cycle=anchor_cycle,predicted_ELF_sha256=sha(path),changed_bytes=sum(a!=b for a,b in zip(before,predicted)),exclusions=0,
  strict_predicted_ELF_equal=True,protected_data_audit=data,compiler_table_padding_does_not_overwrite_adjacent_coefficient=True,source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'private-image.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
