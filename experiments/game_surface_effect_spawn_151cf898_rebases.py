from tools.experiments import game_surface_effect_spawn_151cf898_packet as target_packet
"""Four actual GNU entry, helper and HI16/LO16 carry-group links per stream."""
import json,struct,subprocess
from tools.experiments import game_surface_effect_spawn_151cf898_compile as m
from tools.experiments import game_surface_effect_spawn_151cf898_normalization as n
from tools.experiments.game_surface_effect_spawn_151cf898_owner import assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
O=m.O;R=m.R
def main():
    target_packet.prepare()
    root=O/'replay-rebases';root.mkdir(exist_ok=True);entries=[];name='rebase_surface_spawn'
    for label,path in [('original',O/'replay-independent-original-target.o'),('raw',O/'qualified-owner.o'),('generic',O/'replay-proposed-generic.o'),('generated',O/'replay-proposed-generated.o')]:
        data,refs=m.payload(path,m.FN);obj=root/(label+'.o');assemble(assembly(data,refs,name),obj);entries.append((label,obj,data,refs))
    assert {kind for _,_,_,refs in entries for rows in refs.values()for kind,_ in rows}=={'R_MIPS_HI16','R_MIPS_LO16','R_MIPS_26'}
    links=0
    for group in range(4):
        entry=0x151CF898+group*0x1000000;truth=None
        for label,obj,data,refs in entries:
            syms={symbol:(m.symbol_table[symbol]+group*0x10100 if any(kind=='R_MIPS_26' and target==symbol for rows in refs.values() for kind,target in rows)else (0x80007FF0,0x80008010,0x8000FFF0,0x80010010)[group]+16*index)for index,symbol in enumerate(sorted({s for rr in refs.values()for _,s in rr}))}
            script=root/(str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf')
            script.write_text('\n'.join(k+' = '+hex(v)+';'for k,v in syms.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            p=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',name,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr
            address,text=sections(elf)['.text'];words=m.bound_blob(data,refs,syms);expected=struct.pack('>109I',*words);assert address==entry and text[:436]==expected and text[436:]==bytes(len(text)-436)
            if truth is None:truth=words
            elif label=='raw':assert words==truth
            else:assert words==truth
            links+=1
    receipt=dict(actual_GNU_links=links,groups=4,raw_direct_prediction_without_guards=True,both_padders_equal_original=True,relocations=len(entries[0][3]),HI16_LO16_relocations=sum(kind in ('R_MIPS_HI16','R_MIPS_LO16') for rows in entries[0][3].values() for kind,_ in rows),entry_and_data_relocation_placements=4,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-rebases.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True);return receipt
if __name__=='__main__':main()
