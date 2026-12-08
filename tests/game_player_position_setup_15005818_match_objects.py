"""Real GNU rebases, direct-identity controls and dispatched-access prefixes."""
from tools.tests.game_player_position_setup_15005818_match_guest import *
from tools.experiments.game_player_position_setup_15005818_match import assemble,emit
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import csv,io
from tools import pad_generated_object as pg
def qualify_raw(path):
    expected=payload(O/'original-v17.o',FN);assert payload(path,FN)==expected,'Complete raw target bytes/relocations differ'
    assert same_functions(path,O/'baseline-v9-owner.o',(FN,))==2
    assert normalized_pools(path)==normalized_pools(O/'baseline-v9-owner.o')
def state(m):return(m.memory,m.r,m.f,m.calls,m.observations,m.trace,m.events,m.current_pc,
  m.dispatched_word,m.delay_of,m.all_accesses,m.visits,m.condition,m.hi,m.lo)
def text_offset(blob):
    h=pg.ELF_HEADER.unpack_from(blob);hs=[pg.SECTION_HEADER.unpack_from(blob,h[6]+i*h[11])for i in range(h[12])]
    n=hs[h[13]];strings=blob[n[4]:n[4]+n[5]]
    return next(x[4]for x in hs if pg.read_c_string(strings,x[0])=='.text')
