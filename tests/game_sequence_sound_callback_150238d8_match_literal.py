"""Actual instruction-access cuts and private aliases for the fitted binary."""
from tools.tests.game_sequence_sound_callback_150238d8_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
def execute(words,c,cut=None,alias=None):
    args=list(arguments(c));initial=fixture(c)
    if alias is not None:
        kind,delta=alias;p=U(STACK+c.phase+delta)
        if kind==0:args[0]=p
        elif kind==1:put(initial,RECORD+24,p)
        elif kind==2:args[2]=p
        elif kind==3:args[6]=p
        elif kind==4:put(initial,TABLE+4*c.group,p)
        else:raise AssertionError(kind)
    m=Oracle(words,c,initial,args=args);m.cut=cut;failure=None
    try:m.run()
    except(AccessBoundary,AssertionError,KeyError,ValueError,OverflowError)as e:failure=(type(e).__name__,str(e)[:800])
    return m,failure
def state(m,f):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,getattr(m,'fcsr',None),m.events,m.calls,m.trace,m.current_pc,m.delay_of,f)
def main():
    dest=O/'literal-v20.json';assert not dest.exists()and json.loads((O/'objects-v14.json').read_bytes())['passed'];truth=struct.unpack('>182I',(O/'original-target.bin').read_bytes());fitted=tuple(bound_blob(*payload(O/'selected-v14-generated.o',FN),SYMBOLS));assert fitted==truth
    chosen=(Case(stop=1,current=10,end=10),Case(flags=128),Case(generation=4),Case(table=0),Case(remaining=65535),Case(remaining=1,step=-65536,fadeout=30),Case(remaining=5,fadeout=30),Case(remaining=100,fadein=30),Case(fading=1,rate=0),Case(fading=1,rate=128),Case(remaining=0,step=-65536,fadeout=30));cuts=0
    for c in chosen:
        m,f=execute(truth,c);assert f is None;total=m.all_accesses
        for cut in range(total+1):
            a,af=execute(truth,c,cut);b,bf=execute(fitted,c,cut);assert state(a,af)==state(b,bf),(c,cut)
            if cut<total:assert af and af[0]=='AccessBoundary';cuts+=1
    aliases=0;outcomes={}
    for phase,kind,delta,branch in itertools.product((0,8),range(5),range(-24,33,8),(0,1)):
        c=Case(phase=phase,stop=branch,current=10,end=10,channel=0);a,af=execute(truth,c,alias=(kind,delta));b,bf=execute(fitted,c,alias=(kind,delta));assert state(a,af)==state(b,bf),(phase,kind,delta,branch);label='return'if af is None else af[0];outcomes[label]=outcomes.get(label,0)+1;aliases+=1
    row=dict(passed=True,selected_complete_runs=len(chosen),fired_actual_access_cuts=cuts,original_fitted_complete_literal_states_equal=True,binary_private_record_state_volume_sound_table_aliases=aliases,private_alias_outcomes=outcomes,all_private_aliases_binary_only=True,raw_full_fault_state_native_private_alias_hardware_parity_not_claimed=True,frame=24,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
