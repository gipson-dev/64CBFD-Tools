"""Qualify owner guards, actual GNU rebases and all dispatched access cuts."""
from tools.tests.game_player_record_setup_150054c4_match_guest import *
import tools.tests.game_player_record_setup_150054c4_match_guest as g
from tools.experiments.game_player_record_setup_150054c4_match import assemble
from tools.tests.game_player_record_setup_150054c4_match_selection import emit as generic_emit
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools import pad_generated_object as pg
import csv,io
from unittest.mock import patch
GUARDS=O/'selected-guards-v15.csv'
DATA={'D_800BE624','D_800CC2D0','D_800B0DF0','D_800959E0','D_800959E4','D_800959E8',
 'D_800959EC','D_800BE2B0','D_80089520','D_800C3671','D_80089524','D_80089534'}
CALLS={'bzero','func_151239CC','func_15124B18','func_15124AB4','func_15125394','func_1512D66C',
 'func_151298C0','func_1512D6F0','func_15125924','func_15085430','func_15005A60'}
def memory_state(m):
    return(m.memory,m.r,m.f,m.calls,m.observations,m.trace,m.events,m.current_pc,
        m.dispatched_word,m.delay_of,m.all_accesses,m.visits,m.condition,m.hi,m.lo)
def text_file_offset(blob):
    h=pg.ELF_HEADER.unpack_from(blob)
    hs=[pg.SECTION_HEADER.unpack_from(blob,h[6]+i*h[11])for i in range(h[12])]
    names=hs[h[13]];strings=blob[names[4]:names[4]+names[5]]
    hits=[x[4]for x in hs if pg.read_c_string(strings,x[0])=='.text'];assert len(hits)==1
    return hits[0]
