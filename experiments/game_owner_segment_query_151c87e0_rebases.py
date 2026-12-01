from tools.experiments import game_owner_segment_query_151c87e0_packet as target_packet
"""Sixteen independent GNU links, with expected-word normalization under rebasing."""
import json,struct,subprocess
from tools.experiments import game_owner_segment_query_151c87e0_compile as m
from tools.experiments.game_owner_segment_query_151c87e0_normalization import derive
from tools.experiments.game_owner_segment_query_151c87e0_owner import assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections

def main():
    target_packet.prepare()
    root=m.O/'replay-rebases';root.mkdir(exist_ok=True);streams=[];name='rebase_segment_query'
    for label,path in (('original',m.O/'independent-original-target.o'),('raw',m.O/'qualified-owner.o'),('generic',m.O/'proposed-generic.o'),('generated',m.O/'proposed-generated.o')):
        data,refs=m.payload(path,m.FN)
        if label=='raw':data,refs=derive(data,refs)
        obj=root/(label+'.o');assemble(assembly(data,refs,name),obj);streams.append((label,obj,data,refs))
    assert {kind for _,_,_,refs in streams for rows in refs.values() for kind,_ in rows}=={'R_MIPS_HI16','R_MIPS_LO16','R_MIPS_26'}
    links=0
    for group in range(4):
        entry=0x151C87E0+group*0x1000000;truth=None
        for label,obj,data,refs in streams:
            names=sorted({n for rows in refs.values() for _,n in rows})
            syms={n:m.symbol_table[n]+group*0x10100 if any(k=='R_MIPS_26' and s==n for rows in refs.values() for k,s in rows) else (0x80007FF0,0x80008010,0x8000FFF0,0x80010010)[group]+16*i for i,n in enumerate(names)}
            script=root/(str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf')
            script.write_text('\n'.join(n+' = '+hex(v)+';' for n,v in syms.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',name,str(obj),'-o',str(elf)],cwd=m.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];words=m.bound_blob(data,refs,syms)
            assert address==entry and text[:444]==struct.pack('>111I',*words) and text[444:]==bytes(len(text)-444)
            if truth is None:truth=words
            else:assert words==truth
            links+=1
    q=dict(actual_GNU_links=links,code_and_data_placement_groups=4,checked_raw_normalization=True,
        both_padders_and_independent_original_equal=True,relocation_sites=len(streams[0][3]),
        HI16_LO16_relocations=sum(k in ('R_MIPS_HI16','R_MIPS_LO16') for rows in streams[0][3].values() for k,_ in rows),
        source_installed=target_packet.installed(),matching_credit=0)
    (m.O/'replay-rebases.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
