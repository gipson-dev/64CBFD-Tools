"""Literal original/normalized access and sparse-storage boundaries."""
import json
from tools.tests import game_actor_corner_burst_1506e0ec_execution as e
from tools.experiments import game_actor_corner_burst_1506e0ec_match as p
from tools.tests.game_actor_corner_burst_1506e0ec_programs import streams
class Boundary(Exception):pass
class SparseFault(Exception):pass
class FaultOracle(e.Oracle):
    def access(self):
        if self.own_instruction:
            if self.all_accesses==self.cut:raise Boundary
            self.all_accesses+=1
    def get(self,address,size):
        if self.own_instruction and(address%size or not all(address+i in self.memory for i in range(size))):raise SparseFault(('R',address,size))
        return super().get(address,size)
    def put(self,address,value,size):
        if getattr(self,'recording',False)and self.own_instruction and(address%size or not all(address+i in self.memory for i in range(size))):raise SparseFault(('W',address,size))
        return super().put(address,value,size)
def run(machine):
    try:machine.run();return None
    except(Boundary,SparseFault)as exc:return type(exc).__name__,exc.args
def main():
    e.prepare();a,_,b=streams();cuts=sparse=0
    for case in(e.Case(gate=0),e.Case(effects=15,neg_clear=True),e.Case(connected=True,effects=7,fcsr=3,pattern=4)):
        base=FaultOracle(a,case).run()
        for cut in range(base.all_accesses+1):
            x,y=FaultOracle(a,case),FaultOracle(b,case);x.cut=y.cut=cut
            assert run(x)==run(y)and x.memory==y.memory and e.state(x)==e.state(y)and x.trace==y.trace;cuts+=1
        for address,size in sorted({(address,size)for kind,address,size,value in base.trace}):
            x,y=FaultOracle(a,case),FaultOracle(b,case);del x.memory[address];del y.memory[address]
            assert run(x)==run(y)and x.memory==y.memory and e.state(x)==e.state(y)and x.trace==y.trace;sparse+=1
    report=dict(normalized_original_access_cut_pairs=cuts,normalized_original_sparse_pairs=sparse,complete_literal_memory_registers_accesses_callbacks_and_modeled_FP_equal=True,raw_prefix_hardware_trap_or_timing_parity_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'fault-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
