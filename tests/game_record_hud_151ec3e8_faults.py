"""Literal original/padded access cuts, sparse, alignment and private-alias prefixes."""
from pathlib import Path
import json,sys
from tools.experiments import game_record_hud_151ec3e8_match as p
from tools.tests import game_record_hud_151ec3e8_models as e
from tools.tests import test_game_actor_burst_consumer_match as fault
class Sparse(Exception):pass
class Literal(e.Machine):
    def get(self,a,n):
        if self.own_instruction and(n>1 and a%n or any(a+j not in self.memory for j in range(n))):raise Sparse('read',self.current_pc,a,n)
        return super().get(a,n)
    def put(self,a,v,n):
        if self.recording and self.own_instruction and(n>1 and a%n or any(a+j not in self.memory for j in range(n))):raise Sparse('store',self.current_pc,a,n)
        return super().put(a,v,n)
def complete(q):return q.memory,q.r,q.f,q.hi,q.lo,q.trace,q.calls,q.events,q.current_pc,q.delay_of,q.all_accesses,q.fcsr,q.condition,q.fp_events
def run(q):
    try:q.run();return None
    except(fault.AccessBoundary,Sparse,KeyError)as ex:return type(ex).__name__,ex.args
    except AssertionError as ex:
        assert ex.args and isinstance(ex.args[0],tuple)and ex.args[0][0]in('unowned jump','unmapped read','unmapped store'),ex;return 'edge',ex.args
def main():
    original,_,normal=e.streams();assert original==normal;cuts=sparse=extra=0
    for c in(e.Case(mode=1),e.Case(ramp=0),e.Case(state=1),e.Case(style=1,special=1,effects=7,phase=8),e.Case(style=5,ramp=255,phase_value=e.fp.bits(-4194303.5),effects=7),e.Case(style=3,pointer=e.SLOT-4,phase=8)):
        baseline=Literal(original,c).run()
        for cut in range(baseline.all_accesses+1):
            a,b=[Literal(w,c)for w in(original,normal)];a.cut=b.cut=cut;assert run(a)==run(b)and complete(a)==complete(b);cuts+=1
        for address,n in sorted({(address,n)for _,address,n,_ in baseline.trace}):
            a,b=[Literal(w,c)for w in(original,normal)];a.memory.pop(address,None);b.memory.pop(address,None);assert run(a)==run(b)and complete(a)==complete(b);sparse+=1
        for pointer in(e.BASE+2,e.STACK+c.phase-4,e.SLOT-4,e.RAMP-1):
            a,b=[Literal(w,c)for w in(original,normal)]
            for q in(a,b):q.r[4]=pointer
            assert run(a)==run(b)and complete(a)==complete(b);extra+=1
    exceptional=0
    for phase_value in(0x7fc12345,0x7fa12345,0x7f800000,0xff800000,0x7f7fffff,0xff7fffff,0x4f000000,0xcf000001):
        for progress in(0x7fc12345,0x7fa12345,0x7f800000,0xff800000,0x3f000000):
            for rm in range(4):
                c=e.Case(style=5,ramp=255,phase_value=phase_value,progress=progress,fcsr=rm);a,b=[Literal(w,c).run()for w in(original,normal)];assert complete(a)==complete(b)and(a.fcsr,a.condition,a.fp_events)==(b.fcsr,b.condition,b.fp_events);exceptional+=1
    row=dict(access_cut_pairs=cuts,sparse_pairs=sparse,additional_alignment_private_and_global_alias_pairs=extra,exceptional_literal_cases=exceptional,literal_every_memory_register_access_call_FP_status_and_PC_prefix_equal=True,raw_C_invalid_conversion_fault_private_alias_or_hardware_exception_claimed=False,source_installed=False,matching_credit=0);(p.O/'fault-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
