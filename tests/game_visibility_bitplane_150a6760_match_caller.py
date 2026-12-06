"""Replay the complete known caller continuation with effective taint controls."""
from tools.experiments.game_visibility_bitplane_150a6760_match import *
from tools.tests.game_record_mode_registry_1511f990_static import CFG,rw
from collections import deque
from tools.experiments.game_actor_state_tick_integration import symbol_rows

def walk(words,entry,index,later_entry):
    cfg=CFG(words,entry);dirty=frozenset({1,2,3,*range(4,16),24,25});todo=deque([(('i',index+2),dirty)]);seen=set();calls=[]
    while todo:
        node,taint=todo.popleft()
        if(node,taint)in seen:continue
        seen.add((node,taint));kind,i,*_=node
        if kind in('i','d'):
            reads,defs=rw(words[i]);assert not reads&taint,('Return GPR consumed',hex(entry+4*i),sorted(reads&taint));taint-=defs
        elif kind=='c':
            assert cfg.calls[i]['target']==later_entry and 4 not in taint
            calls.append(hex(entry+4*i));taint=frozenset()
        for destination in cfg.edges[node]:todo.append((destination,taint))
    return len({n for n,t in seen}),sorted(set(calls))

def main():
    old=ARTIFACTS;expected={'caller_SHA256':MANIFEST['originals']['original-caller-func_1510FC34.bin']}
    for name in('original-caller-func_1510FC34.bin','original-caller-func_1510FC34.s','original-later-callee-func_150F33F8.bin'):
        assert sha(O/name)==MANIFEST['originals'][name]
    blob=(O/'original-caller-func_1510FC34.bin').read_bytes();assert hashlib.sha256(blob).hexdigest()==expected['caller_SHA256']
    words=struct.unpack('>59I',blob);entry=0x1510fc34;cfg=CFG(words,entry)
    index=next(i for i,c in cfg.calls.items()if c['target']==0x150a6760);assert entry+index*4==0x1510fce8
    syms={name:value[1]for _,name,value,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if name}
    later=struct.unpack('>42I',(O/'original-later-callee-func_150F33F8.bin').read_bytes());later_cfg=CFG(later,syms['func_150F33F8']);assert not later_cfg.calls
    summary=later_cfg.incoming_summary({});assert summary['reads']==[4,31]
    states,calls=walk(words,entry,index,syms['func_150F33F8']);assert states==14 and calls==['0x1510fd04']
    for reg in(2,4,7,15,24,25):
        changed=list(words);changed[index+2]=(43<<26)|(29<<21)|(reg<<16)
        try:walk(tuple(changed),entry,index,syms['func_150F33F8'])
        except AssertionError:pass
        else:raise AssertionError(('Ineffective return-consumer control',reg))
    row=dict(passed=True,function=FN,signature='void(s32)',caller='func_1510FC34',complete_caller_words=59,actual_call='0x1510fce8',caller_continuation_CFG_states=states,later_call_sites=calls,later_callee_complete_words=42,later_callee_incoming_GPRs=summary['reads'],all_caller_saved_decoder_return_GPRs_unconsumed=True,effective_return_consumer_controls=6,original_caller_and_later_callee_fingerprints={name:sha(O/name)for name in('original-caller-func_1510FC34.bin','original-later-callee-func_150F33F8.bin')},literal_call_census_reused_by_exact_ROM_and_original_source_fingerprints=True,computed_callers_and_full_production_plane_domain_not_excluded=True,source_installed=False,matching_credit=0)
    (O/'caller-qualification-v13.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
