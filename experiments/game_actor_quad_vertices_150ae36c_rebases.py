from tools.experiments import game_actor_quad_vertices_150ae36c_packet as target_packet
"""Sixteen GNU links for the complete mixed owner and signed-LO data seams."""
import json,struct,subprocess
from tools.experiments import game_actor_quad_vertices_150ae36c_compile as m
from tools.experiments.game_actor_quad_vertices_150ae36c_owner import assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
O=m.O;C=m.C;R=m.R;ENTRY=0x150adaf0

def main():
    target_packet.prepare()
    root=O/'replay-rebases';root.mkdir(exist_ok=True);entries=[];function='rebase_mixed_owner'
    for label,path in [('original',O/'replay-independent-original-generated-owner.o'),('raw',O/'qualified-owner.o'),('generic',O/'replay-proposed-generic.o'),('generated',O/'replay-proposed-generated.o')]:
        data,functions,refs=m.parse_object(path);obj=root/(label+'.o');assemble(assembly(data,refs,function),obj);entries.append((label,obj,data,functions,refs))
    links=0;bases=(0x80007ffc,0x80008000,0x8000fffc,0x80010000)
    for group,base in enumerate(bases):
        entry=ENTRY+group*0x1000000;truth=None
        for label,obj,data,functions,refs in entries:
            def address(name):
                if name in functions:return entry+functions[name]['value']
                if name=='sinf':return 0x15047d60
                if name=='memcpy':return 0x10022ec0
                if name.startswith(('D_','jtbl_')):return(int(name.removesuffix('_game').rsplit('_',1)[1],16)+base-0x800dd1d8)&0xffffffff
                return int(name.rsplit('_',1)[1],16)
            syms={n:address(n)for rows in refs.values()for _,n in rows}
            script=root/(str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf');script.write_text('\n'.join(n+' = '+hex(v)+';'for n,v in syms.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',function,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            a,text=sections(elf)['.text'];expected=struct.pack('>'+str(len(data)//4)+'I',*m.bound_blob(data,refs,syms));assert a==entry and text[:len(data)]==expected and text[len(data):]==bytes(len(text)-len(data))
            if label=='original':truth=text
            elif label!='raw':assert text==truth
            links+=1
    q=dict(actual_GNU_links=links,all688_padded_owner_words_equal_independent_original_reference=True,raw_whole_text_GNU_links_equal_independent_prediction=True,handwritten_VM_exit_and_C_body_uniformly_rebased=True,entry_delta_groups=[hex(i*0x1000000)for i in range(4)],view_axis_HI16_LO16_seams=[hex(v)for v in bases],all_data_relative_offsets_preserved=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-rebases.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
