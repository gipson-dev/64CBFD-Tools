"""Actual generic owner, all guard failures, isolated binding links and cuts."""
from tools.tests.game_player_storage_setup_15005290_match_guest import *
from tools.tests.game_player_storage_setup_15005290_match_static import assemble
from tools.tests.game_player_storage_setup_15005290_match_selection import emit as generic_emit
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools import pad_generated_object as pg
import csv,io

GUARDS=O/'selected-guards-v11.csv'
DATA={'D_800DC020','D_80089550','D_80082FA0','D_800DBFF0','D_800DC2B0',
      'D_800DC2A0','D_800BE2B0','D_800DBFF4','D_800BE620','D_800894B0','D_800DC010'}
CALLS={'allocate_memory','func_1502B5C8','func_150054C4','func_1512ABF8','func_1512D238'}

def memory_state(m):
    return (m.memory,m.r,m.f,m.calls,m.observations,m.trace,m.current_pc,
        m.dispatched_word,m.delay_of,m.all_accesses,m.visits,m.condition,
        m.hi,m.lo,m.alloc_ordinal,m.final)

def text_file_offset(blob):
    h=pg.ELF_HEADER.unpack_from(blob)
    hs=[pg.SECTION_HEADER.unpack_from(blob,h[6]+i*h[11]) for i in range(h[12])]
    names=hs[h[13]];strings=blob[names[4]:names[4]+names[5]]
    hits=[x[4] for x in hs if pg.read_c_string(strings,x[0])=='.text']
    assert len(hits)==1
    return hits[0]

