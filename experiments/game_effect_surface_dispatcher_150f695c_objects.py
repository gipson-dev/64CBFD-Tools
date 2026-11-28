"""Independent original GNU assembly/link and actual raw candidate bindings."""
from pathlib import Path
from tools.experiments import game_effect_surface_dispatcher_150f695c_packet as target_packet
import hashlib,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';FN='func_150F695C';ENTRY=0x150f695c
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
SYMS={n:int(n.rsplit('_',1)[1],16)for n in('func_15137F30','func_150ADA68','func_1504715C','func_151D9014','D_800A1B74','D_800A1B78','D_800A1B7C')}
def bound(path,symbols=None):
 raw,refs=payload(path,FN);return bound_blob(raw,refs,SYMS if symbols is None else symbols)
def original():
 source=(B/'conker/asm/1228D0.s').read_text();body=source.split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0]
 text='.set noreorder\n.set noat\n.text\n.align 2\n.globl '+FN+'\n.type '+FN+', @function\n'+FN+':\n'+body+'\n.size '+FN+', .-'+FN+'\n';(O/'original-function.s').write_text(text);obj=O/'original-function.o'
 p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-o',str(obj),str(O/'original-function.s')],cwd=R,capture_output=True,text=True);assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr
 assert struct.pack('>103I',*bound(obj))==(O/'original-function.bin').read_bytes()
 ld=O/'original-function.ld';ld.write_text('SECTIONS { .text 0x150F695C : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) *(.comment) } }\n');elf=O/'original-linked.elf'
 p=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(ld),'-e',FN,*['--defsym='+n+'='+hex(v)for n,v in SYMS.items()],str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr
 address,text=sections(elf)['.text'];assert address==ENTRY and text[:412]==(O/'original-function.bin').read_bytes()and text[412:]==bytes(len(text)-412)
 raw,refs=payload(O/'selected-owner.o',FN);retail=bound(obj);candidate=bound(O/'selected-owner.o');assert len(candidate)==103;different=[i for i,(a,b)in enumerate(zip(retail,candidate))if a!=b];assert len(different)==12
 q=dict(original_GNU_assembly_and_link_equal_ROM=True,body_words=103,original_GNU_text_zero_tail_words=(len(text)-412)//4,retail_slot_zero_tail_words=2,frame=176,different_positions=different,all_differences_in_boolean_regions=all(31<=i<=72 for i in different),raw_target_sha256=hashlib.sha256(raw).hexdigest(),binding_positions=len(refs),source_installed=target_packet.installed(),matching_credit=0)
 assert q['all_differences_in_boolean_regions'];(O/'original-link.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return retail
if __name__=='__main__':original()
