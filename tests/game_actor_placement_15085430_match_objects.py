"""Generated-padder guard controls, real GNU rebases and dispatched access cuts."""
from tools.tests.game_actor_placement_15085430_match_guest import *
import tools.tests.game_actor_placement_15085430_match_guest as g
from tools.tests.game_actor_placement_15085430_match_selection import emit
from tools.experiments.game_actor_placement_15085430_match import assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools import pad_generated_object as pg
from unittest.mock import patch
import csv,io
GUARDS=O/'selected-guards-v20.csv'

def state(m):return(m.memory,m.r,m.f,m.calls,m.observations,m.trace,m.events,m.current_pc,m.dispatched_word,m.delay_of,m.all_accesses,m.visits,m.condition,m.hi,m.lo,m.packets)

def text_offset(blob):
    h=pg.ELF_HEADER.unpack_from(blob);hs=[pg.SECTION_HEADER.unpack_from(blob,h[6]+i*h[11])for i in range(h[12])]
    n=hs[h[13]];strings=blob[n[4]:n[4]+n[5]]
    return next(x[4]for x in hs if pg.read_c_string(strings,x[0])=='.text')

def main():
    dest=O/'objects-v27.json';assert not dest.exists();assert json.loads((O/'guest-v23.json').read_bytes())['passed']
    raw=O/'selected-v16-owner.o';baseline=O/'baseline-v8-owner.o';truth=payload(O/'original-v19.o',FN)
    reference=assemble(emit(baseline,B/'conker/retail_word_patches.us.csv',{FN:O/'original-v19.o'}),'original-substitution-v27')
    regenerated=assemble(emit(raw,GUARDS),'regenerated-v27')
    assert reference.read_bytes()==regenerated.read_bytes()==(O/'selected-v20-generic.o').read_bytes()
    assert same_functions(raw,baseline,(FN,))==7 and normalized_pools(raw)==normalized_pools(baseline)
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();assert GUARDS.read_bytes().startswith(head)
    allrows=list(csv.DictReader(io.StringIO(GUARDS.read_text())));ownerrows=[r for r in allrows if r['filename']==OWNER]
    rows=[r for r in ownerrows if r['function']==FN];indices=[i for i,r in enumerate(ownerrows)if r['function']==FN]
    prior=[r for r in csv.DictReader(io.StringIO(head.decode()))if r['filename']==OWNER]
    assert len(rows)==36 and len(prior)==6 and[r for r in ownerrows if r['function']!=FN]==prior
    def csvfile(changed,label):
        out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=allrows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(changed)
        path=O/('guard-mutation-v27-'+label+'.csv');assert not path.exists();path.write_text(out.getvalue());return path
    scoped=csvfile(ownerrows,'complete-owner-positive');scopedobj=assemble(emit(raw,scoped),'owner-scoped-positive-v27')
    assert scopedobj.read_bytes()==regenerated.read_bytes();controls=[]
    _,functions,_=parse_object(raw);offset=text_offset(raw.read_bytes())+functions[FN]['value']
    for i,row in enumerate(rows):
        for kind in('word','relocation','removed'):
            changed=[dict(r)for r in ownerrows];at=indices[i]
            if kind=='word':changed[at]['expected']=hex(int(row['expected'],0)^1)
            elif kind=='relocation':changed[at]['expected_relocations']='R_MIPS_HI16:wrong_guard_binding'
            else:changed.pop(at)
            label=str(i)+'-'+kind;path=csvfile(changed,label)
            try:text=emit(raw,path)
            except ValueError as e:assert FN in str(e),str(e);rejected=True
            else:
                assert kind=='removed',('Stale guard accepted',i,kind)
                obj=assemble(text,'guard-negative-v27-'+label);assert payload(obj,FN)!=truth;rejected=False
            controls.append(dict(row=i,kind=kind,rejected=rejected,CSV_SHA256=sha(path)))
        data=bytearray(raw.read_bytes());at=offset+int(row['offset'],0);struct.pack_into('>I',data,at,struct.unpack_from('>I',data,at)[0]^1)
        changed=O/('raw-mutation-v27-'+str(i)+'.o');assert not changed.exists();changed.write_bytes(data)
        try:emit(changed,GUARDS)
        except ValueError as e:assert FN in str(e)
        else:raise AssertionError(('Mutated source accepted',i))
        controls.append(dict(row=i,kind='raw-source-word',rejected=True,object_SHA256=sha(changed)))
        if(i+1)%12==0:print(json.dumps(dict(guard_rows_checked=i+1)),flush=True)
    duplicate=csvfile(ownerrows+[rows[0]],'duplicate')
    try:emit(raw,duplicate)
    except ValueError as e:assert FN in str(e)
    else:raise AssertionError('Duplicate guard accepted')
    controls.append(dict(kind='duplicate',rejected=True,CSV_SHA256=sha(duplicate)));routes=[]
    for label,path in(('original',O/'original-v19.o'),('raw',raw),('normalized',O/'selected-v20-generic.o'),('regenerated',regenerated),('reference',reference)):
        blob,refs=payload(path,FN);routes.append((label,assemble(assembly(blob,refs,FN),'rebase-v27-'+label),blob,refs))
    used={n for _,_,_,refs in routes for values in refs.values()for _,n in values};data_names=sorted(n for n in used if n.startswith('D_'));calls=sorted(used-set(data_names))
    assert len(data_names)==5 and len(calls)==6,(data_names,calls);links=0
    for group in range(4):
        entry=ENTRY+group*0x1000000;s={n:SYMBOLS[n]for n in used}
        if group:
            low=(0x7FFC,0x8000,0xFFFC)[group-1]
            s.update({n:0x81000000+j*0x20000+low for j,n in enumerate(data_names)});s.update({n:0x16200000+j*0x20000+group*0x1000 for j,n in enumerate(calls)})
        retail=tuple(bound_blob(*truth,s))
        for label,obj,blob,refs in routes:
            script=O/f'rebase-v27-{group}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text(''.join(n+' = '+hex(v)+';\n'for n,v in sorted(s.items()))+'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True)
            assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,linked=sections(elf)['.text'];prediction=tuple(bound_blob(blob,refs,s))
            assert address==entry and linked[:len(blob)]==struct.pack('>184I',*prediction)and not any(linked[len(blob):])
            assert(prediction!=retail)if label=='raw'else(prediction==retail);links+=1
    original,_,normalized=streams();pairs=0;maximum=0;cut_cases=[]
    cases=(Case(),Case(29,25,3,255,129,3,True,15,8,0x80000000,0x92348001),Case(47,1,1,180,255,5,False,8,0,0xFFFFFFFF,0x80000000))
    for ci,c in enumerate(cases):
        complete=Machine(original,c).run();complete.verify();maximum=max(maximum,complete.all_accesses);initial=fixture(c)
        with patch.object(g,'fixture',return_value=initial):
            for cut in range(complete.all_accesses+1):
                models=[];outcomes=[]
                for words in(original,normalized):
                    m=Machine(words,c);m.cut=cut
                    try:m.run()
                    except AccessBoundary:outcomes.append('access-boundary')
                    else:assert cut==complete.all_accesses;outcomes.append('returned')
                    models.append(m)
                assert outcomes[0]==outcomes[1]and state(models[0])==state(models[1]),('Access prefix',ci,cut);pairs+=1
                if cut%128==0:print(json.dumps(dict(cut_case=ci,cut=cut,maximum=complete.all_accesses)),flush=True)
        cut_cases.append(dict(case=c.__dict__,accesses=complete.all_accesses))
    result=dict(passed=True,guard_rows=36,replacements=36,insertions=0,omissions=0,raw_words=184,retail_words=184,frame=128,
      full_owner_equals_original_substitution=True,seven_raw_padded_neighbors_and_pools_fixed=True,prior_six_owner_guards_and_full_prefix_fixed=True,
      positive_owner_scoped_table_equal_before_mutations=True,effective_guard_controls=len(controls),controls=controls,
      actual_GNU_links=links,binding_sets=4,data_symbols=5,call_symbols=6,signed_HI_LO_carries=True,
      original_normalized_complete_dispatched_access_states_equal=True,access_cut_pairs=pairs,maximum_dispatched_accesses=maximum,cut_cases=cut_cases,
      literal_child_query_queue_packet_closure_included=True,raw_fault_prefix_equivalence_not_claimed=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('controls','cut_cases')}),flush=True)
if __name__=='__main__':main()
