"""Compare literal private state at actual memory cuts and deliberate binary aliases."""
from tools.tests.game_particle_preset_150b648c_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
class Literal(Oracle):
    attempted_memory=None
    def get(self,p,n):
        if getattr(self,'own_instruction',False):self.attempted_memory=('R',p,n)
        return super().get(p,n)
    def put(self,p,v,n):
        if getattr(self,'recording',False)and getattr(self,'own_instruction',False):self.attempted_memory=('W',p,n,v&((1<<(8*n))-1))
        return super().put(p,v,n)
def snapshot(m):return(state(m),m.all_accesses,m.visits,m.attempted_memory)
def outcome(words,c,cut=None):
    m=Literal(words,c);m.cut=cut
    try:m.run();name='return'
    except(AccessBoundary,AssertionError,KeyError,ValueError,ZeroDivisionError,OverflowError)as e:name=type(e).__name__
    return name,m
def main():
    dest=O/'literal-v17.json';assert not dest.exists()
    for n in('objects-v15b','model-v13','callers-v16'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    truth=struct.unpack('>148I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v11-owner.o',FN),SYMBOLS));fit=tuple(bound_blob(*payload(O/'selected-v15b-generated.o',FN),SYMBOLS));assert truth==raw==fit
    rows=[Case(p,17+p,phase,mode,1)for p,phase,mode in itertools.product((0,1,2),(0,8),(0,2))];cuts=0;seen=set()
    for c in rows:
        result,m=outcome(truth,c);assert result=='return';seen.update(m.visits)
        for cut in range(m.all_accesses):
            result,left=outcome(truth,c,cut);assert result=='AccessBoundary'
            for code in(raw,fit):
                other,right=outcome(code,c,cut);assert other==result and snapshot(left)==snapshot(right),(c,cut,result,other)
            cuts+=1
    groups={}
    groups['output-vs-private-packet']=[Case(p,31,phase,1,1,OUTPUT+112-48+offset)for p,phase,offset in itertools.product((0,1,2),(0,8),range(-64,65,8))]
    groups['global-vs-private-packet']=[Case(p,37,phase,1,1,at+112-48+offset)for p,phase,at,offset in itertools.product((0,1,2),(0,8),(0x8009FCCC,0x8009FC60,TABLE+22*4),(0,-4,-16))]
    groups['incoming-home-vs-global']=[Case(p,41,phase,1,1,at)for p,phase,at in itertools.product((0,1,2),(0,8),(0x8009FC60,0x8009FCCC,TABLE+22*4))]
    counts={}
    for name,selected in groups.items():
        for c in selected:
            result,left=outcome(truth,c);counts[result]=counts.get(result,0)+1;seen.update(left.visits)
            for code in(raw,fit):
                other,right=outcome(code,c);assert other==result and snapshot(left)==snapshot(right),(name,c,result,other)
    bad=list(fit);bad[1]+=4;a,left=outcome(truth,Case(),0);b,right=outcome(tuple(bad),Case(),0);assert a==b=='AccessBoundary'and left.attempted_memory!=right.attempted_memory and snapshot(left)!=snapshot(right)
    bad=list(fit);bad[0]=0x27BDFF88;a,left=outcome(truth,Case(),0);b,right=outcome(tuple(bad),Case(),0);assert a==b=='AccessBoundary'and snapshot(left)!=snapshot(right)
    assert set(range(ENTRY,ENTRY+592,4))<=seen
    row=dict(passed=True,selected_cases=len(rows),fired_actual_memory_access_cuts=cuts,binary_alias_cases=sum(map(len,groups.values())),alias_categories={n:len(v)for n,v in groups.items()},alias_outcomes=counts,all148_root_words_visited=True,original_raw_fitted_GP_FP_RAM_trace_call_access_attempt_states_literal_equal=True,actual_source_padding_bytes_preserved_in_guest=True,actual_first_access_address_and_wrong_frame_controls_effective=True,no_native_physical_stack_alias_hardware_FCSR_or_exception_claim=True,retained_software_assertions_not_hardware_faults=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
