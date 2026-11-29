"""Independent GNU original assembly/link and selected raw owner payload."""
from pathlib import Path
from tools.experiments import game_state_command_update_150f5a54_packet as target_packet
import hashlib,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';FN='func_150F5A54';ENTRY=0x150f5a54;SYMS={}
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
def bound(path,symbols=None):return bound_blob(*payload(path,FN),{}if symbols is None else symbols)
def original():
 target_packet.prepare()
 text=(B/'conker/asm/1228D0.s').read_text().split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0]
 src=O/'original-function.s';src.write_text('.set noreorder\n.set noat\n.text\n.align 2\n.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+text+'\n.size '+FN+',.-'+FN+'\n')
 obj=O/'original-function.o';q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 raw,refs=payload(obj,FN);assert not refs and raw==(O/'original-function.bin').read_bytes()and len(raw)==436
 ld=O/'original-function.ld';ld.write_text('SECTIONS { .text 0x150F5A54 : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) *(.comment) } }\n');elf=O/'original-linked.elf'
 q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(ld),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 address,text=sections(elf)['.text'];assert address==ENTRY and text[:436]==raw and text[436:]==bytes(len(text)-436)
 selected,refs=payload(O/'selected-owner.o',FN);assert len(selected)==436 and not refs
 q=dict(original_GNU_assembly_and_link_equal_ROM=True,raw_words=109,retail_words=109,frame=24,original_GNU_text_zero_tail_words=(len(text)-436)//4,retail_slot_zero_tail_words=0,binding_positions=0,raw_target_sha256=hashlib.sha256(selected).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'original-link.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return list(struct.unpack('>109I',raw))
if __name__=='__main__':original()
