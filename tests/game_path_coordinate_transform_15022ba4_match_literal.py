"""Fitted/original instruction-access prefixes and binary-only private aliases."""
from tools.tests.game_path_coordinate_transform_15022ba4_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
def execute(words,c,cut=None,alias=None):
    m=Oracle(words,c)
    if alias is not None:
        kind,delta=alias;p=U(STACK+c.phase+delta)
        if kind==0:put(m.memory,0x800C35C8+4*c.group,p)
        elif kind==1:put(m.memory,0x800C35F0+4*c.group,p)
        elif kind==2:put(m.memory,0x800C3868+120*c.group+4*c.selected,p)
        elif kind==3:put(m.memory,0x800C3778+120*c.group+4*c.selected,p)
        else:raise AssertionError(kind)
    m.cut=cut;failure=None
    try:m.run()
    except(AccessBoundary,AssertionError,KeyError,ValueError,OverflowError)as e:failure=(type(e).__name__,str(e)[:800])
    return m,failure
def state(m,f):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.fcsr,m.events,m.calls,m.trace,m.current_pc,m.delay_of,f)
def main():
    dest=O/'literal-v34.json';assert not dest.exists()and json.loads((O/'objects-v31.json').read_bytes())['passed'];truth=struct.unpack('>432I',(O/'original-target.bin').read_bytes());fitted=tuple(bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS));assert truth==fitted
    chosen=(Case(count=0),Case(kind=6,mode=0,origin=0),Case(kind=6,mode=1,mutation=2),Case(kind=7,origin=0),Case(kind=7,mutation=3,preferred=7),Case(kind=7,mutation=4,alias=1));cuts=0
    for c in chosen:
        m,failure=execute(truth,c);assert failure is None;total=m.all_accesses
        for cut in range(total+1):
            a,af=execute(truth,c,cut);b,bf=execute(fitted,c,cut);assert state(a,af)==state(b,bf),(c,cut)
            if cut<total:assert af and af[0]=='AccessBoundary';cuts+=1
    aliases=0;outcomes={}
    for phase,kind,delta,branch in itertools.product((0,8),range(4),range(-184,33,16),(6,7)):
        c=Case(count=1,selected=0,phase=phase,kind=branch,origin=0);a,af=execute(truth,c,alias=(kind,delta));b,bf=execute(fitted,c,alias=(kind,delta));assert state(a,af)==state(b,bf),(phase,kind,delta,branch);label='return'if af is None else af[0];outcomes[label]=outcomes.get(label,0)+1;aliases+=1
    row=dict(passed=True,selected_complete_runs=len(chosen),fired_actual_access_cuts=cuts,original_fitted_complete_literal_states_equal=True,binary_private_table_and_track_aliases=aliases,private_alias_outcomes=outcomes,all_private_aliases_binary_only=True,raw_full_fault_state_native_private_alias_hardware_parity_not_claimed=True,frame=184,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
