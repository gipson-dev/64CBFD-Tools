"""Literal retail/normalized access cuts; raw interrupted reordering is excluded."""
import json
from tools.tests import game_actor_hit_provider_151beee0_execution as e
from tools.experiments import game_actor_hit_provider_151beee0_match as p
class Boundary(Exception):pass
class SparseFault(Exception):pass
class FaultOracle(e.Oracle):
    def access(self):
        if self.own_instruction:
            if self.all_accesses==self.cut:raise Boundary
            self.all_accesses+=1
    def get(self,a,n):
        if self.own_instruction and(not all(a+i in self.memory for i in range(n))or n in(2,4,8)and a%n):raise SparseFault(('R',a,n))
        return super().get(a,n)
    def put(self,a,v,n):
        if getattr(self,'recording',False)and self.own_instruction and(not all(a+i in self.memory for i in range(n))or n in(2,4,8)and a%n):raise SparseFault(('W',a,n))
        return super().put(a,v,n)
def state(m):return(m.r,m.f,m.fcsr,m.condition,m.hi,m.lo,m.calls,m.packets,m.trace,m.memory)
def run(m):
    try:m.run();return None
    except(Boundary,SparseFault,KeyError)as exc:return type(exc).__name__,exc.args
    except AssertionError as exc:
        assert exc.args and isinstance(exc.args[0],tuple)and exc.args[0][0]in('unmapped read','unmapped store'),exc
        return 'opaque sparse boundary',exc.args
def main():
    e.prepare();original,raw,normal=e.streams();cuts=sparse=0
    for c in(e.Case(mode=255,position=0),e.Case(outcome=0),e.Case(flag=255,connected=True,effects=7),e.Case(mode=2,scene=0,connected=True)):
        base=FaultOracle(original,c).run()
        for cut in range(base.all_accesses+1):
            a,b=FaultOracle(original,c),FaultOracle(normal,c);a.cut=b.cut=cut
            assert run(a)==run(b)and state(a)==state(b),('cut',c,cut);cuts+=1
        for address,size in sorted({(a,n)for kind,a,n,v in base.trace}):
            a,b=FaultOracle(original,c),FaultOracle(normal,c);del a.memory[address];del b.memory[address]
            assert run(a)==run(b)and state(a)==state(b),('sparse',c,address,size);sparse+=1
    row=dict(original_normalized_access_cut_pairs=cuts,original_normalized_sparse_pairs=sparse,complete_literal_registers_FP_memory_traces_callbacks_equal=True,raw_interrupted_private_store_states_not_equated=True,portable_C_fault_or_hardware_trap_timing_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'fault-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
