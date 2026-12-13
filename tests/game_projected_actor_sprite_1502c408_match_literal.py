"""Literal fitted-state cuts and contrived binary-only private address aliases."""
from tools.tests.game_projected_actor_sprite_1502c408_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
class Literal(Oracle):
    special=False
    def hook(self,t):
        a=self.calls[-1][1];super().hook(t)
        if self.special and t==EMIT:
            # A bounded opaque leaf can write through its actual cursor argument.
            # With a contrived incoming private cursor this reaches the otherwise
            # dead signed-width fallback. This is not a valid native C alias claim.
            put(self.memory,a[0],0xDE000001);put(self.memory,a[0]+4,BASE)
def execute(words,c,cut=None,alias=None,special=False):
    initial=fixture(c)
    if alias is not None:
        kind,delta=alias;p=U(STACK+c.phase+delta)
        if kind=='table':
            initial.update({p+i:initial[TABLE+i]for i in range(70*4)})
            anchors=dict(SYMBOLS,D_8008CA4C=p);words=tuple(bound_blob(*payload(words,FN),anchors))
        else:assert kind=='cursor'
    m=Literal(words,c,initial);m.cut=cut;m.special=special
    if alias is not None and alias[0]=='cursor':m.r[4]=U(STACK+c.phase+alias[1])
    failure=None
    try:m.run()
    except(AccessBoundary,AssertionError,KeyError,ValueError,OverflowError)as e:failure=(type(e).__name__,str(e)[:800])
    return m,failure
def state(m,f):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,getattr(m,'fcsr',None),m.events,m.calls,m.trace,m.current_pc,m.delay_of,m.observations,m.packet_observations,m.root_writes,f)
def main():
    dest=O/'literal-v18.json';assert not dest.exists()and json.loads((O/'objects-v17.json').read_bytes())['passed'];truth=struct.unpack('>128I',(O/'original-target.bin').read_bytes());fitted=tuple(bound_blob(*payload(O/'selected-v17-generated.o',FN),SYMBOLS));assert fitted==truth
    chosen=(Case(gate=1),Case(alpha=0),Case(width=255,frame=-32768,asset=1,projection=3,mutation=1),Case(width=0,active=3,asset=2,projection=3),Case(width=128,frame=32767,projection=5),Case(width=127,projection=3,mutation=5),Case(width=255,projection=3,mutation=7))
    cuts=0;vis=set()
    for c in chosen:
        m,f=execute(truth,c);assert f is None;vis.update(m.visits);total=m.all_accesses;print('ACTUAL CUTS',c.__dict__,total,flush=True)
        for cut in range(total+1):
            a,af=execute(truth,c,cut);b,bf=execute(fitted,c,cut);assert state(a,af)==state(b,bf),(c,cut)
            if cut<total:assert af and af[0]=='AccessBoundary';cuts+=1
    aliases=0;outcomes={}
    for phase,kind,delta,alpha in itertools.product((0,8),('cursor','table'),range(-176,33,16),(0,255)):
        c=Case(phase=phase,alpha=alpha,projection=3);args=(kind,delta)
        left=O/'original-reference-v16.o'if kind=='table'else truth;right=O/'selected-v17-generated.o'if kind=='table'else fitted
        a,af=execute(left,c,alias=args);b,bf=execute(right,c,alias=args);assert state(a,af)==state(b,bf),(phase,kind,delta,alpha);vis.update(a.visits);label='return'if af is None else af[0];outcomes[label]=outcomes.get(label,0)+1;aliases+=1
    special=0
    for phase in(0,8):
        c=Case(phase=phase,projection=3);a,af=execute(truth,c,alias=('cursor',-80),special=True);b,bf=execute(fitted,c,alias=('cursor',-80),special=True);assert state(a,af)==state(b,bf);vis.update(a.visits);special+=1
    row=dict(passed=True,selected_complete_runs=len(chosen),fired_actual_instruction_memory_access_cuts=cuts,original_fitted_complete_literal_states_equal=True,binary_private_cursor_table_aliases=aliases,private_alias_outcomes=outcomes,bounded_opaque_emit_private_cursor_aliases=special,retail_words_visited_across_literal_cases=sum(ENTRY<=p<ENTRY+512 for p in vis),unvisited_retail_indices=[i for i in range(128)if ENTRY+4*i not in vis],all_five_original_helpers_connected=True,raw_private_fault_state_native_private_alias_FCSR_hardware_parity_not_claimed=True,extra_retail_private_memory_accesses_explicitly_qualified_only_in_fitted_binary=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
