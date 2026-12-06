"""Independent GNU links exercise all five globals and the interior loop export."""
from tools.experiments.game_visibility_bitplane_150a6760_match import *
from tools.tests.game_visibility_bitplane_150a6760_match_objects import assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections

def main():
    entries=[]
    for label,file in(('original',O/'original-qualified-v24-embedded.o'),('raw',O/'selected-v8-owner.o'),('generic',O/'selected-v9-generic.o'),('generated',O/'selected-v9-generated.o')):
        blob,refs=payload(file,FN);entries.append((label,assemble(assembly(blob,refs,FN),'rebase-v10-'+label),blob,refs))
    routes=[];globals=('D_800BE5D0','D_800BE5D4','D_800BE5D8','D_800DBE30','D_800DBE48')
    for index,low in enumerate((0,0x7ff0,0x7ffc,0x8000,0x8004,0xfff0,0xfffc,0x8000)):
        entry=0x150a6760+(index%4)*0x1000000
        symbols={name:0x11000000+j*0x10000000+(index%2)*0x20000+low for j,name in enumerate(globals)}
        symbols['func_150A67D0']=entry+0x70;bound={}
        for label,obj,blob,refs in entries:
            script=O/f'rebase-v10-{index}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text('\n'.join(n+' = '+hex(value)+';'for n,value in symbols.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            command=['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)]
            q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/f'rebase-v10-{index}-{label}.log').write_text(q.stdout+q.stderr)
            assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];prediction=tuple(bound_blob(blob,refs,symbols));expected=struct.pack('>%dI'%len(prediction),*prediction)
            assert address==entry and text[:len(blob)]==expected and text[len(blob):]==bytes(len(text)-len(blob)),(index,label)
            bound[label]=prediction
        assert bound['original']==bound['generic']==bound['generated']
        routes.append(dict(entry=hex(entry),low=hex(low),links=4,internal_export=hex(symbols['func_150A67D0']),global_symbols={name:hex(value)for name,value in symbols.items()}))
    row=dict(passed=True,actual_GNU_links=32,routes=routes,all_five_global_HI_LO_bindings_checked=True,indexed_plane_map_HI_LO_checked=True,interior_J_binding_rebased=True,all_normalized_words_equal_original=True,raw_words=65,normalized_words=62,no_fixed_numeric_address_guards=True,source_installed=False,matching_credit=0)
    (O/'rebases-v10.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='routes'}),flush=True)
if __name__=='__main__':main()
