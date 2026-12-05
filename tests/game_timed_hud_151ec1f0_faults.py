"""Literal original/padded access cuts, sparse, alignment and private-alias prefixes."""
from pathlib import Path
import json,sys
from tools.experiments import game_timed_hud_151ec1f0_match as p
from tools.tests import game_timed_hud_151ec1f0_models as e
from tools.tests import test_game_actor_burst_consumer_match as fault
class Sparse(Exception):pass
class Literal(e.Machine):
    def get(self,a,n):
        if self.own_instruction and(n>1 and a%n or any(a+j not in self.memory for j in range(n))):raise Sparse('read',self.current_pc,a,n)
        return super().get(a,n)
    def put(self,a,v,n):
        if self.recording and self.own_instruction and(n>1 and a%n or any(a+j not in self.memory for j in range(n))):raise Sparse('store',self.current_pc,a,n)
        return super().put(a,v,n)
def complete(q):return q.memory,q.r,q.f,q.hi,q.lo,q.trace,q.calls,q.events,q.current_pc,q.delay_of,q.all_accesses
def run(q):
    try:q.run();return None
    except(fault.AccessBoundary,Sparse,KeyError)as ex:return type(ex).__name__,ex.args
    except AssertionError as ex:
        assert ex.args and isinstance(ex.args[0],tuple)and ex.args[0][0]in('unowned jump','unmapped read','unmapped store'),ex;return 'edge',ex.args
def main():
    original,_,normal=e.streams();assert original==normal;cuts=sparse=extra=0
    for c in(e.Case(scene=0x21),e.Case(timer=0,counter=490),e.Case(timer=31,counter=475,level=255,effects=3,alias=2,phase=8),e.Case(timer=301,counter=0x80000000,effects=1,alias=1),e.Case(timer=429,counter=0xffffffff,alias=4,phase=8)):
        baseline=Literal(original,c).run()
        for cut in range(baseline.all_accesses+1):
            a,b=[Literal(w,c)for w in(original,normal)];a.cut=b.cut=cut;assert run(a)==run(b)and complete(a)==complete(b);cuts+=1
        for address,n in sorted({(address,n)for _,address,n,_ in baseline.trace}):
            a,b=[Literal(w,c)for w in(original,normal)];a.memory.pop(address,None);b.memory.pop(address,None);assert run(a)==run(b)and complete(a)==complete(b);sparse+=1
        for pointer in(e.BASE+2,e.STACK+c.phase-4,e.COUNTER-4,e.LEVEL-1):
            a,b=[Literal(w,c)for w in(original,normal)]
            for q in(a,b):q.r[4]=pointer
            assert run(a)==run(b)and complete(a)==complete(b);extra+=1
    row=dict(access_cut_pairs=cuts,sparse_pairs=sparse,additional_alignment_private_and_global_alias_pairs=extra,literal_every_memory_register_access_call_and_PC_prefix_equal=True,raw_C_fault_or_private_alias_or_hardware_exception_claimed=False,source_installed=False,matching_credit=0);(p.O/'fault-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
