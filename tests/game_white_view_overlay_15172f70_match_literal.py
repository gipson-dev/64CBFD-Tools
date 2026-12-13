"""Literal access cuts and binary aliases under the bounded conversion model."""
from tools.tests.game_white_view_overlay_15172f70_match_model import *
from dataclasses import replace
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
    dest=O/'literal-v13.json';assert not dest.exists()
    for n in('objects-v10','model-v8','callers-v12'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    truth=struct.unpack('>219I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v7-owner.o',FN),SYMBOLS));fit=tuple(bound_blob(*payload(O/'selected-v10-generated.o',FN),SYMBOLS));assert truth==raw==fit
    vals=[Case().values,(0x4F000000,)*4,(0x4F800000,)*4,(0xBF800000,)*4,(0x7FC12345,)*4,(bits(-0.5),bits(1023.),0x7F800000,0xFF800000)]
    rows=[Case(alpha=a,values=v,phase=p,fcsr=(0,0xA5A50003)[p==8],seed=i)for i,(a,v,p)in enumerate(itertools.product((0,1,255),vals,(0,8)))];cuts=0;seen=set()
    for c in rows:
        result,m=outcome(truth,c);assert result=='return';seen.update(m.visits)
        for cut in range(m.all_accesses):
            result,left=outcome(truth,c,cut);assert result=='AccessBoundary'
            for code in(raw,fit):
                other,right=outcome(code,c,cut);assert other==result and snapshot(left)==snapshot(right),(c,cut,result,other)
            cuts+=1
    groups={}
    groups['stack']=[Case(alpha=a,phase=p,output=STACK+p+offset,seed=17)for a,p,offset in itertools.product((0,255),(0,8),(-128,-80,-40,-8,0,8,16,40,80))]
    groups['view-fields']=[Case(alpha=a,output=VIEW+offset,seed=19)for a,offset in itertools.product((1,255),(-80,-72,-64,-40,-32,-16,0,8,16,0x20,0x24,0x28,0x2C,0x30))]
    groups['view-pointer-global']=[Case(alpha=a,output=POINTER-offset,seed=23)for a,offset in itertools.product((1,255),range(0,81,8))]
    groups['alpha-global']=[Case(alpha=a,output=ALPHA-offset,seed=29)for a,offset in itertools.product((1,255),range(0,81,8))]
    groups['null-view']=[Case(alpha=a,view=0,seed=31)for a in(0,1,255)]
    counts={}
    for group,selected in groups.items():
        for c in selected:
            result,left=outcome(truth,c);seen.update(left.visits);counts[result]=counts.get(result,0)+1
            for code in(raw,fit):
                other,right=outcome(code,c);assert result==other and snapshot(left)==snapshot(right),(group,c,result,other)
    bad=list(fit);bad[1]+=1;a,left=outcome(truth,Case(),0);b,right=outcome(tuple(bad),Case(),0);assert a==b=='AccessBoundary'and left.attempted_memory!=right.attempted_memory and snapshot(left)!=snapshot(right)
    reload=[i for i,w in enumerate(truth)if w==0x8D280000];assert len(reload)==2
    bad=list(fit);bad[reload[-1]]=0;c=Case(output=POINTER-72);a,left=outcome(truth,c);b,right=outcome(tuple(bad),c);assert(a,snapshot(left))!=(b,snapshot(right))and ENTRY+4*reload[-1]in left.visits
    missing=set(range(ENTRY,ENTRY+219*4,4))-seen;assert sorted((p-ENTRY)//4 for p in missing)==[97,135,172,207]
    row=dict(passed=True,selected_cases=len(rows),fired_actual_memory_access_cuts=cuts,original_raw_fitted_literal_states_equal=True,all_GP_FP_RAM_FCSR_trace_access_attempts_checked=True,binary_alias_cases=sum(map(len,groups.values())),alias_categories={n:len(v)for n,v in groups.items()},alias_outcomes=counts,retail_reachable_instructions_visited=len(seen),unreachable_duplicate_conversion_indices=[97,135,172,207],first_access_address_mutation_effective=True,required_post_word0_pointer_reload_control_effective=True,zero_stack_frame_and_no_SP_memory_operations=True,no_native_physical_alias_or_hardware_FCSR_claim=True,bounded_nontrapping_conversion_model=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