def main():
    dest=O/'objects-v28.json';assert not dest.exists()
    assert json.loads((O/'final-source-v20.json').read_bytes())['passed']
    assert json.loads((O/'native-v25.json').read_bytes())['passed']
    assert json.loads((O/'caller-v26.json').read_bytes())['passed']
    raw=O/'selected-v20-owner.o';baseline=O/'baseline-v8-owner.o';truth=payload(O/'original-v12.o',FN)
    reference=assemble(generic_emit(baseline,B/'conker/retail_word_patches.us.csv',
        {FN:O/'original-v12.o'}),'original-substitution-v28-generic')
    regenerated=assemble(generic_emit(raw,GUARDS),'regenerated-v28-generic')
    assert reference.read_bytes()==regenerated.read_bytes()==(O/'selected-v20-generic.o').read_bytes()
    assert same_functions(baseline,raw,(FN,))==2
    assert normalized_pools(baseline)==normalized_pools(raw)
    assert GUARDS.read_bytes().startswith((B/'conker/retail_word_patches.us.csv').read_bytes())
    allrows=list(csv.DictReader(io.StringIO(GUARDS.read_text())))
    # Other owners are irrelevant to this emit; prove the complete owner-scoped
    # table emits the same full object before using it for bounded mutations.
    ownerrows=[r for r in allrows if r['filename']==OWNER]
    rows=[r for r in ownerrows if r['function']==FN]
    assert len(rows)==66 and len(ownerrows)==87
    prior=[r for r in csv.DictReader(io.StringIO((B/'conker/retail_word_patches.us.csv').read_text()))if r['filename']==OWNER]
    assert [r for r in ownerrows if r['function']!=FN]==prior
    indices=[i for i,r in enumerate(ownerrows)if r['function']==FN]
    controls=[]
    def csvfile(changed,label):
        out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=allrows[0].keys(),lineterminator='\n')
        writer.writeheader();writer.writerows(changed)
        path=O/('guard-mutation-v28-'+label+'.csv');assert not path.exists();path.write_text(out.getvalue())
        return path
    scoped=csvfile(ownerrows,'complete-owner-positive')
    scopedobj=assemble(generic_emit(raw,scoped),'owner-scoped-positive-v28')
    assert scopedobj.read_bytes()==regenerated.read_bytes()
    for index,row in enumerate(rows):
        for kind in('word','relocation','removed'):
            changed=[dict(r)for r in ownerrows];at=indices[index]
            if kind=='word':changed[at]['expected']=hex(int(row['expected'],0)^1)
            elif kind=='relocation':changed[at]['expected_relocations']='R_MIPS_HI16:wrong_guard_binding'
            else:changed.pop(at)
            label=str(index)+'-'+kind;path=csvfile(changed,label)
            try:text=generic_emit(raw,path)
            except ValueError as e:
                assert FN in str(e),str(e);rejected=True
            else:
                assert kind=='removed',('Stale guard accepted',index,kind)
                obj=assemble(text,'guard-negative-v28-'+label);assert payload(obj,FN)!=truth
                rejected=False
            controls.append(dict(row=index,kind=kind,rejected=rejected,CSV_SHA256=sha(path)))
        blob=bytearray(raw.read_bytes());_,functions,_=parse_object(raw)
        offset=text_file_offset(blob)+functions[FN]['value']+int(row['offset'],0)
        word=struct.unpack_from('>I',blob,offset)[0];struct.pack_into('>I',blob,offset,word^1)
        changed=O/('raw-mutation-v28-'+str(index)+'.o');assert not changed.exists();changed.write_bytes(blob)
        try:generic_emit(changed,GUARDS)
        except ValueError as e:assert FN in str(e)
        else:raise AssertionError(('Mutated source word accepted',index))
        controls.append(dict(row=index,kind='raw-source-word',rejected=True,object_SHA256=sha(changed)))
        if(index+1)%11==0:print(json.dumps(dict(guard_rows_checked=index+1)),flush=True)
    duplicate=csvfile(ownerrows+[rows[0]],'duplicate')
    try:generic_emit(raw,duplicate)
    except ValueError as e:assert FN in str(e)
    else:raise AssertionError('Duplicate guard accepted')
    controls.append(dict(kind='duplicate-row',rejected=True,CSV_SHA256=sha(duplicate)))
    routes=[]
    for label,path in(('original',O/'original-v12.o'),('raw',raw),
        ('normalized',O/'selected-v20-generic.o'),('regenerated',regenerated),('reference',reference)):
        blob,refs=payload(path,FN)
        routes.append((label,assemble(assembly(blob,refs,FN),'rebase-v28-'+label),blob,refs))
    used={name for _,_,_,refs in routes for values in refs.values()for _,name in values}
    assert used==DATA|CALLS,used
    links=0
    for group in range(4):
        entry=ENTRY+group*0x1000000;s={name:SYMBOLS[name]for name in used}
        if group:
            low=(0x7FFC,0x8000,0xFFFC)[group-1]
            for j,name in enumerate(sorted(DATA)):s[name]=0x81000000+j*0x20000+low
            for j,name in enumerate(sorted(CALLS)):s[name]=0x16200000+j*0x20000+group*0x1000
        retail=tuple(bound_blob(*truth,s))
        for label,obj,blob,refs in routes:
            script=O/f'rebase-v28-{group}-{label}.ld';elf=script.with_suffix('.elf')
            assert not script.exists()and not elf.exists()
            script.write_text(''.join(n+' = '+hex(v)+';\n'for n,v in sorted(s.items()))+
                'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True)
            assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            at,linked=sections(elf)['.text'];prediction=tuple(bound_blob(blob,refs,s))
            assert at==entry and linked[:len(blob)]==struct.pack('>'+str(len(prediction))+'I',*prediction)
            assert linked[len(blob):]==bytes(len(linked)-len(blob))
            assert(prediction!=retail)if label=='raw'else(prediction==retail)
            links+=1
    original,_,normal=streams();pairs=0;maximum=0;cut_cases=[]
    cases=(Case(),Case(record_slot=3,arena=1,index=0x80000103,key=0x8000,mode=0x12348001,
        scale=0x80000000,level_count=65535,alias=2,mutation=1023,phase=8,seed=15),
        Case(record_slot=1,index=0x80000201,key=0xFFFF,mode=0x80000000,scale=0x7FFFFFFF,
            level_count=32768,alias=3,mutation=511,seed=29))
    for ci,c in enumerate(cases):
        full=Machine(original,c).run();full.verify();maximum=max(maximum,full.all_accesses)
        initial=fixture(c)
        with patch.object(g,'fixture',return_value=initial):
            for cut in range(full.all_accesses+1):
                models=[];outcomes=[]
                for words in(original,normal):
                    m=Machine(words,c);m.cut=cut
                    try:m.run()
                    except AccessBoundary:outcomes.append('access-boundary')
                    else:assert cut==full.all_accesses;outcomes.append('returned')
                    models.append(m)
                assert outcomes[0]==outcomes[1]
                assert memory_state(models[0])==memory_state(models[1]),('Access cut',ci,cut)
                pairs+=1
                if cut%128==0:print(json.dumps(dict(cut_case=ci,cut=cut,maximum=full.all_accesses)),flush=True)
        cut_cases.append(dict(case=c.__dict__,accesses=full.all_accesses))
    result=dict(passed=True,guard_rows=66,replacements=65,omissions=1,insertions=0,
        direct_retained_words=148,raw_words=214,retail_words=213,frame=40,
        other_two_raw_and_padded_functions_and_pools_fixed=True,
        complete_regenerated_owner_equals_independent_original_substitution=True,
        positive_owner_scoped_table_proved_equal_before_mutations=True,
        effective_guard_controls=len(controls),controls=controls,
        GNU_isolated_root_links=links,independent_binding_sets=4,
        independently_rebased_data_symbols=12,independently_rebased_call_symbols=11,signed_HI_LO_carries=True,
        complete_original_normalized_access_states_equal=True,access_cut_pairs=pairs,
        maximum_dispatched_accesses=maximum,cut_cases=cut_cases,literal_bzero_accesses_included=True,
        raw_fault_prefix_equivalence_not_claimed=True,images_and_production_pending=True,
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items()if k not in('controls','cut_cases')}),flush=True)
if __name__=='__main__':main()
