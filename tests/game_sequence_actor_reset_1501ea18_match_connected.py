"""Run the real 41-word command appender inside the complete reset routine."""
from tools.tests.game_sequence_actor_reset_1501ea18_match_model import *
class Connected(Oracle):
    def record_call(self,target):
        super().record_call(target)
        if target==QUEUE:
            assert not(self.c.mode&5)
            self.counts[target]=self.counts.get(target,0)+1
            # Only the disjoint observation marker is modeled around the real
            # queue body in these cases. It cannot affect queue reads/writes.
            effect(self.memory,self.c,target,self.calls[-1][1],self.counts[target])
def execute(ws,c):
    helper=struct.unpack('>41I',(O/'original-enqueue-v14.bin').read_bytes());code=dict(zip(range(QUEUE,QUEUE+164,4),helper));m=Connected(ws,fixture(c),c,connected=code);m.run();check(m,c);return m
def main():
    dest=O/'connected-v21.json';assert not dest.exists();programs=roots();count=0
    for group,mode,bank,cursor,parameters,pattern in itertools.product(range(2),(0,2),range(2),(0,1,18,19),range(4),(0,1)):
        c=Case(seed=count,group=group,parameter_a=0x3F000000 if parameters&1 else CONSTANTS[0],parameter_b=0xBF800000 if parameters&2 else CONSTANTS[1],mode=mode,bank=bank,cursor=cursor,pattern=pattern,result_seed=count,phase=8*(count&1))
        a,b,d=[execute(ws,c)for ws in programs];assert(a.memory,a.r,a.f,a.hi,a.lo,a.condition,a.calls,a.packets,a.trace)==(d.memory,d.r,d.f,d.hi,d.lo,d.condition,d.calls,d.packets,d.trace)==(b.memory,b.r,b.f,b.hi,b.lo,b.condition,b.calls,b.packets,b.trace);count+=1
    row=dict(passed=True,cases=count,executions=3*count,whole_reset_words=136,actual_connected_queue_words=41,real_queue_reloads_and_wrap_executed=True,opaque_refresh_collect_and_predicate_still_modeled=True,queue_public_mutation_modes_1_and4_excluded_from_real_leaf_subdomain=True,only_disjoint_observation_marker_modeled_at_queue_entry=True,all_public_bytes_and_actual_packet_snapshots_checked=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
