"""Original GNU assembler/link oracle and selected complete-owner body."""
from pathlib import Path
from tools.experiments import game_resource_slot_initializer_1500ac14_packet as target_packet
import hashlib,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';FN='func_1500AC14';ENTRY=0x1500ac14;ROM=0x380c4;SIZE=368
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
SYMS={n:int(n.rsplit('_',1)[1],16)for n in('D_800DDA90','D_800BE4A0','D_800BE478','D_800DDB80','D_80095CE0','func_1502B020')}
def bound(path,symbols=None):
 raw,refs=payload(path,FN);return bound_blob(raw,refs,SYMS if symbols is None else symbols)
def original():
 source=(B/'conker/asm/nonmatchings/game_36680/func_1500AC14.s').read_text();body=source.split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0]
 asm='.set noreorder\n.set noat\n.text\n.align 2\n.globl '+FN+'\n.type '+FN+', @function\n'+FN+':\n'+body+'\n.size '+FN+', .-'+FN+'\n';(O/'original-function.s').write_text(asm)
 obj=O/'original-function.o';q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-o',str(obj),str(O/'original-function.s')],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 assert struct.pack('>92I',*bound(obj))==(O/'original-function.bin').read_bytes()
 script='SECTIONS { .text 0x1500AC14 : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) *(.comment) } }\n';(O/'original-function.ld').write_text(script)
 linked=O/'original-linked.elf';args=['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(O/'original-function.ld'),'-e',FN,*['--defsym='+n+'='+hex(v)for n,v in SYMS.items()],str(obj),'-o',str(linked)]
 q=subprocess.run(args,cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 text=sections(linked)['.text'];assert text[0]==ENTRY and text[1]==(O/'original-function.bin').read_bytes()
 row=dict(words=92,original_GNU_assembly_and_link_equal_ROM=True,raw_sha256=hashlib.sha256(payload(obj,FN)[0]).hexdigest(),binding_positions=len(payload(obj,FN)[1]),linked_sha256=hashlib.sha256(linked.read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'original-link.json').write_text(json.dumps(row,indent=2)+'\n');return list(struct.unpack('>92I',text[1]))
if __name__=='__main__':print(json.dumps(original()),flush=True)
