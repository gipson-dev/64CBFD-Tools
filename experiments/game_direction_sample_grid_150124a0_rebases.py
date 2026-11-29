"""Actual GNU entry/data-seam links and unexpected-relocation controls."""
from pathlib import Path
from tools.experiments import game_direction_sample_grid_150124a0_packet as target_packet
import json,struct,subprocess,sys
root=target_packet.ROOT;out=target_packet.OUT;baseline=out/'baseline'
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools import pad_c_object as generic,pad_generated_object as generated
from tools.experiments.game_direction_sample_grid_150124a0_owner import assemble
from tools.tests.game_direction_sample_grid_150124a0_reference import SYMBOLS
SPECS={'func_150124A0':(0x150124a0,157)}

def headers(data):
    h=struct.unpack_from('>16sHHIIIIIHHHHHH',data);hs=[struct.unpack_from('>10I',data,h[6]+i*h[11])for i in range(h[12])];s=hs[h[13]];names=data[s[4]:s[4]+s[5]]
    return h,hs,names

def main():
    target_packet.prepare()
    work=out/'rebases';work.mkdir(exist_ok=True);routes={};links=0
    raw_owner=out/'qualified-owner.o'
    for fn in SPECS:
        entries=[]
        for label,path in[('original',out/'independent-original-target.o'),('raw',raw_owner),
                           ('generic',out/'proposed-generic.o'),('generated',out/'proposed-generated.o')]:
            blob,refs=payload(path,fn);obj=work/(fn+'-'+label+'.o');assemble(assembly(blob,refs,fn),obj);entries.append((label,obj,blob,refs))
        routes[fn]=entries
    data_bases=[0x80007ffc,0x80008000,0x8000fffc,0x80010000]
    for group,base in enumerate(data_bases):
        symbols=dict(SYMBOLS);symbols.update(D_800DCA30=base,D_800DCC10=base+480,D_8009F920=base+0x1000,D_80096570=base+0x2000)
        for fn,(original_entry,count)in SPECS.items():
            entry=original_entry+group*0x1000000;truth=None
            for label,obj,blob,refs in routes[fn]:
                ld=work/(fn+'-'+str(group)+'-'+label+'.ld');elf=ld.with_suffix('.elf')
                assignments='\n'.join(name+' = '+hex(value)+';'for name,value in symbols.items()if name!=fn)
                ld.write_text(assignments+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
                q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(ld),'-e',fn,str(obj),'-o',str(elf)],cwd=root,capture_output=True,text=True)
                assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
                address,text=sections(elf)['.text'];expected=b''.join(struct.pack('>I',w)for w in bound_blob(blob,refs,symbols))
                assert address==entry and text[:len(blob)]==expected and text[len(blob):]==bytes(len(text)-len(blob))
                if label=='original':truth=text[:count*4]
                elif label!='raw':assert text[:count*4]==truth
                links+=1
    q=dict(actual_GNU_links=links,entry_delta_groups=[hex(i*0x1000000)for i in range(4)],data_HI16_LO16_seams=[hex(n)for n in data_bases],
           original_generic_generated_bound_words_equal=True,raw_GNU_links_equal_independent_binding_prediction=True,
           guard_rows=18,insertions=1,end_alias_delta=480,original_and_raw_literal_equal=False,
           source_installed=False,matching_credit=0)
    (out/'rebases.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