def main():
    dest=O/'objects-v24.json';assert not dest.exists()
    assert json.loads((O/'caller-v22.json').read_bytes())['passed']
    raw=O/'selected-v17-owner.o';qualify_raw(raw)
    truth=payload(O/'original-v17.o',FN);blob,refs=payload(raw,FN)
    reference=assemble(emit(O/'baseline-v9-owner.o',{FN:O/'original-v17.o'}),'original-substitution-v24')
    regenerated=assemble(emit(raw),'regenerated-v24')
    assert reference.read_bytes()==regenerated.read_bytes()==(O/'selected-v17-generic.o').read_bytes()
    assert(R/'conker/retail_word_patches.us.csv').read_bytes()==(B/'conker/retail_word_patches.us.csv').read_bytes()
    rows=list(csv.DictReader((B/'conker/retail_word_patches.us.csv').open()));ownerrows=[r for r in rows if r['filename']==OWNER]
    assert len(ownerrows)==87 and not any(r['function']==FN for r in ownerrows)
    # The two neighbors are byte-for-byte identical at raw and padded levels;
    # their original guard history, helper implementation and receipts are reused.
    previous=ARTIFACTS.parent/'game-next-function-150054c4-n295-private'
    for name in('objects-v28.json','task-seal-v30.json'):
        assert json.loads((previous/name).read_bytes())
    previous_guards=(previous/'selected-guards-v15.csv').read_bytes()
    assert previous_guards==(B/'conker/retail_word_patches.us.csv').read_bytes()
    _,funcs,_=parse_object(raw);at=text_offset(raw.read_bytes())+funcs[FN]['value'];controls=[]
    for i in range(145):
        data=bytearray(raw.read_bytes());data[at+4*i+3]^=1;p=O/f'negative-word-v24-{i}.o';assert not p.exists();p.write_bytes(data)
        try:qualify_raw(p)
        except AssertionError:controls.append(('raw-word',i))
        else:raise AssertionError(('Changed raw word accepted',i))
    for offset,values in refs.items():
        for kind,name in values:
            changed={p:list(v)for p,v in refs.items()};changed[offset]=[(k,'wrong_'+n)if(k,n)==(kind,name)else(k,n)for k,n in changed[offset]]
            assert(blob,changed)!=truth;controls.append(('symbol-binding',offset,kind,name))
    short=O/'negative-layout-v24.csv';assert not short.exists();layout=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()))
    row=next(r for r in layout if r['function']==FN);row['end']=hex(int(row['address'],0)+576)
    out=io.StringIO();w=csv.DictWriter(out,fieldnames=layout[0].keys());w.writeheader();w.writerows(layout);short.write_text(out.getvalue())
    from tools import pad_c_object as pc
    overflow_text=pc.emit_padded_assembly(raw,short,OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv')
    assert '.game_overflow' in overflow_text
    bad_layout=assemble(overflow_text,'negative-layout-v24')
    assert bad_layout.read_bytes()!=regenerated.read_bytes() and payload(bad_layout,FN)!=truth
    controls.append(('short-layout-overflow-detected-by-owner-identity',576))
    routes=[]
    for label,path in(('original',O/'original-v17.o'),('raw',raw),('padded',O/'selected-v17-generic.o')):
        data,relocs=payload(path,FN);routes.append((label,assemble(assembly(data,relocs,FN),'rebase-v24-'+label),data,relocs))
    used={name for values in refs.values()for _,name in values};data_names=sorted(n for n in used if n.startswith('D_'));calls=sorted(used-set(data_names));links=0
    assert len(data_names)==4 and len(calls)==6
    for group in range(4):
        entry=ENTRY+group*0x1000000;s={n:SYMBOLS[n]for n in used}
        if group:
            low=(0x7FFC,0x8000,0xFFFC)[group-1]
            s.update({n:0x81000000+j*0x20000+low for j,n in enumerate(data_names)})
            s.update({n:0x16200000+j*0x20000+group*0x1000 for j,n in enumerate(calls)})
        for label,obj,data,relocs in routes:
            script=O/f'rebase-v24-{group}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text(''.join(n+' = '+hex(v)+';\n'for n,v in sorted(s.items()))+
              'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True)
            assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,linked=sections(elf)['.text'];prediction=struct.pack('>145I',*bound_blob(data,relocs,s))
            assert address==entry and linked[:580]==prediction==struct.pack('>145I',*bound_blob(*truth,s))and not any(linked[580:]);links+=1
    pairs=0;max_access=0;cut_cases=[];programs=streams()
    for c in(Case(),Case(slot=3,cursor=19,gate=0,mutation=15,alias=2,phase=8,seed=15),Case(slot=1,cursor=18,gate=2,alias=5,seed=29)):
        complete=Machine(programs[0],c).run();complete.verify();max_access=max(max_access,complete.all_accesses)
        for cut in range(complete.all_accesses+1):
            models=[];outcomes=[]
            for words in programs:
                m=Machine(words,c);m.cut=cut
                try:m.run()
                except AccessBoundary:outcomes.append('access-boundary')
                else:assert cut==complete.all_accesses;outcomes.append('returned')
                models.append(m)
            assert outcomes[0]==outcomes[1]and state(models[0])==state(models[1]),('Fault prefix',c,cut);pairs+=1
        cut_cases.append(dict(case=c.__dict__,accesses=complete.all_accesses))
    # Add controls at the actual parent GP instruction, independently of v22's
    # combined instruction substitutions; do not overwrite that completed run.
    from tools.tests.game_player_position_setup_15005818_match_caller import Parent,PARENT_WORDS
    parent_controls=[];c=Case(slot=2,cursor=19,seed=31)
    for name,index,value in(('actor-GP5-offset',168,0x26050004),('camera-GP4-offset',157,0x8E04031C)):
        bad=list(PARENT_WORDS);assert bad[index]!=value;bad[index]=value
        try:m=Parent(programs[1],c,255,0,True,tuple(bad)).run();m.verify_parent()
        except(AssertionError,KeyError):parent_controls.append((name,index))
        else:raise AssertionError(('Parent GP control ineffective',name))
    result=dict(passed=True,raw_words=145,frame=80,new_guards=0,whole_owner_equals_original_substitution=True,
      effective_direct_word_and_binding_layout_controls=len(controls),controls=controls,actual_GNU_links=links,binding_sets=4,data_symbols=4,call_symbols=6,
      signed_HI_LO_carries=True,access_cut_pairs=pairs,maximum_dispatched_accesses=max_access,cut_cases=cut_cases,
      all_dispatched_prefix_states_equal=True,literal_wrapper_and_queue_accesses_included=True,additional_exact_parent_GP_controls=parent_controls,
      reused_neighbor_guard_rows=87,reused_neighbor_receipt_SHA256=sha(previous/'objects-v28.json'),unchanged_guard_SHA256=sha(B/'conker/retail_word_patches.us.csv'),
      source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('controls','cut_cases')}),flush=True)
if __name__=='__main__':main()