def main():
    dest=O/'objects-v24.json';assert not dest.exists()
    assert json.loads((O/'final-source-v23.json').read_bytes())['passed']
    raw=O/'selected-v23-owner.o';baseline=O/'baseline-v6-owner.o'
    truth=payload(O/'original-v10.o',FN)
    reference=assemble(generic_emit(baseline,B/'conker/retail_word_patches.us.csv',
        {FN:O/'original-v10.o'}),'original-substitution-v24-generic')
    assert reference.read_bytes()==(O/'selected-v23-generic.o').read_bytes()
    assert same_functions(baseline,raw,(FN,))==2
    assert normalized_pools(baseline)==normalized_pools(raw)
    assert GUARDS.read_bytes().startswith((B/'conker/retail_word_patches.us.csv').read_bytes())
    rows=[r for r in csv.DictReader(io.StringIO(GUARDS.read_text())) if r['filename']==OWNER]
    assert len(rows)==21 and all(r['function']==FN for r in rows)
    controls=[]
    def csvfile(changed,label):
        stream=io.StringIO(newline='')
        writer=csv.DictWriter(stream,fieldnames=rows[0].keys(),lineterminator='\n')
        writer.writeheader();writer.writerows(changed)
        path=O/('guard-mutation-v24-'+label+'.csv');assert not path.exists()
        path.write_text(stream.getvalue());return path
    for index,row in enumerate(rows):
        for kind in ('word','relocation','removed'):
            changed=[dict(r) for r in rows]
            if kind=='word':changed[index]['expected']=hex(int(row['expected'],0)^1)
            elif kind=='relocation':changed[index]['expected_relocations']='R_MIPS_HI16:wrong_guard_binding'
            else:changed.pop(index)
            label=str(index)+'-'+kind;path=csvfile(changed,label)
            try:text=generic_emit(raw,path)
            except ValueError as e:
                assert FN in str(e),str(e);rejected=True
            else:
                assert kind=='removed',('Stale guard accepted',index,kind)
                obj=assemble(text,'guard-negative-v24-'+label)
                assert payload(obj,FN)!=truth
                rejected=False
            controls.append(dict(row=index,kind=kind,rejected=rejected,CSV_SHA256=sha(path)))
        blob=bytearray(raw.read_bytes());_,functions,_=parse_object(raw)
        p=text_file_offset(blob)+functions[FN]['value']+int(row['offset'],0)
        word=struct.unpack_from('>I',blob,p)[0];struct.pack_into('>I',blob,p,word^1)
        changed=O/('raw-mutation-v24-'+str(index)+'.o');assert not changed.exists();changed.write_bytes(blob)
        try:generic_emit(changed,GUARDS)
        except ValueError as e:assert FN in str(e)
        else:raise AssertionError(('Mutated source word accepted',index))
        controls.append(dict(row=index,kind='raw-source-word',rejected=True,object_SHA256=sha(changed)))
        if index%7==0:print(json.dumps(dict(guard_rows_checked=index+1)),flush=True)
    duplicate=csvfile(rows+[rows[0]],'duplicate')
    try:generic_emit(raw,duplicate)
    except ValueError as e:assert FN in str(e)
    else:raise AssertionError('Duplicate guard accepted')
    controls.append(dict(kind='duplicate-row',rejected=True,CSV_SHA256=sha(duplicate)))

    routes=[]
    for label,path in (('original',O/'original-v10.o'),('raw',raw),
        ('normalized',O/'selected-v23-generic.o'),('generic',O/'selected-v23-generic.o'),
        ('reference',reference)):
        blob,refs=payload(path,FN)
        routes.append((label,assemble(assembly(blob,refs,FN),'rebase-v24-'+label),blob,refs))
    used={name for _,_,_,refs in routes for values in refs.values() for _,name in values}
    assert used==DATA|CALLS,used
    links=0
    for group in range(4):
        entry=ENTRY+group*0x1000000;s={name:SYMBOLS[name] for name in used}
        if group:
            low=(0x7FFC,0x8000,0xFFFC)[group-1]
            for j,name in enumerate(sorted(DATA)):s[name]=0x81000000+j*0x20000+low
            for j,name in enumerate(sorted(CALLS)):s[name]=0x16200000+j*0x20000+group*0x1000
        retail=tuple(bound_blob(*truth,s))
        for label,obj,blob,refs in routes:
            script=O/f'rebase-v24-{group}-{label}.ld';elf=script.with_suffix('.elf')
            assert not script.exists() and not elf.exists()
            script.write_text(''.join(n+' = '+hex(v)+';\n' for n,v in sorted(s.items()))+
                'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),
                '-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True)
            assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            at,linked=sections(elf)['.text'];prediction=tuple(bound_blob(blob,refs,s))
            assert at==entry and linked[:len(blob)]==struct.pack('>141I',*prediction)
            assert linked[len(blob):]==bytes(len(linked)-len(blob))
            assert (prediction!=retail) if label=='raw' else (prediction==retail)
            links+=1
    original,_,normal=streams();pairs=0;maximum=0
    cases=(Case(),Case(count=3,limit=3,bound_mode=0,aux=0xFFFFFFFF,final_count=0x80000000,mutation=63,key=0x8000,mode=0x12348001,phase=8,seed=7),
        Case(count=1,limit=1,bound_mode=1,mutation=3,resource_bytes=0xFFFFFFFF,seed=9),
        Case(count=0,limit=0,bound_mode=2,mutation=15,aux=0x80000000,seed=11))
    for c in cases:
        full=Machine(original,c).run();full.verify();maximum=max(maximum,full.all_accesses)
        for cut in range(full.all_accesses+1):
            models=[];outcomes=[]
            for words in (original,normal):
                m=Machine(words,c);m.cut=cut
                try:m.run()
                except AccessBoundary:outcomes.append('access-boundary')
                else:assert cut==full.all_accesses;outcomes.append('returned')
                models.append(m)
            assert outcomes[0]==outcomes[1]
            assert memory_state(models[0])==memory_state(models[1])
            pairs+=1
    q=dict(passed=True,guard_rows=21,word_replacements=21,direct_retained_words=120,
        raw_words=141,retail_words=141,raw_frame=112,retail_frame=112,insertions=0,omissions=0,
        all_two_other_raw_padded_functions_and_pools_fixed=True,
        actual_generic_full_owner_equals_original_substitution=True,
        effective_guard_controls=len(controls),controls=controls,
        real_GNU_isolated_root_links=links,independent_binding_sets=4,
        all11_data_and5_calls_independently_rebased=True,signed_HI_LO_carries=True,
        same_owner_initializer_is_external_only_in_isolated_rebase_fixtures=True,
        whole_owner_actual_neighbor_definition_is_preserved=True,
        normalized_complete_access_cut_states_equal=True,
        root_and_actual_allocator_wrapper_access_cut_pairs=pairs,max_executed_accesses=maximum,
        raw_fault_prefix_equivalence_not_claimed=True,
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps({k:v for k,v in q.items() if k!='controls'}),flush=True)

if __name__=='__main__':main()
