"""Guard failure controls, GNU relocation seams and complete access cuts."""
from tools.tests.game_dual_height_effect_151d69b4_match_guest import *
from tools.tests.game_dual_height_effect_151d69b4_match_selection import assemble,emit
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import io


def main():
    dest=O/'objects-v15.json';assert not dest.exists()
    ledger=O/'selected-guards-v9.csv';allrows=list(csv.DictReader(io.StringIO(ledger.read_text())))
    rows=[r for r in allrows if r['filename']==OWNER];indices=[i for i,r in enumerate(rows)if r['function']==FN];assert len(indices)==96
    mutation=O/'guard-mutation-v15.csv';assert not mutation.exists();controls=[];raw=O/'candidate-v4-owner.o';truth=payload(O/'original-v9.o',FN)
    for serial,index in enumerate(indices):
        for label in ('expected-word','expected-binding','missing'):
            changed=[dict(r)for r in rows]
            if label=='expected-word':changed[index]['expected']=hex(int(changed[index]['expected'],0)^1)
            elif label=='expected-binding':changed[index]['expected_relocations']='R_MIPS_HI16:wrong_guard_symbol'
            else:changed.pop(index)
            text=io.StringIO(newline='');writer=csv.DictWriter(text,fieldnames=rows[0].keys(),lineterminator='\n');writer.writeheader();writer.writerows(changed);mutation.write_text(text.getvalue())
            for kind in ('generated','generic'):
                try:result=emit(raw,kind,mutation)
                except ValueError as error:
                    assert FN in str(error),str(error);rejected=True
                else:
                    assert label=='missing',('Stale guard accepted',serial,label,kind)
                    obj=assemble(result,f'guard-negative-v15-{serial}-{kind}');assert payload(obj,FN)!=truth;rejected=False
                controls.append(dict(row=serial,kind=kind,mutation=label,rejected=rejected))
        if serial%24==0:print(json.dumps(dict(guards_checked=serial+1)),flush=True)
    routes=[]
    for label,path in (('original',O/'original-v9.o'),('raw',raw),('normalized',O/'selected-v9-generated.o'),('generated',O/'selected-v9-generated.o'),('generic',O/'selected-v9-generic.o')):
        blob,refs=payload(path,FN);routes.append((label,assemble(assembly(blob,refs,FN),'rebase-v15-'+label),blob,refs))
    used={name for _,_,_,refs in routes for values in refs.values()for _,name in values};assert len(used)==10
    for group in range(4):
        entry=ENTRY+group*0x1000000;symbols={name:SYMBOLS[name]for name in used}
        if group:
            low=(0x7ffc,0x8000,0xfffc)[group-1]
            for j,name in enumerate(sorted(used)):symbols[name]=(0x16200000+j*0x20000+group*0x1000)if name.startswith('func_')else(0x81000000+j*0x20000+low)
        retail=tuple(bound_blob(*truth,symbols))
        for label,obj,blob,refs in routes:
            script=O/f'rebase-v15-{group}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text(''.join(n+' = '+hex(v)+';\n'for n,v in sorted(symbols.items()))+'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True)
            assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,linked=sections(elf)['.text'];prediction=tuple(bound_blob(blob,refs,symbols));size=len(blob)
            assert address==entry and linked[:size]==struct.pack('>'+str(len(prediction))+'I',*prediction) and linked[size:]==bytes(len(linked)-size)
            assert prediction!=retail if label=='raw' else prediction==retail
    original,_,normal=streams();pairs=0;maximum=0
    for c in (Case(),Case(entity=5,mutation=3),Case(synthetic=1,entity=1,accepted=0),Case(seed=3,synthetic=1,entity=5,phase=8,mutation=2)):
        full=Machine(original,c).run().verify();maximum=max(maximum,full.all_accesses)
        for cut in range(full.all_accesses+1):
            models=[];outcomes=[]
            for words in (original,normal):
                m=Machine(words,c);m.cut=cut
                try:m.run()
                except AccessBoundary:outcomes.append('access-boundary')
                else:assert cut==full.all_accesses;outcomes.append('returned')
                models.append(m)
            a,b=models
            assert outcomes[0]==outcomes[1] and (a.memory,a.r,a.f,a.calls,a.observations,a.trace,a.current_pc,a.dispatched_word,a.delay_of)==(b.memory,b.r,b.f,b.calls,b.observations,b.trace,b.current_pc,b.dispatched_word,b.delay_of)
            pairs+=1
    result=dict(passed=True,guard_rows=96,guard_controls=len(controls),controls=controls,
                GNU_links=20,layouts=4,named_symbols=10,signed_HILO_carry_seams=True,
                access_cut_pairs=pairs,maximum_accesses=maximum,raw_and_final_binding_predictions_checked=True,
                original_and_normalized_complete_access_cut_states_equal=True,portable_C_fault_semantics_not_claimed=True,
                all6_neighbors_and10_prior_guards_fixed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='controls'}),flush=True)


if __name__=='__main__':main()
