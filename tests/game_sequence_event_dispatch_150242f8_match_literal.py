"""Every instruction access cut and original/fitted private pointer aliases."""
from tools.tests.game_sequence_event_dispatch_150242f8_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

def execute(words,c,cut=None,alias=None):
    initial=fixture(c)
    if alias is not None:
        kind,delta=alias;p=U(STACK+c.phase+delta)
        if kind==0:put(initial,TABLE+120*c.group,p)
        elif kind==1:put(initial,QUEUE,p)
        elif kind==2:put(initial,COUNT_TABLE+4*c.group,p)
        else:raise AssertionError(kind)
    m=Oracle(words,c,initial);m.cut=cut;failure=None
    try:m.run()
    except(AccessBoundary,AssertionError,KeyError,ValueError,OverflowError)as e:failure=(type(e).__name__,str(e)[:800])
    return m,failure

def state(m,f):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,getattr(m,'fcsr',None),m.events,m.calls,m.trace,m.current_pc,m.delay_of,m.dispatch_observations,m.root_writes,f)

def main():
    dest=O/'literal-v23.json';assert not dest.exists()and json.loads((O/'objects-v22.json').read_bytes())['passed'];truth=struct.unpack('>197I',(O/'original-target.bin').read_bytes());fitted=tuple(bound_blob(*payload(O/'selected-v22-generated.o',FN),SYMBOLS));assert fitted==truth
    chosen=(Case(inhibit=2),Case(enabled=0),Case(capacity=0),Case(channels=0),Case(null=1,channels=1),Case(current=3,previous=3,channels=1),Case(count=4,channels=1),Case(current=-1,channels=1),Case(pass_=0,channels=1,capacity=1,mutation=1),Case(pass_=1,channels=1,capacity=1,pattern=3,mutation=5),Case(channels=1,count=5,capacity=20))
    cuts=0
    for c in chosen:
        m,f=execute(truth,c);assert f is None;total=m.all_accesses
        for cut in range(total+1):
            a,af=execute(truth,c,cut);b,bf=execute(fitted,c,cut);assert state(a,af)==state(b,bf),(c,cut)
            if cut<total:assert af and af[0]=='AccessBoundary';cuts+=1
    aliases=0;outcomes={}
    for phase,kind,delta,pass_ in itertools.product((0,8),range(3),range(-160,33,16),(0,1)):
        c=Case(phase=phase,pass_=pass_,channels=1,capacity=1);a,af=execute(truth,c,alias=(kind,delta));b,bf=execute(fitted,c,alias=(kind,delta));assert state(a,af)==state(b,bf),(phase,kind,delta,pass_);label='return'if af is None else af[0];outcomes[label]=outcomes.get(label,0)+1;aliases+=1
    row=dict(passed=True,selected_complete_runs=len(chosen),fired_actual_access_cuts=cuts,original_fitted_complete_literal_states_equal=True,binary_private_stream_queue_count_table_aliases=aliases,private_alias_outcomes=outcomes,all_private_aliases_binary_only=True,raw_full_fault_state_native_private_alias_hardware_parity_not_claimed=True,frame=152,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
