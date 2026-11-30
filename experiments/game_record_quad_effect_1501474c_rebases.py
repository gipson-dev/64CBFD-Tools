"""Sixteen real GNU links for all target bindings, entries and signed-LO seams."""
from tools.experiments import game_record_quad_effect_1501474c_packet as target_packet
import json,struct,subprocess
from tools.experiments import game_record_quad_effect_1501474c_compile as m
from tools.experiments.game_record_quad_effect_1501474c_owner import assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
O=m.O;R=m.R;FN=m.FN;ENTRY=0x1501474c
def main():
    target_packet.prepare()
    work=O/'replay-rebases';work.mkdir(exist_ok=True);entries=[]
    for label,path in [('original',O/'replay-independent-original-target.o'),('raw',O/'qualified-owner.o'),('generic',O/'replay-proposed-generic.o'),('generated',O/'replay-proposed-generated.o')]:
        data,refs=m.payload(path,FN);obj=work/(label+'.o');assemble(assembly(data,refs,FN),obj);entries.append((label,obj,data,refs))
    names={n for _,_,_,refs in entries for rows in refs.values()for _,n in rows};bases=(0x80007ffc,0x80008000,0x8000fffc,0x80010000);links=0
    for group,base in enumerate(bases):
        syms={n:(int(n[2:],16)+base-0x80096690)&0xffffffff if n.startswith('D_')else {'memcpy':0x10022ec0,'sinf':0x15047d60,'cosf':0x15047c00}[n]if n in('memcpy','sinf','cosf')else int(n.rsplit('_',1)[1],16)for n in names}
        assert syms['D_80096694']==syms['D_80096690']+4
        entry=ENTRY+group*0x1000000;truth=None
        for label,obj,data,refs in entries:
            ld=work/(str(group)+'-'+label+'.ld');elf=ld.with_suffix('.elf')
            ld.write_text('\n'.join(n+' = '+hex(v)+';'for n,v in syms.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(ld),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];expected=struct.pack('>261I',*m.bound_blob(data,refs,syms));assert address==entry and text[:1044]==expected and text[1044:]==bytes(len(text)-1044)
            if label=='original':truth=text[:1044]
            elif label!='raw':assert text[:1044]==truth
            links+=1
    q=dict(actual_GNU_links=links,entry_delta_groups=[hex(i*0x1000000)for i in range(4)],data_HI16_LO16_seams=[hex(n)for n in bases],original_generic_generated_bound_words_equal=True,raw_GNU_links_equal_independent_binding_prediction=True,adjacent_scale_word_offsets_preserved=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-rebases.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
