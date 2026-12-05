"""Literal normalized first-access cuts, sparse bytes and invalid guest-only homes."""
from pathlib import Path
import json,sys
from tools.experiments import game_actor_trail_update_151b65d4_match as p
from tools.tests import game_actor_trail_update_151b65d4_models as g
from tools.tests import test_game_actor_burst_consumer_match as fault
class Sparse(Exception):pass
class Literal(g.Machine):
    injection=None
    def __init__(self,*args,**kwargs):super().__init__(*args,**kwargs);self.access_sites=[]
    def hook(self,t):
        super().hook(t)
        if self.injection is not None:g.put(self.memory,*self.injection)
    def get(self,a,n):
        if self.own_instruction and(n>1 and a%n or any(a+j not in self.memory for j in range(n))):raise Sparse('read',self.current_pc,a,n)
        v=super().get(a,n)
        if self.own_instruction:self.access_sites.append((self.current_pc,'read',n,a,self.all_accesses-1))
        return v
    def put(self,a,v,n):
        if self.recording and self.own_instruction and(n>1 and a%n or any(a+j not in self.memory for j in range(n))):raise Sparse('store',self.current_pc,a,n)
        super().put(a,v,n)
        if self.recording and self.own_instruction:self.access_sites.append((self.current_pc,'write',n,a,self.all_accesses-1))
def state(q):return q.memory,q.r,q.f,q.hi,q.lo,q.trace,q.calls,q.observations,q.fp_ops,q.current_pc,q.delay_of,q.all_accesses,q.fcsr,q.condition
def run(q):
    try:q.run();return None
    except(fault.AccessBoundary,Sparse,KeyError)as ex:return type(ex).__name__,ex.args
    except AssertionError as ex:
        assert ex.args and isinstance(ex.args[0],tuple)and ex.args[0][0]in('unowned jump','unmapped read','unmapped store'),ex
        return 'edge',ex.args
def main():
    original,_,normal=g.streams();assert original==normal;cuts=sparse=aliases=faults=0;sites=set()
    for c in(g.Case(),g.Case(fraction=g.bits(7.),texture=g.bits(65537.),mutation=3,phase=8,capacity=8,head=7,tail=0,count=7),g.Case(active=0),g.Case(actor_identity=36)):
        baseline=Literal(original,c).run();first={}
        for row in baseline.access_sites:first.setdefault(row[:3],row)
        sites|=set(first)
        for _,_,n,address,cut in first.values():
            a,b=[Literal(w,c)for w in(original,normal)];a.cut=b.cut=cut;assert run(a)==run(b)and state(a)==state(b);cuts+=1
            a,b=[Literal(w,c)for w in(original,normal)];a.memory.pop(address,None);b.memory.pop(address,None);assert run(a)==run(b)and state(a)==state(b);sparse+=1
        for off,value in((180,0),(176,g.RECORDS+2),(184,g.OWNER+2)):
            a,b=[Literal(w,c)for w in(original,normal)]
            for q in(a,b):q.injection=(g.home(c)-184+off,value)
            outcome=run(a);assert outcome==run(b)and state(a)==state(b);aliases+=1;faults+=outcome is not None
    assert faults>0
    row=dict(first_access_cut_pairs=cuts,sparse_pairs=sparse,distinct_instruction_sites=len(sites),invalid_guest_saved_home_pairs=aliases,alias_pairs_reaching_faults=faults,paired_FPR_eight_byte_accesses_included=True,literal_normalized_memory_register_PC_and_FP_prefixes_equal=True,all_dynamic_access_cuts_claimed=False,raw_C_invalid_alias_fault_order_or_hardware_FP_acceptance_claimed=False,source_installed=False,matching_credit=0);(p.O/'fault-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
