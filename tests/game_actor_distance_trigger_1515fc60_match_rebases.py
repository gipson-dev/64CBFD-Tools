"""Independent GNU symbol rebases and identical dispatched-access cut states."""
from tools.tests.game_actor_distance_trigger_1515fc60_match_objects import *
from tools.tests.game_actor_distance_trigger_1515fc60_match_guest import Machine,Case,ENTRY
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

def main():
    assert not(O/'fc60-rebases-v26.json').exists();entries=[]
    for label,path in(('original',O/'fc60-original-v13.o'),('raw',O/'selected-fc60-v35-owner.o'),('generic',O/'fc60-selected-v25-generic.o'),('generated',O/'fc60-selected-v25-generated.o')):
        blob,refs=payload(path,FN);entries.append((label,assemble(assembly(blob,refs,FN),'fc60-rebase-v26-'+label),blob,refs))
    used={name for _,_,_,refs in entries for rows in refs.values()for _,name in rows};assert len(used)==6,used
    routes=[]
    for index in range(4):
        entry=ENTRY+0x1000000*index;s={n:SYMBOLS[n]for n in used}
        if index:
            s['D_800A6534']=0x81000000+index*0x10000+(0x7ffc,0x8000,0xfffc)[index-1]
            for i,n in enumerate(sorted(used-{'D_800A6534'})):s[n]=0x11000000+0x1000000*index+i*0x10000+(0x7ffc,0x8000,0x8008,0xfffc,0x10000)[i]
        bound={}
        for label,obj,blob,refs in entries:
            script=O/f'fc60-rebase-v26-{index}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text(''.join(n+' = '+hex(v)+';\n'for n,v in sorted(s.items()))+'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True)
            (O/f'fc60-rebase-v26-{index}-{label}.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];prediction=tuple(bound_blob(blob,refs,s));expected=struct.pack('>78I',*prediction)
            assert address==entry and text[:312]==expected and text[312:]==bytes(len(text)-312);bound[label]=prediction
        assert bound['original']==bound['raw']==bound['generic']==bound['generated'];routes.append(dict(entry=hex(entry),symbols={n:hex(v)for n,v in sorted(s.items())},links=4))
    original=struct.unpack('>78I',(O/'original-fc60-v8.bin').read_bytes());d,refs=payload(O/'selected-fc60-v35-owner.o',FN);raw=tuple(bound_blob(d,refs,SYMBOLS));assert original==raw
    pairs=0
    for c in(Case(gate=0,missing=1),Case(gate=2,missing=1),Case(units=0),Case(units=100,threshold=1,result=0),Case(units=100,threshold=1,result=1,mutation=1),Case(units=0x80000081,threshold=3,result=64424508),Case(caller=1,units=0)):
        complete=Machine(original,c).run()
        for cut in range(complete.all_accesses+1):
            machines=[]
            for w in(original,raw):
                m=Machine(w,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:assert cut==complete.all_accesses
                machines.append(m)
            a,b=machines;assert(a.memory,a.r,a.f,a.hi,a.lo,a.condition,a.trace,a.calls,a.current_pc,a.dispatched_word)==(b.memory,b.r,b.f,b.hi,b.lo,b.condition,b.trace,b.calls,b.current_pc,b.dispatched_word);pairs+=1
    result=dict(passed=True,actual_GNU_links=16,routes=routes,all_six_symbol_bindings_rebased=True,HI16_LO16_signed_carry_routes=True,raw_and_both_padded_code_and_relocations_literal_original=True,bounded_guest_full_state_dispatched_access_cut_pairs=pairs,portable_C_fault_behavior_or_general_FCSR_claimed=False,source_installed=False,matching_credit=0)
    (O/'fc60-rebases-v26.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(passed=True,actual_GNU_links=16,bounded_access_cut_pairs=pairs)),flush=True)

if __name__=='__main__':main()
