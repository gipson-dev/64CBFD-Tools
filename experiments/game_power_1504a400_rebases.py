from tools.experiments import game_power_1504a400_packet as target_packet
"""Independent GNU R_MIPS_26 links for raw C, original and both padders."""
import json,struct,subprocess
from tools.experiments import game_power_1504a400_compile as m
from tools.experiments.game_power_1504a400_owner import assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
O=m.O;R=m.R;ENTRY=0x1504a400
def main():
    target_packet.prepare()
    root=O/'replay-rebases';root.mkdir(exist_ok=True);entries=[];name='rebase_power'
    for label,path in [('original',O/'replay-independent-original-generated-owner.o'),('raw',O/'qualified-owner.o'),('generic',O/'replay-proposed-generic.o'),('generated',O/'replay-proposed-generated.o')]:
        data,functions,refs=m.parse_object(path);obj=root/(label+'.o');assemble(assembly(data,refs,name),obj);entries.append((label,obj,data,refs))
    links=0
    for group in range(4):
        entry=ENTRY+group*0x1000000;truth=None
        for label,obj,data,refs in entries:
            syms={n:int(n.rsplit('_',1)[1],16)+group*0x10100 for rows in refs.values()for _,n in rows}
            assert set(syms)=={'func_1504A620','func_1504A2B0'}
            script=root/(str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf')
            script.write_text('\n'.join(n+' = '+hex(v)+';'for n,v in syms.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',name,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            a,text=sections(elf)['.text'];expected=struct.pack('>'+str(len(data)//4)+'I',*m.bound_blob(data,refs,syms));assert a==entry and text[:len(data)]==expected and text[len(data):]==bytes(len(text)-len(data))
            if truth is None:truth=text
            else:assert text==truth
            links+=1
    q=dict(actual_GNU_links=links,all120_slot_words_equal_independent_original=True,entry_rebase_groups=4,independent_helper_target_rebase_groups=4,raw_and_both_padders_equal=True,HI16_LO16_relocations_present=False,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-rebases.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
