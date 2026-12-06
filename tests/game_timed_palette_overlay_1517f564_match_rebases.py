"""GNU relocation links exercise both calls and every guarded address binding."""
from tools.experiments.game_timed_palette_overlay_1517f564_match import *
from tools.tests.game_timed_palette_overlay_1517f564_match_helpers import assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections

def main():
    assert not(O/'rebases-v15.json').exists();entries=[]
    for label,file in(('original',O/'original-qualified-v8.o'),('raw',O/'selected-v8-owner.o'),('generic',O/'selected-v10-generic.o'),('generated',O/'selected-v10-generated.o')):
        blob,refs=payload(file,FN);entries.append((label,assemble(assembly(blob,refs,FN),'rebase-v15-'+label),blob,refs))
    globals=('D_800DDE08','D_800DDD8B','D_800DDD8C','D_800DDD89','D_800DDD8A','D_8008D010');routes=[]
    for index,low in enumerate((0,0x7ff0,0x7ffc,0x8000,0x8004,0xfff0,0xfffc,0x8000)):
        entry=0x1517f564+(index%4)*0x1000000
        symbols={name:0x21000000+j*0x1000000+(index%2)*0x20000+low for j,name in enumerate(globals)}
        symbols.update(func_15048A40=0x13000000+index*0x4000,func_1517F08C=0x1a000000+index*0x4000);bound={}
        for label,obj,blob,refs in entries:
            script=O/f'rebase-v15-{index}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text('\n'.join(n+' = '+hex(value)+';'for n,value in symbols.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            command=['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)]
            q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/f'rebase-v15-{index}-{label}.log').write_text(q.stdout+q.stderr)
            assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];prediction=tuple(bound_blob(blob,refs,symbols));expected=struct.pack('>%dI'%len(prediction),*prediction)
            assert address==entry and text[:len(blob)]==expected and text[len(blob):]==bytes(len(text)-len(blob)),(index,label)
            bound[label]=prediction
        assert bound['original']==bound['generic']==bound['generated'];routes.append(dict(entry=hex(entry),low=hex(low),links=4,symbols={n:hex(v)for n,v in symbols.items()}))
    row=dict(passed=True,actual_GNU_links=32,routes=routes,six_globals_HI_LO_carry_seams=True,both_callee_JALs_rebased=True,all_normalized_words_equal_original=True,no_numeric_address_guard=True,source_installed=False,matching_credit=0)
    (O/'rebases-v15.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='routes'}),flush=True)
if __name__=='__main__':main()
