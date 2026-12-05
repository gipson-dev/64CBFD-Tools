"""Literal original/normalized first-site cuts, sparse accesses and invalid guest aliases."""
from pathlib import Path
import json,sys
from tools.experiments import game_trail_history_update_151b7998_match as p
from tools.tests import game_trail_history_update_151b7998_models as g
from tools.tests import test_game_actor_burst_consumer_match as fault
class Sparse(Exception):pass
class Literal(g.Machine):
    def __init__(self,*args,**kwargs):super().__init__(*args,**kwargs);self.access_sites=[]
    def execute(self,w):
        if w>>26 in(53,61):
            address=g.U(self.r[w>>21&31]+(((w&65535)^32768)-32768))
            if address%8:raise Sparse('unaligned-paired-FPR',self.current_pc,address,8)
        super().execute(w)
    def get(self,a,n):
        if self.own_instruction and(n>1 and a%n or any(a+j not in self.memory for j in range(n))):raise Sparse('read',self.current_pc,a,n)
        v=super().get(a,n)
        if self.own_instruction:self.access_sites.append((self.current_pc,'read',n,a,self.all_accesses-1))
        return v
    def put(self,a,v,n):
        if self.recording and self.own_instruction and(n>1 and a%n or any(a+j not in self.memory for j in range(n))):raise Sparse('store',self.current_pc,a,n)
        super().put(a,v,n)
        if self.recording and self.own_instruction:self.access_sites.append((self.current_pc,'write',n,a,self.all_accesses-1))
def state(q):return q.memory,q.r,q.f,q.hi,q.lo,q.trace,q.calls,q.fp_events,q.current_pc,q.delay_of,q.all_accesses,q.fcsr,q.condition
def run(q):
    try:q.run();return None
    except(fault.AccessBoundary,Sparse,KeyError)as ex:return type(ex).__name__,ex.args
    except AssertionError as ex:
        assert ex.args and isinstance(ex.args[0],tuple)and ex.args[0][0]in('unowned jump','unmapped read','unmapped store','saved register'),ex
        return 'edge',ex.args
def main():
    original,_,normal=g.streams();assert original==normal;cuts=sparse=aliases=faults=0;sites=set()
    cases=(g.Case(pattern=1),g.Case(pattern=4,head=1,tail=0,count=19,phase=8),g.Case(capacity=4,pattern=11,count=3),g.Case(capacity=4,pattern=8,count=3),g.Case(count=1,null_records=True))
    for c in cases:
        baseline=Literal(original,c).run();first={}
        for row in baseline.access_sites:first.setdefault(row[:3],row)
        sites|=set(first)
        for _,_,n,address,cut in first.values():
            a,b=[Literal(w,c)for w in(original,normal)];a.cut=b.cut=cut;assert run(a)==run(b)and state(a)==state(b);cuts+=1
            a,b=[Literal(w,c)for w in(original,normal)];a.memory.pop(address,None);b.memory.pop(address,None);assert run(a)==run(b)and state(a)==state(b);sparse+=1
        for name in('null-owner','unaligned-owner','unaligned-records','unaligned-SP','null-SP','unmapped-owner'):
            a,b=[Literal(w,c)for w in(original,normal)]
            for q in(a,b):
                if name=='null-owner':q.r[4]=0
                elif name=='unaligned-owner':q.r[4]=g.OWNER+2
                elif name=='unaligned-records':g.put(q.memory,g.OWNER+148,g.RECORDS+2)
                elif name=='unaligned-SP':q.r[29]=g.home(c)+4
                elif name=='null-SP':q.r[29]=0
                else:q.r[4]=g.OWNER+0x10000
            outcome=run(a);assert outcome==run(b)and state(a)==state(b);aliases+=1;faults+=outcome is not None
    assert faults>0
    row=dict(first_access_cut_pairs=cuts,sparse_pairs=sparse,distinct_instruction_sites=len(sites),invalid_guest_pointer_and_stack_pairs=aliases,invalid_pairs_reaching_faults=faults,paired_FPR_eight_byte_accesses_included=True,literal_normalized_memory_register_PC_access_and_FP_prefixes_equal=True,all_dynamic_access_cuts_claimed=False,raw_invalid_alias_fault_order_or_hardware_FP_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (p.O/'fault-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
