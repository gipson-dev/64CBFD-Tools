from tools.experiments import game_record_actor_spawn_150130b4_packet as target_packet
"""Sixteen independent GNU links, entry rebases and HI/LO seams including the pool."""
import json,struct,subprocess
from tools.experiments import game_record_actor_spawn_150130b4_compile as m
from tools.experiments.game_record_actor_spawn_150130b4_owner import assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
O=m.O;R=m.R;FN=m.FN;ENTRY=0x150130b4;JT='jtbl_800965E4_game'

def main():
    target_packet.prepare()
    work=O/'replay-rebases';work.mkdir(exist_ok=True);entries=[]
    rawpool=m.normalized_pools(O/'qualified-owner.o')['.rodata'][1]
    for label,path in [('original',O/'replay-independent-original-target.o'),('raw',O/'qualified-owner.o'),('generic',O/'replay-proposed-generic.o'),('generated',O/'replay-proposed-generated.o')]:
        data,refs=m.payload(path,FN);targets=[value+(0 if label=='raw'else 4)for off,name,value in rawpool]
        obj=work/(label+'.o');text=assembly(data,refs,FN)+'\n.section .case_table,"a",@progbits\n'+''.join('.word '+FN+'+'+str(v)+'\n'for v in targets);assemble(text,obj);entries.append((label,obj,data,refs,targets))
    names={n for _,_,_,refs,_ in entries for rows in refs.values()for _,n in rows};bases=(0x80007ffc,0x80008000,0x8000fffc,0x80010000);links=0
    for group,base in enumerate(bases):
        def value(n):
            if n=='.rodata':return(base+0x10)&0xffffffff
            if n.startswith('D_')or n==JT:return(int(n.removesuffix('_game').rsplit('_',1)[1],16)+base-0x800965d4)&0xffffffff
            return 0x10022ec0 if n=='memcpy'else int(n.rsplit('_',1)[1],16)
        syms={n:value(n)for n in names};entry=ENTRY+group*0x1000000;truth=None
        for label,obj,data,refs,targets in entries:
            ld=work/(str(group)+'-'+label+'.ld');elf=ld.with_suffix('.elf')
            ld.write_text('\n'.join(n+' = '+hex(v)+';'for n,v in syms.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } .case_table '+hex(base+0x10)+' : SUBALIGN(4) { *(.case_table) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(ld),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            sec=sections(elf);address,text=sec['.text'];expected=struct.pack('>'+str(len(data)//4)+'I',*m.bound_blob(data,refs,syms));assert address==entry and text[:len(data)]==expected and text[len(data):]==bytes(len(text)-len(data))
            table=sec['.case_table'];assert table==(base+0x10,b''.join(struct.pack('>I',entry+v)for v in targets))
            if label=='original':truth=(text[:len(data)],table)
            elif label!='raw':assert(text[:len(data)],table)==truth
            links+=1
    q=dict(actual_GNU_links=links,entry_delta_groups=[hex(i*0x1000000)for i in range(4)],data_HI16_LO16_seams=[hex(n)for n in bases],original_generic_generated_bound_words_and19_table_entries_equal=True,raw_GNU_code_and_pool_equal_independent_binding_prediction=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-rebases.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
