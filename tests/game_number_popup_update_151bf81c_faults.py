"""Literal retail/normalized instruction access cuts and sparse memory faults."""
import json
from tools.tests import game_number_popup_update_151bf81c_execution as e
from tools.experiments import game_number_popup_update_151bf81c_match as p

class Boundary(Exception): pass
class SparseFault(Exception): pass

class FaultOracle(e.Oracle):
    def access(self):
        if self.own_instruction:
            if self.all_accesses == self.cut: raise Boundary
            self.all_accesses += 1
    def get(self,address,size):
        if self.own_instruction and (address%size or not all(address+i in self.memory for i in range(size))):
            raise SparseFault(('R',address,size))
        return super().get(address,size)
    def put(self,address,value,size):
        if getattr(self,'recording',False) and self.own_instruction and (address%size or not all(address+i in self.memory for i in range(size))):
            raise SparseFault(('W',address,size))
        return super().put(address,value,size)

def state(m):
    return (m.r,m.f,m.fcsr,m.condition,m.hi,m.lo,m.calls,m.call_observations,m.fp)

def run(m):
    try: m.run(); return None
    except (Boundary,SparseFault,KeyError) as exc: return type(exc).__name__,exc.args
    except AssertionError as exc:
        assert exc.args and isinstance(exc.args[0],tuple) and exc.args[0][0] in ('unmapped read','unmapped store'),exc
        return 'opaque home sparse boundary',exc.args

def main():
    e.prepare(); original,raw,normal=e.streams(); cuts=sparse=0; private=set(); public=set()
    for case in(e.Case(busy=1),e.Case(connected=True,started=0,height=e.bits(110.)),e.Case(height=e.bits(15.),effects=15),e.Case(height=e.bits(55.),alias=2)):
        base=FaultOracle(original,case).run()
        for cut in range(base.all_accesses+1):
            a,b=FaultOracle(original,case),FaultOracle(raw,case);a.cut=b.cut=cut
            assert run(a)==run(b) and a.memory==b.memory and state(a)==state(b) and a.trace==b.trace,('cut',case,cut)
            cuts+=1
        for address,size in sorted({(address,size) for kind,address,size,value in base.trace}):
            a,b=FaultOracle(original,case),FaultOracle(raw,case)
            del a.memory[address];del b.memory[address]
            assert run(a)==run(b) and a.memory==b.memory and state(a)==state(b) and a.trace==b.trace,('sparse',case,address,size)
            (private if e.STACK+case.phase-2048<=address<e.STACK+case.phase+512 else public).add((address,size))
            sparse+=1
    report=dict(original_raw_access_cut_pairs=cuts,original_raw_sparse_pairs=sparse,private_frame_locations=len(private),public_locations=len(public),complete_literal_registers_FP_memory_traces_callbacks_equal=True,raw_direct_interrupted_states_qualified=True,portable_C_fault_or_hardware_trap_timing_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'fault-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)

if __name__=='__main__':main()
