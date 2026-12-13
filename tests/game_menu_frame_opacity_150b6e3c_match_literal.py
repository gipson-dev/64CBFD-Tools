"""Literal original/fitted fault states and bounded binary pointer aliases."""
from tools.tests.game_menu_frame_opacity_150b6e3c_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

class Literal(Oracle):
    attempted_memory=None
    def get(self,p,n):
        if getattr(self,'own_instruction',False):self.attempted_memory=('R',p,n)
        return super().get(p,n)
    def put(self,p,v,n):
        if getattr(self,'recording',False)and getattr(self,'own_instruction',False):self.attempted_memory=('W',p,n,v&((1<<(n*8))-1))
        return super().put(p,v,n)

def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.events,m.trace,m.all_accesses,m.visits,m.current_pc,m.delay_of,m.attempted_memory)

def outcome(words,c,cut=None):
    m=Literal(words,c);m.cut=cut
    try:m.run();result='return'
    except(AccessBoundary,AssertionError,KeyError,ValueError,ZeroDivisionError,OverflowError)as e:result=type(e).__name__
    return result,m

def main():
    dest=O/'literal-v21.json';assert not dest.exists()
    for n in('objects-v24','model-v17','callers-v19'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    truth=struct.unpack('>152I',(O/'original-target.bin').read_bytes());fit=tuple(bound_blob(*payload(O/'selected-v24-generated.o',FN),SYMBOLS));assert fit==truth
    rows=[Case(),Case(y=bits(169.),ticks=0),Case(y=bits(-1.),ticks=0),Case(cursor=32767,y=bits(140.),ticks=0,limit=0),Case(y=bits(140.),ticks=0,limit=255),Case(y=bits(140.),ticks=0,limit=1),Case(mode=1,y=bits(169.75),opacity=7),Case(mode=1,y=bits(170.25),opacity=255),Case(mode=2,y=bits(170.),opacity=255),Case(mode=3,y=bits(170.),opacity=255),Case(mode=2147483647,y=bits(170.),opacity=255),Case(mode=1,target=0,y=bits(0.)),Case(mode=1,target=171,y=bits(171.)),Case(mode=1,target=169,y=bits(169.)),Case(mode=1,gate=256,cursor=0),Case(mode=1,y=bits(9999.)),Case(mode=1,y=bits(-999.)),Case(ticks=-1,y=bits(202.)),Case(mode=1,y=bits(170.),ticks=0,opacity=255)]
    selected=[replace(c,seed=2*j+(phase==8),phase=phase)for j,c in enumerate(rows)for phase in(0,8)];cuts=0;visited=set()
    for c in selected:
        result,complete=outcome(truth,c);assert result=='return',(c,result);visited.update(complete.visits)
        for cut in range(complete.all_accesses):
            a,left=outcome(truth,c,cut);b,right=outcome(fit,c,cut);assert a==b=='AccessBoundary'and state(left)==state(right),(c,cut,a,b);cuts+=1
    aliases=[]
    for phase,offset,mode in itertools.product((0,8),(-256,-128,-64,-48,-16,0,16,64,128),(0,2)):
        aliases.append(replace(Case(mode=mode,y=bits(170.),opacity=255,seed=19),phase=phase,address=STACK+phase+offset))
    stack_count=len(aliases)
    for offset,mode in itertools.product((0,0x10,0x18,0x1C,0x20,0x24,0x28,0x2C,0x30,0x34,0x3C,0x40,0x44),(0,2)):
        aliases.append(Case(mode=mode,y=bits(170.),opacity=255,seed=23,address=TICKS-offset))
    tick_count=len(aliases)-stack_count
    for offset,mode in itertools.product((0,0x10,0x20,0x30,0x40,0x44),(0,2)):
        aliases.append(Case(mode=mode,y=bits(170.),opacity=255,seed=29,address=IMAGE-offset))
    asset_count=len(aliases)-stack_count-tick_count
    counts={}
    for c in aliases:
        a,left=outcome(truth,c);b,right=outcome(fit,c);assert a==b and state(left)==state(right),(c,a,b);counts[a]=counts.get(a,0)+1;visited.update(left.visits)
    assert visited==static_reachable(truth),('Literal ordinary/alias reachable-word coverage',sorted((p-ENTRY)//4 for p in static_reachable(truth)-visited))
    bad=list(fit);bad[0]+=4;a,left=outcome(truth,selected[0],0);b,right=outcome(bad,selected[0],0)
    assert a==b=='AccessBoundary'and left.attempted_memory!=right.attempted_memory and state(left)!=state(right),'Actual first-access address corruption must be observed'
    assert sum(counts.values())==len(aliases)==stack_count+tick_count+asset_count
    row=dict(passed=True,ordinary_selected_cases=len(selected),fired_actual_memory_access_cuts=cuts,literal_original_fitted_full_register_memory_access_and_fault_attempt_states_equal=True,raw_full_register_or_fault_state_identity_not_claimed=True,binary_alias_cases=len(aliases),binary_stack_aliases=stack_count,binary_global_tick_aliases=tick_count,binary_asset_aliases=asset_count,alias_outcomes=counts,retail_reachable_instructions_visited=len(visited),unreachable_duplicate_subtraction_indices=[22,84,139],all152_fitted_words_independently_equal_original=True,effective_first_access_address_mutation_control=True,zero_raw_and_retail_frame_and_no_SP_memory_accesses=True,binary_aliases_only_not_portable_native_aliasing_or_FCSR_hardware_claim=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
