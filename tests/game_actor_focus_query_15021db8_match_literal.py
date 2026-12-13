"""Actual access cuts and explicit binary-only private-frame aliases."""
from tools.tests.game_actor_focus_query_15021db8_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
def execute(words,c,cut=None,alias=None):
    initial=fixture(c);m=Oracle(words,initial,c)
    if alias is not None:
        kind,delta=alias;p=U(STACK+c.phase+delta)
        if kind in range(4):m.r[4+kind]=p
        elif kind==4:put(m.memory,0x800C35C8+4*c.group,p)
        else:raise AssertionError(kind)
    m.cut=cut;failure=None
    try:m.run()
    except(AccessBoundary,AssertionError,KeyError,ValueError,OverflowError)as e:failure=(type(e).__name__,str(e)[:800])
    return m,failure
def state(m,f):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.fcsr,m.events,m.calls,m.trace,m.current_pc,m.delay_of,f)
def main():
    dest=O/'literal-v20.json';assert not dest.exists()and json.loads((O/'objects-v17.json').read_bytes())['passed']
    truth,_=roots();fitted=tuple(bound_blob(*payload(O/'selected-v17-generated.o',FN),SYMBOLS));assert truth==fitted
    chosen=(Case(enabled=0),Case(count=0),Case(count=1,selected=0,primary=254,reference=-128,height=-32768),Case(count=1,selected=0,fallback=254,reference=0,alias=5),Case(count=1,selected=0,fallback=254,reference=-128,height=-32768,alias=1),Case(count=1,selected=0,alias=1))
    cuts=0
    for c in chosen:
        m,error=execute(truth,c);assert error is None;total=m.all_accesses
        for cut in range(total+1):
            a,af=execute(truth,c,cut);b,bf=execute(fitted,c,cut);assert state(a,af)==state(b,bf),(c,cut)
            if cut<total:assert af and af[0]=='AccessBoundary';cuts+=1
    aliases=0;outcomes={}
    for phase,kind,delta,branch in itertools.product((0,8),range(5),range(-16,36,4),(0,1)):
        c=Case(count=1,selected=0,phase=phase,primary=0 if branch==0 else 255,fallback=0 if branch else 255,reference=0,height=-32768)
        a,af=execute(truth,c,alias=(kind,delta));b,bf=execute(fitted,c,alias=(kind,delta));assert state(a,af)==state(b,bf),(phase,kind,delta,branch)
        label='return'if af is None else af[0];outcomes[label]=outcomes.get(label,0)+1;aliases+=1
    row=dict(passed=True,selected_complete_runs=len(chosen),fired_actual_access_cuts=cuts,original_fitted_complete_literal_states_equal=True,binary_private_output_and_gate_aliases=aliases,private_alias_outcomes=outcomes,all_private_aliases_binary_only=True,raw_full_fault_state_native_private_alias_hardware_parity_not_claimed=True,frame=8,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
