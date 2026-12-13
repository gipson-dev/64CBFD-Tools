"""Actual access cuts and literal fitted-binary private aliases; no C fault claim."""
from tools.tests.game_actor_dependency_order_1502bee4_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

OFFSETS={p+i:j for j,(p,i)in enumerate((p,i)for p,n in REGIONS for i in range(n))}
class CachedMemory(dict):
    def __init__(self,initial):
        super().__init__(initial);self.cache=bytearray(wire(initial))
    def __setitem__(self,key,value):
        super().__setitem__(key,value)
        index=OFFSETS.get(key)
        if index is not None:self.cache[index]=value
    def update(self,*args,**kwargs):
        for k,v in dict(*args,**kwargs).items():self[k]=v
class FastOracle(Oracle):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self.memory=CachedMemory(self.memory)
    def record_call(self,t):
        assert t in ARGC;a=tuple(map(U,self.arguments(ARGC[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append((t,a,bytes(self.memory.cache)))
        if t==BZERO:assert a==(depth_pointer(self.case),25)

def execute(words,c,cut=None,kind=None,delta=None,plain=False):
    initial=fixture(c);anchors=dict(SYMBOLS)
    if kind is not None:
        assert c.mutation==0
        address=U(STACK+c.phase+delta)
        if kind==0:
            anchors['D_800CC2D0']=address;anchors['D_800D121C']=address+25*STRIDE
            initial.update({address+i:initial[BASE+i]for i in range(26*STRIDE)})
        else:
            symbol,original,width=((None,0,0),('D_800C3E74',MASK,4),('D_800C3E90',STARTFLAG,1),('D_800C3E70',FINALFLAG,1),('D_800BEAC0',ENABLE,1))[kind]
            anchors[symbol]=address
            initial.update({address+i:initial[original+i]for i in range(width)})
        words=tuple(bound_blob(*payload(words,FN),anchors))
    m=(Oracle if plain else FastOracle)(words,c,initial);m.cut=cut;failure=None
    try:m.run()
    except(AccessBoundary,AssertionError,KeyError,ValueError,OverflowError)as e:failure=(type(e).__name__,str(e)[:800])
    if not plain:assert bytes(m.memory.cache)==wire(m.memory),'Snapshot cache differs from complete live memory'
    return m,failure

def state(m,f):
    return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,getattr(m,'fcsr',None),m.events,m.calls,m.trace,m.current_pc,m.delay_of,m.observations,m.root_writes,f)

def main():
    dest=O/'literal-v20.json';assert not dest.exists()and json.loads((O/'objects-v19.json').read_bytes())['passed']
    truth=struct.unpack('>176I',(O/'original-target.bin').read_bytes());fitted=tuple(bound_blob(*payload(O/'selected-v19-generated.o',FN),SYMBOLS));assert fitted==truth
    cache_checks=0
    for mutation in range(13):
        c=Case(seed=mutation,pattern=3 if mutation&1 else 1,mutation=mutation,enable=0)
        a,af=execute(truth,c,plain=True);b,bf=execute(truth,c);assert af is bf is None and state(a,af)==state(b,bf);cache_checks+=1
    chosen=(Case(pattern=0),Case(pattern=6,seed=0),Case(pattern=2,enable=255),Case(pattern=1,mutation=5),Case(pattern=5,mutation=6),Case(pattern=3,mutation=8))
    cuts=0;complete=0
    for c in chosen:
        m,f=execute(truth,c);assert f is None;total=m.all_accesses;complete+=1
        print('LITERAL CUTS',c.__dict__,total,flush=True)
        for cut in range(total+1):
            a,af=execute(truth,c,cut);b,bf=execute(fitted,c,cut);assert state(a,af)==state(b,bf),(c,cut)
            if cut<total:assert af and af[0]=='AccessBoundary';cuts+=1
    aliases=0;outcomes={}
    for phase,kind,delta,pattern in itertools.product((0,8),range(5),(-152,-136,-112,-108,-104,-100,-84,-80,-76,-52,-48,-24,0,8),(0,1)):
        c=Case(phase=phase,pattern=pattern,mutation=0)
        a,af=execute(O/'original-reference-v17.o',c,kind=kind,delta=delta);b,bf=execute(O/'selected-v19-generated.o',c,kind=kind,delta=delta)
        assert state(a,af)==state(b,bf),(phase,kind,delta,pattern)
        label='return'if af is None else af[0];outcomes[label]=outcomes.get(label,0)+1;aliases+=1
    row=dict(passed=True,selected_complete_runs=complete,snapshot_cache_independently_matches_plain_oracle_for_all13_provider_modes=cache_checks,fired_actual_access_cuts=cuts,original_fitted_complete_literal_states_equal=True,binary_actor_table_mask_start_final_enable_private_aliases=aliases,private_alias_outcomes=outcomes,all_private_aliases_binary_only=True,raw_private_stack_and_max_depth_spill_differ_explicitly=True,raw_full_fault_state_native_private_alias_hardware_parity_not_claimed=True,frame=136,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
