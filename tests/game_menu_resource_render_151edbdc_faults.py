"""First-access cuts per instruction site, sparse faults and invalid guest aliases."""
from pathlib import Path
import json,sys
from tools.experiments import game_menu_resource_render_151edbdc_match as p
from tools.tests import game_menu_resource_render_151edbdc_models as e
from tools.tests import test_game_actor_burst_consumer_match as fault
class Sparse(Exception):pass
class Literal(e.Machine):
    injection=None
    def __init__(self,*args,**kwargs):super().__init__(*args,**kwargs);self.access_sites=[]
    def hook(self,t):
        super().hook(t)
        if t==e.UPDATE and self.injection is not None:e.put(self.memory,*self.injection)
    def get(self,a,n):
        if self.own_instruction and(n>1 and a%n or any(a+j not in self.memory for j in range(n))):raise Sparse('read',self.current_pc,a,n)
        v=super().get(a,n)
        if self.own_instruction:self.access_sites.append((self.current_pc,'read',n,a,self.all_accesses-1))
        return v
    def put(self,a,v,n):
        if self.recording and self.own_instruction and(n>1 and a%n or any(a+j not in self.memory for j in range(n))):raise Sparse('store',self.current_pc,a,n)
        super().put(a,v,n)
        if self.recording and self.own_instruction:self.access_sites.append((self.current_pc,'write',n,a,self.all_accesses-1))
def complete(q):return q.memory,q.r,q.f,q.hi,q.lo,q.trace,q.calls,q.events,q.current_pc,q.delay_of,q.all_accesses,q.fcsr,q.condition
def run(q):
    try:q.run();return None
    except(fault.AccessBoundary,Sparse,KeyError)as ex:return type(ex).__name__,ex.args
    except AssertionError as ex:
        assert ex.args and isinstance(ex.args[0],tuple)and ex.args[0][0]in('unowned jump','unmapped read','unmapped store'),ex;return 'edge',ex.args
def main():
    original,_,normal=e.streams();assert original==normal;cuts=sparse=extra=alias_faults=0;site_keys=set()
    for c in(e.Case(failure=1,count=4,countdown=1),e.Case(count=4,countdown=6,effects=63,phase=8),e.Case(selected=0,count=4,fx=e.fp.bits(.625))):
        baseline=Literal(original,c).run();first={}
        for row in baseline.access_sites:first.setdefault(row[:3],row)
        site_keys|=set(first)
        for _,_,n,address,cut in first.values():
            a,b=[Literal(w,c)for w in(original,normal)];a.cut=b.cut=cut;assert run(a)==run(b)and complete(a)==complete(b);cuts+=1
            a,b=[Literal(w,c)for w in(original,normal)];a.memory.pop(address,None);b.memory.pop(address,None);assert run(a)==run(b)and complete(a)==complete(b);sparse+=1
        if not c.failure:
            for address,value in((e.OWNERS[0]+36,e.NODES[0]+2),(e.OWNERS[0]+28,e.STACK+c.phase-32),(e.SELECT,e.OWNERS[0])):
                a,b=[Literal(w,c)for w in(original,normal)]
                for q in(a,b):q.injection=(address,value)
                outcome=run(a);assert outcome==run(b)and complete(a)==complete(b);alias_faults+=outcome is not None;extra+=1
    assert alias_faults>0
    row=dict(first_access_cut_pairs=cuts,sparse_pairs=sparse,distinct_target_access_instruction_sites=len(site_keys),every_dynamic_access_in_repeated_list_iterations_claimed=False,additional_alignment_private_and_bad_list_alias_pairs=extra,alias_pairs_reaching_literal_faults=alias_faults,injections_after_node_service_effects=True,literal_every_memory_register_access_call_and_PC_prefix_equal=True,raw_C_invalid_bounds_fault_private_alias_or_hardware_exception_claimed=False,source_installed=False,matching_credit=0);(p.O/'fault-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
