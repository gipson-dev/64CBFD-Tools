"""Literal word/order qualification for sparse, alignment and private alias prefixes."""
from pathlib import Path
import json,sys
from tools.experiments import game_display_list_resource_151ed90c_match as p
from tools.tests import game_display_list_resource_151ed90c_models as e
from tools.tests import test_game_actor_burst_consumer_match as fault
class Sparse(Exception):pass
class Literal(e.Machine):
    injection=None
    def hook(self,t):
        super().hook(t)
        if t==e.PARSE and self.injection is not None:
            address,value=self.injection;e.put(self.memory,address,value)
    def get(self,a,n):
        if self.own_instruction and(n>1 and a%n or any(a+j not in self.memory for j in range(n))):raise Sparse('read',self.current_pc,a,n)
        return super().get(a,n)
    def put(self,a,v,n):
        if self.recording and self.own_instruction and(n>1 and a%n or any(a+j not in self.memory for j in range(n))):raise Sparse('store',self.current_pc,a,n)
        return super().put(a,v,n)

def complete(q):return q.memory,q.r,q.f,q.hi,q.lo,q.trace,q.calls,q.events,q.current_pc,q.delay_of,q.all_accesses,q.fcsr,q.condition
def run(q):
    try:q.run();return None
    except(fault.AccessBoundary,Sparse,KeyError)as ex:return type(ex).__name__,ex.args
    except AssertionError as ex:
        assert ex.args and isinstance(ex.args[0],tuple)and ex.args[0][0]in('unowned jump','unmapped read','unmapped store'),ex;return 'edge',ex.args

def main():
    original,_,normal=e.streams();assert original==normal;cuts=sparse=extra=alias_faults=0
    for c in(e.Case(failure=0),e.Case(parse_status=1),e.Case(count=4,pattern=5),e.Case(count=3,failure=3,effects=8,phase=8),e.Case(count=4,effects=3,phase=8),e.Case(count=2,alias=2,pattern=4),e.Case(count=1,alias=3)):
        baseline=Literal(original,c).run()
        for cut in range(baseline.all_accesses+1):
            a,b=[Literal(w,c)for w in(original,normal)];a.cut=b.cut=cut;assert run(a)==run(b)and complete(a)==complete(b);cuts+=1
        for address,n in sorted({(address,n)for _,address,n,_ in baseline.trace}):
            a,b=[Literal(w,c)for w in(original,normal)];a.memory.pop(address,None);b.memory.pop(address,None);assert run(a)==run(b)and complete(a)==complete(b);sparse+=1
        for base,offset,value in((e.OWNER,0,e.STACK+c.phase-64),(e.OWNER,36,e.OWNER-0x3e0),(e.TABLES[0],0,e.SOURCES[0]+2)):
            a,b=[Literal(w,c)for w in(original,normal)]
            for q in(a,b):q.injection=(base+offset,value)
            outcome=run(a);assert outcome==run(b)and complete(a)==complete(b);extra+=1;alias_faults+=outcome is not None
    assert alias_faults>0
    row=dict(access_cut_pairs=cuts,sparse_pairs=sparse,additional_alignment_private_and_owner_alias_pairs=extra,alias_pairs_reaching_literal_faults=alias_faults,alias_injection_after_parser_publication=True,literal_every_memory_register_access_call_and_PC_prefix_equal=True,raw_C_invalid_bounds_fault_private_alias_or_hardware_exception_claimed=False,source_installed=False,matching_credit=0);(p.O/'fault-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
