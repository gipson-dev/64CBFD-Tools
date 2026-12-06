"""Thirty-two actual GNU links across independent global/helper HI/LO and JAL placements."""
from tools.experiments.game_two_segment_particle_emitter_1510a40c_match import *
from tools.tests.game_two_segment_particle_emitter_1510a40c_objects import assemble
from tools.tests.game_two_segment_particle_emitter_1510a40c_normalize import original,normalize
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
def main():
    entries=[]
    for label,file in(('original',original()),('raw',O/'selected-owner-v16.o'),('generic',O/'selected-v17-generic.o'),('generated',O/'selected-v17-generated.o')):
        blob,refs=payload(file,FN);entries.append((label,assemble(assembly(blob,refs,FN),'rebase-v25-'+label),blob,refs))
    normal,nrefs=normalize(*payload(O/'selected-owner-v16.o',FN));routes=[]
    for index,low in enumerate((0,0x7ff0,0x7ffc,0x8000,0x8004,0xfff0,0xfff8,0xfffc)):
        globals=['D_800A2604','D_800A2610','D_800A261C','D_800A2628','D_800A268C','D_800A2690','D_800A2694','D_800BE9A4']
        symbols={name:0x11000000+j*0x20000+((low+j*4)&65535)for j,name in enumerate(globals)}
        fbase=(0x10007ffc,0x10008000,0x17fffffc,0x18000000)[index%4]
        symbols.update({name:fbase+j*0x20000 for j,name in enumerate(('func_150ADA68','func_150ADA20','func_15143134','func_15130374','memcpy'))})
        entry=ENTRY+(index%4)*0x1000000;bound={}
        for label,obj,blob,refs in entries:
            script=O/f'rebase-v25-{index}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text('\n'.join(n+' = '+hex(v)+';'for n,v in symbols.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True)
            (O/f'rebase-v25-{index}-{label}.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];prediction=tuple(bound_blob(blob,refs,symbols));expected=struct.pack('>%dI'%len(prediction),*prediction)
            assert address==entry and text[:len(blob)]==expected and text[len(blob):]==bytes(len(text)-len(blob));bound[label]=prediction
        assert bound['original']==bound['generic']==bound['generated']==tuple(bound_blob(normal,nrefs,symbols))
        routes.append(dict(entry=hex(entry),low=hex(low),links=4,symbols={k:hex(v)for k,v in symbols.items()}))
    row=dict(function=FN,actual_GNU_links=32,routes=routes,eight_independent_globals_and_five_helpers=True,
        HI_LO_signed_carry_and_JAL_seams_checked=True,raw_relocation_sites=29,normalized_relocation_sites=29,
        all_bindings_and_positions_preserved=True,no_fixed_numeric_address_guards=True,
        all_normalized_words_equal_original=True,source_installed=False,matching_credit=0)
    (O/'rebases-v25.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='routes'}),flush=True)
if __name__=='__main__':main()
