"""Both tick HI/LO pairs at signed-carry seams through independent GNU links."""
from tools.experiments.game_record_mode_registry_1511f990_match import *
from tools.tests.game_record_mode_registry_1511f990_objects import assemble
from tools.tests.game_record_mode_registry_1511f990_normalize import original,normalize
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections

def main():
    entries=[]
    for label,file in(('original',original()),('raw',O/'selected-owner-v70.o'),('generic',O/'selected-v73-generic.o'),('generated',O/'selected-v73-generated.o')):
        b,r=payload(file,FN);assert sum(map(len,r.values()))==(14 if label=='raw' else 12);entries.append((label,assemble(assembly(b,r,FN),'rebase-v74-'+label),b,r))
    normal,nrefs=normalize(*payload(O/'selected-owner-v70.o',FN));routes=[]
    for index,low in enumerate((0,0x7ff0,0x7ffc,0x8000,0x8004,0xfff0,0xfffc,0x8000)):
        symbols={name:(0x11000000+0x10000000*j)+(index%2)*0x20000+low for j,name in enumerate(('D_800DBFC0','D_800DBFC8','D_800CC5EC'))};entry=ENTRY+(index%4)*0x1000000;bound={}
        for label,obj,blob,refs in entries:
            script=O/f'rebase-v74-{index}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists();script.write_text('\n'.join(n+' = '+hex(v)+';'for n,v in symbols.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);(O/f'rebase-v74-{index}-{label}.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];prediction=tuple(bound_blob(blob,refs,symbols));expected=struct.pack('>%dI'%len(prediction),*prediction);assert address==entry and text[:len(blob)]==expected and text[len(blob):]==bytes(len(text)-len(blob));bound[label]=prediction
        assert bound['original']==bound['generic']==bound['generated']==tuple(bound_blob(normal,nrefs,symbols));routes.append(dict(entry=hex(entry),low=hex(low),links=4,symbols={k:hex(v)for k,v in symbols.items()}))
    row=dict(function=FN,actual_GNU_links=32,routes=routes,all_counter_table_and_scene_pointer_bindings_and_signed_carry_checked=True,no_JAL_sites_in_leaf=True,raw_relocation_sites=14,normalized_relocation_sites=12,all_original_binding_instances_reproduced=True,no_fixed_numeric_address_guards=True,all_normalized_words_equal_original=True,source_installed=False,matching_credit=0)
    (O/'rebases-v74.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='routes'}),flush=True)
if __name__=='__main__':main()
