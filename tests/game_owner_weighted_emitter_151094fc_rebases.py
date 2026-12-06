from tools.experiments.game_owner_weighted_emitter_151094fc_match import *
from tools.tests.game_owner_weighted_emitter_151094fc_objects import assemble
from tools.tests.game_owner_weighted_emitter_151094fc_normalize import normalize,original,WEIGHT,TOTAL
from tools.tests.game_owner_weighted_emitter_151094fc_proof import alias
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
def main():
    entries=[]
    for label,file in(('original',original()),('raw',O/'selected-owner-v3.o'),('generic',O/'selected-v2-generic.o'),('generated',O/'selected-v2-generated.o')):
        blob,refs=payload(file,FN);entries.append((label,assemble(assembly(blob,refs,FN),'rebase-v2-'+label),blob,refs))
    normal,nrefs,_=normalize(*payload(O/'selected-owner-v3.o',FN));routes=[]
    for index,low in enumerate((0x7fe0,0x7ff0,0x7ff8,0x8000,0xffe8,0xfff0,0xfff8,0xfffc)):
        weight=0x10000000+index*0x100000+low;fbase=(0x10007ffc,0x10008000,0x17fffffc,0x18000000)[index%4]
        symbols={WEIGHT:weight,TOTAL:weight+24,'D_800A24B0':0x10408000+index*0x20000,'D_800A2520':0x10807ff8+index*0x20000,'D_800BE9A4':0x10c0fff0+index*0x20000,'D_80088C60':0x11007ffc+index*0x20000};symbols['D_80088C64']=symbols['D_80088C60']+4
        symbols.update({name:fbase+j*0x20000 for j,name in enumerate(('func_150ADA68','func_15143134','func_15145128'))});alias(symbols);entry=ENTRY+(index%4)*0x1000000;bound={}
        for label,obj,blob,refs in entries:
            script=O/f'rebase-v2-{index}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text('\n'.join(n+' = '+hex(v)+';'for n,v in symbols.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);(O/f'rebase-v2-{index}-{label}.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            addr,text=sections(elf)['.text'];prediction=tuple(bound_blob(blob,refs,symbols));expected=struct.pack('>%dI'%len(prediction),*prediction);assert addr==entry and text[:len(blob)]==expected and text[len(blob):]==bytes(len(text)-len(blob));bound[label]=prediction
        assert bound['original']==bound['generic']==bound['generated']==tuple(bound_blob(normal,nrefs,symbols));routes.append(dict(weight=hex(weight),total=hex(weight+24),entry=hex(entry),links=4,alias=True))
    report=dict(function=FN,actual_GNU_links=32,routes=routes,all_four_selected_HI_LO_and_JAL_seams=True,all_eight_total_alias_low_half_carries=True,three_independent_helpers_four_independent_global_groups_and_coupled_aliases=True,raw_relocations=26,normalized_relocations=24,no_fixed_numeric_address_guards=True,all_normalized_words_equal_original=True,source_installed=False,matching_credit=0)
    (O/'rebases-v2.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
