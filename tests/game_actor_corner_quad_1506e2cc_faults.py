"""Normalized literal boundaries; raw scheduled prefixes intentionally differ."""
from pathlib import Path
from tools.experiments import game_actor_corner_quad_1506e2cc_packet as target_packet
import json,sys
O=target_packet.OUT
from tools.tests.game_actor_corner_quad_1506e2cc_reference import *
class Boundary(Exception):pass
class SparseFault(Exception):pass
class FaultOracle(Oracle):
    def access(self):
        if self.own_instruction:
            if self.all_accesses==self.cut:raise Boundary
            self.all_accesses+=1
    def get(self,p,n):
        if self.own_instruction and(p%n or not all(p+i in self.memory for i in range(n))):raise SparseFault(('R',p,n))
        return super().get(p,n)
    def put(self,p,v,n):
        if getattr(self,'recording',False)and self.own_instruction and(p%n or not all(p+i in self.memory for i in range(n))):raise SparseFault(('W',p,n))
        return super().put(p,v,n)
def run(m):
    try:m.run();return None
    except(Boundary,SparseFault)as e:return type(e).__name__,e.args
def main():
    target_packet.prepare()
    a,_,b=streams();cuts=sparse=0
    for c in(Case(gate=0),Case(effects=15),Case(connected=True,effects=7,fcsr=3)):
        base=FaultOracle(a,c).run()
        for cut in range(base.all_accesses):
            x,y=FaultOracle(a,c),FaultOracle(b,c);x.cut=y.cut=cut
            assert run(x)==run(y)and x.memory==y.memory and state(x)==state(y)and x.trace==y.trace;cuts+=1
        for p,n in sorted({(p,n)for k,p,n,v in base.trace}):
            x,y=FaultOracle(a,c),FaultOracle(b,c);del x.memory[p];del y.memory[p]
            assert run(x)==run(y)and x.memory==y.memory and state(x)==state(y)and x.trace==y.trace;sparse+=1
    q=dict(normalized_original_access_cut_pairs=cuts,normalized_original_sparse_pairs=sparse,
      complete_literal_memory_registers_accesses_callbacks_and_modeled_FP_environment_equal=True,
      raw_scheduled_prefix_fault_or_unmasked_hardware_trap_parity_claimed=False,matching_credit=0)
    (O/'faults.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
