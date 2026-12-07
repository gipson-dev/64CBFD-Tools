"""GNU relocation carries and normalized dispatched-access boundary identity."""
from tools.tests.game_framebuffer_effect_traversal_1515fda0_match_objects import *
from tools.tests.game_framebuffer_effect_traversal_1515fda0_match_guest import Machine,Case,streams
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

def main():
    assert not(O/'rebases-progress-v31.json').exists();entries=[]
    for label,path in(('original',O/'original-v30.o'),('raw',O/'selected-v23-owner.o'),('generic',O/'selected-v30-generic.o'),('generated',O/'selected-v30-generated.o')):
        blob,refs=payload(path,FN);entries.append((label,assemble(assembly(blob,refs,FN),'rebase-v31-'+label),blob,refs))
    routes=[]
    for index in range(4):
        entry=ENTRY+0x1000000*index
        symbols=dict(SYMBOLS)
        if index:
            for i,name in enumerate(('D_800DCF20','D_800DD190','D_800DD198','D_800C35EA','D_8008B0D8')):symbols[name]=0x81000000+i*0x1000000+index*0x10000+(0x7ffc,0x8000,0x8008,0xfffc,0x7ffc)[i]
            symbols['func_15181CC8']=0x11000000+index*0x1000000+0x7ffc;symbols['func_1517EF00']=0x12000000+index*0x1000000+0x8000
        bound={}
        for label,obj,blob,refs in entries:
            script=O/f'rebase-v31-{index}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text(''.join(n+' = '+hex(v)+';\n'for n,v in symbols.items())+'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True)
            (O/f'rebase-v31-{index}-{label}.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];prediction=tuple(bound_blob(blob,refs,symbols));expected=struct.pack('>'+str(len(prediction))+'I',*prediction)
            assert address==entry and text[:len(blob)]==expected and text[len(blob):]==bytes(len(text)-len(blob));bound[label]=prediction
        assert bound['original']==bound['generic']==bound['generated'];routes.append(dict(entry=hex(entry),symbols={k:hex(v)for k,v in symbols.items()},links=4))
    original,_=streams();d,refs=payload(O/'selected-v30-generated.o',FN);normal=tuple(bound_blob(d,refs,SYMBOLS));assert normal==original
    pairs=0
    for c in(Case(pattern=0),Case(flags=4,pattern=2),Case(flags=10,pause=1,pattern=2),Case(flags=8,mutation=6,pattern=2),Case(flags=8,mutation=7,pattern=2)):
        complete=Machine(original,c).run()
        for cut in range(complete.all_accesses+1):
            machines=[]
            for w in(original,normal):
                m=Machine(w,c,cut)
                try:m.run()
                except AccessBoundary:pass
                else:assert cut==complete.all_accesses
                machines.append(m)
            a,b=machines;assert(a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.trace,a.calls,a.current_pc,a.access_log)==(b.memory,b.r,b.f,b.hi,b.lo,b.fcsr,b.trace,b.calls,b.current_pc,b.access_log);pairs+=1
    result=dict(passed=True,actual_GNU_links=16,routes=routes,all_seven_symbol_bindings_rebased=True,HI16_LO16_signed_carry_routes=True,normalized_complete_code_and_relocations_equal_original=True,normalized_full_state_dispatched_access_cut_pairs=pairs,raw_fault_prefix_identity_claimed=False,source_installed=False,matching_credit=0)
    (O/'rebases-progress-v31.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(passed=True,actual_GNU_links=16,normalized_access_cut_pairs=pairs)),flush=True)

if __name__=='__main__':main()
