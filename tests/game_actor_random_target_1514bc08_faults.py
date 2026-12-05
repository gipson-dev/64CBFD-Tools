"""Literal retail/normalized access and sparse boundaries, with guest aliases."""
import json
from tools.tests import game_actor_random_target_1514bc08_execution as e
from tools.experiments import game_actor_random_target_1514bc08_match as p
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
def state(m):return(m.r,m.f,m.fcsr,m.condition,m.hi,m.lo,m.calls,m.fp_events,m.trace,m.memory)
def run(m):
    try:m.run();return None
    except(Boundary,SparseFault,KeyError)as exc:return type(exc).__name__,exc.args
    except AssertionError as exc:
        assert exc.args and isinstance(exc.args[0],tuple)and exc.args[0][0]in('unmapped read','unmapped store'),exc
        return 'opaque sparse boundary',exc.args
def main():
    e.prepare();original,raw,normal=e.streams();cuts=sparse=0
    for c in(e.Case(),e.Case(mask=0),e.Case(choice=0,effects=15,phase=8),e.Case(state=e.ACTOR),e.Case(state=e.ACTOR+0x2c,effects=3),e.Case(state=e.STACK+64,effects=3),e.Case(exceptional=2)):
        memory=e.fixture(c)
        if c.state==e.STACK+64:
            for i in range(56):memory[c.state+i]=(i*17+165)&255
        base=FaultOracle(original,c,memory).run()
        for cut in range(base.all_accesses+1):
            a,b=FaultOracle(original,c,memory),FaultOracle(normal,c,memory);a.cut=b.cut=cut
            assert run(a)==run(b)and state(a)==state(b),('cut',c,cut);cuts+=1
        for address,n in sorted({(a,n)for kind,a,n,v in base.trace}):
            a,b=FaultOracle(original,c,memory),FaultOracle(normal,c,memory);del a.memory[address];del b.memory[address]
            assert run(a)==run(b)and state(a)==state(b),('sparse',c,address,n);sparse+=1
    row=dict(original_normalized_access_cut_pairs=cuts,original_normalized_sparse_pairs=sparse,literal_full_registers_memory_accesses_calls_FP_FCSR_and_condition_equal=True,guest_only_actor_state_overlap_and_incoming_home_aliases=True,raw_nan_payload_and_hardware_trap_prefix_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'fault-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
