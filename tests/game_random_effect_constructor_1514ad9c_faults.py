"""Literal retail/normalized access and sparse boundaries, with guest aliases."""
import json
from tools.tests import game_random_effect_constructor_1514ad9c_execution as e
from tools.experiments import game_random_effect_constructor_1514ad9c_match as p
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
def state(m):return(m.r,m.f,m.fcsr,m.condition,m.hi,m.lo,m.calls,m.packets,m.fp_events,m.trace,m.memory)
def run(m):
    try:m.run();return None
    except(Boundary,SparseFault,KeyError)as exc:return type(exc).__name__,exc.args
    except AssertionError as exc:
        assert exc.args and isinstance(exc.args[0],tuple)and exc.args[0][0]in('unmapped read','unmapped store'),exc
        return 'opaque sparse boundary',exc.args
def main():
    e.prepare();original,raw,normal=e.streams();cuts=sparse=0
    for c in(e.Case(),e.Case(effects=15,phase=8),e.Case(position=e.STACK+8,effects=3),e.Case(position=e.STACK-72),e.Case(exceptional=2),e.Case(position=e.POSITION+4),e.Case(opacity=0xffffffff)):
        memory=e.fixture(c)
        base=FaultOracle(original,c,memory).run()
        for cut in range(base.all_accesses+1):
            a,b=FaultOracle(original,c,memory),FaultOracle(normal,c,memory);a.cut=b.cut=cut
            assert run(a)==run(b)and state(a)==state(b),('cut',c,cut);cuts+=1
        for address,n in sorted({(a,n)for kind,a,n,v in base.trace}):
            a,b=FaultOracle(original,c,memory),FaultOracle(normal,c,memory);del a.memory[address];del b.memory[address]
            assert run(a)==run(b)and state(a)==state(b),('sparse',c,address,n);sparse+=1
    row=dict(original_normalized_access_cut_pairs=cuts,original_normalized_sparse_pairs=sparse,literal_full_registers_memory_accesses_calls_FP_FCSR_and_condition_equal=True,guest_only_position_descriptor_and_incoming_home_aliases=True,hardware_trap_prefix_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'fault-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
