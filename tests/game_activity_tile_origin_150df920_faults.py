"""Literal original/normalized invalid guest and first-access prefixes; no raw C fault claim."""
from pathlib import Path
import json,sys
from tools.experiments import game_activity_tile_origin_150df920_match as p;from tools.tests import game_activity_tile_origin_150df920_models as g
from tools.tests import test_game_actor_burst_consumer_match as fault
class Sparse(Exception):pass
class Literal(g.Machine):
    def __init__(self,*args,**kwargs):super().__init__(*args,**kwargs);self.access_sites=[]
    def get(self,a,n):
        if self.own_instruction and (n>1 and a%n or any(a+j not in self.memory for j in range(n))):raise Sparse('read',self.current_pc,a,n)
        value=super().get(a,n)
        if self.own_instruction:self.access_sites.append((self.current_pc,'read',n,a,self.all_accesses-1))
        return value
    def put(self,a,v,n):
        if self.recording and self.own_instruction and (n>1 and a%n or any(a+j not in self.memory for j in range(n))):raise Sparse('write',self.current_pc,a,n)
        super().put(a,v,n)
        if self.recording and self.own_instruction:self.access_sites.append((self.current_pc,'write',n,a,self.all_accesses-1))
def state(q):return q.memory,q.r,q.f,q.hi,q.lo,q.trace,q.calls,q.observations,q.current_pc,q.delay_of,q.all_accesses,q.fcsr,q.condition
def run(q):
    try:q.run();return None
    except (fault.AccessBoundary,Sparse,KeyError) as ex:return type(ex).__name__,ex.args
    except AssertionError as ex:
        assert ex.args and isinstance(ex.args[0],tuple) and ex.args[0][0] in ('unowned jump','unmapped read','unmapped store','saved register'),ex
        return 'edge',ex.args
def main():
    original,_,normal=g.streams();assert original==normal;cuts=sparse=invalid=faults=0;sites=set()
    for c in (g.Case(),g.Case(mutation=7,phase=8,rm=3,layout=1),g.Case(actors=0,active=(0,0,0),layout=2),g.Case(view=1)):
        baseline=Literal(original,c).run();first={}
        for row in baseline.access_sites:first.setdefault(row[:3],row)
        sites|=set(first)
        for _,_,n,address,cut in first.values():
            a,b=[Literal(w,c) for w in (original,normal)];a.cut=b.cut=cut;assert run(a)==run(b) and state(a)==state(b);cuts+=1
            a,b=[Literal(w,c) for w in (original,normal)];a.memory.pop(address,None);b.memory.pop(address,None);assert run(a)==run(b) and state(a)==state(b);sparse+=1
        for name in ('null-list','unmapped-list','unaligned-list','unaligned-SP','null-SP','missing-actor-coordinate'):
            a,b=[Literal(w,c) for w in (original,normal)]
            for q in (a,b):
                if name=='null-list':g.put(q.memory,g.LIST,0)
                elif name=='unmapped-list':g.put(q.memory,g.LIST,0x400000)
                elif name=='unaligned-list':g.put(q.memory,g.LIST,g.COMMANDS+1)
                elif name=='unaligned-SP':q.r[29]+=2
                elif name=='null-SP':q.r[29]=0
                else:q.memory.pop(g.ACTORS[0]+24,None)
            outcome=run(a);assert outcome==run(b) and state(a)==state(b);invalid+=1;faults+=outcome is not None
    assert faults>0
    row=dict(first_site_cut_pairs=cuts,sparse_pairs=sparse,distinct_instruction_sites=len(sites),invalid_guest_pointer_and_stack_pairs=invalid,invalid_pairs_reaching_faults=faults,literal_all_memory_register_FP_status_PC_and_access_prefixes_equal=True,raw_private_frame_or_invalid_C_fault_order_claimed=False,hardware_trap_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (p.O/'fault-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
