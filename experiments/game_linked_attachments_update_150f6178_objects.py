"""Original GNU object/link and actual raw bindings for the selected source."""
from pathlib import Path
from tools.experiments import game_linked_attachments_update_150f6178_packet as target_packet
import hashlib,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';FN='func_150F6178';ENTRY=0x150f6178
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests import game_linked_attachments_update_150f6178_reference as guest_screen
SYMS=dict(func_15145EA4=0x15145ea4,D_800A1B18=0x800a1b18,D_800A1B24=0x800a1b24)
def bound(path,symbols=None):return bound_blob(*payload(path,FN),SYMS if symbols is None else symbols)
def original():
 target_packet.prepare()
 retail=guest_screen.original();ld=O/'original-function.ld';ld.write_text('SECTIONS { .text 0x150F6178 : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) *(.comment) } }\n');elf=O/'original-linked.elf'
 q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(ld),'-e',FN,*['--defsym='+n+'='+hex(v)for n,v in SYMS.items()],str(O/'original-function.o'),'-o',str(elf)],capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 address,text=sections(elf)['.text'];assert address==ENTRY and text[:420]==(O/'original-function.bin').read_bytes()and text[420:]==bytes(len(text)-420)
 raw,refs=payload(O/'selected-owner.o',FN);q=dict(original_GNU_assembly_and_link_equal_ROM=True,raw_words=102,retail_words=105,frame=104,original_GNU_text_zero_tail_words=(len(text)-420)//4,retail_slot_zero_tail_words=0,binding_positions=len(refs),raw_target_sha256=hashlib.sha256(raw).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 assert len(raw)==408 and len(refs)==5;(O/'original-link.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return retail
if __name__=='__main__':original()
