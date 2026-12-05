"""Literal original/normalized instruction-fault and private-alias prefixes."""
from pathlib import Path
import json,struct,sys
from tools.experiments import game_linked_emitter_150faaec_match as p
R,O=p.R,p.O
from tools.tests import game_linked_emitter_150faaec_models as e
from tools.tests import test_game_actor_burst_consumer_match as faults
class SparseFault(Exception):pass
class Literal(e.Oracle):
    def get(self,address,size):
        if self.own_instruction:
            if size>1 and address%size:raise SparseFault('alignment-read',self.current_pc,address,size)
            if any(address+j not in self.memory for j in range(size)):raise SparseFault('sparse-read',self.current_pc,address,size)
        return super().get(address,size)
    def put(self,address,value,size):
        if self.recording and self.own_instruction:
            if size>1 and address%size:raise SparseFault('alignment-store',self.current_pc,address,size)
            if any(address+j not in self.memory for j in range(size)):raise SparseFault('sparse-store',self.current_pc,address,size)
        return super().put(address,value,size)
def state(q):return q.memory,q.r,q.f,q.hi,q.lo,q.fcsr,q.condition,q.calls,q.physical_calls,q.trace,q.events,q.current_pc,q.delay_of,q.all_accesses
def run(q):
    try:q.run();return None
    except(faults.AccessBoundary,SparseFault,KeyError)as ex:return type(ex).__name__,ex.args
    except AssertionError as ex:
        assert ex.args and (ex.args[0]=='Unreachable zero divisor'or isinstance(ex.args[0],tuple)and ex.args[0][0]in('unowned jump','unmapped read','unmapped store')),ex
        return 'guest-edge',ex.args
def main():
    e.prepare_fp();blob,refs=p.payload(p.O/'selected-generated.o',p.FN);normal=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>126I',(p.O/'original-target.bin').read_bytes());assert original==normal
    cuts=sparse=extra=0
    for seed,acc,effects,rm,phase in[(0,0.,0,0,0),(3,1.,1,1,8),(5,2.125,3,2,0),(7,3.875,1,3,8)]:
        c=e.Case(acc,seed,effects,rm,phase);base=Literal(original,c).run()
        for cut in range(base.all_accesses+1):
            a,b=[Literal(w,c)for w in(original,normal)];a.cut=b.cut=cut;assert run(a)==run(b)and state(a)==state(b);cuts+=1
        for address,n in sorted({(address,n)for _,address,n,_ in base.trace}):
            a,b=[Literal(w,c)for w in(original,normal)];a.memory.pop(address,None);b.memory.pop(address,None);assert run(a)==run(b)and state(a)==state(b);sparse+=1
        for label in('descriptor-output-alias','private-vector-descriptor','misaligned-record','saved-return-alias'):
            a,b=[Literal(w,c)for w in(original,normal)]
            for q in(a,b):
                if label=='misaligned-record':q.r[4]=e.RECORD+2
                elif label=='private-vector-descriptor':e.put(q.memory,e.RECORD+40,e.STACK+phase-28)
                elif label=='saved-return-alias':q.r[4]=e.STACK+phase-176+0x74-0x30
                else:e.put(q.memory,e.RECORD+40,e.RECORD+44)
            assert run(a)==run(b)and state(a)==state(b);extra+=1
    exceptional=0
    for field in(e.RECORD+48,e.BASE,e.SPREAD,e.STEP,e.SCALES):
        for value in(0x80000000,1,0x7f7fffff,0x7f800000,0x7fc12345,0x7fa12345):
            for rm in range(4):
                for phase in(0,8):
                    c=e.Case(2.125,3,2,rm,phase);a,b=[Literal(w,c)for w in(original,normal)]
                    for q in(a,b):e.put(q.memory,field,value)
                    assert run(a)==run(b)and state(a)==state(b);exceptional+=1
    row=dict(exceptional_IEEE_literal_cases=exceptional,exceptional_IEEE_literal_executions=exceptional*2,original_normalized_access_cut_pairs=cuts,original_normalized_sparse_pairs=sparse,additional_guest_alias_alignment_pairs=extra,all_literal_memory_register_access_call_FP_status_PC_prefix_states_equal=True,raw_C_fault_private_alias_hardware_exception_claimed=False,source_installed=False,matching_credit=0)
    (p.O/'fault-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
