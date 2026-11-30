from tools.experiments import game_record_actor_spawn_150130b4_packet as target_packet
"""Execute the original dispatcher, matrices, resource scan, spatial and copy helpers.

Only trig leaves, context setup and the underlying allocator remain providers.
This is bounded guest evidence, not an emulator or hardware gameplay claim.
"""
from dataclasses import replace
from functools import cache
import itertools,json,math,struct
from tools.tests import game_record_actor_spawn_150130b4_reference as g
from tools.tests import game_record_actor_spawn_150130b4_pool as workspace
from tools.tests import game_spatial_leaf_lookup_oracle as spatial
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
CALLER=0x15013000;CALLBACKS=0x80082e30;COUNT=0x800d3094;BASE=0x800d3098;ACCUM=0x800dcdc4;SUM=0x800dcd90
CONTEXT=0x150a49f4;ROOTLINK=0x800dbe48;SPATIAL=0x74000;ALLOCATOR=0x1513d524;SIN=0x150ad780;COS=0x150ad78c;RESOURCE_COUNT=0x800dbef0;RESOURCE_BASE=0x800dbef4
HELPERS=[('func_15013000',CALLER,45),('func_150A8050',g.ROTATE,84),('func_150A7960',g.TRANSFORM,40),('func_1510F800',g.SET,8),('func_1510FD20',g.QUERY,68),('func_151149AC',g.FIND,28),('func_151407D0',g.FACTORY,53),('memcpy',g.COPY,11)]

@cache
def helper_code():
    result={}
    for name,entry,n in HELPERS:
        b=(g.O/(name+'-original.bin')).read_bytes();assert len(b)==n*4;result.update(zip(range(entry,entry+len(b),4),struct.unpack('>'+str(n)+'I',b)))
    return result

def streams():
    original=g.stream('original');raw,pool=workspace.load('canonical');data,refs=g.payload(g.O/'replay-proposed-generic.o','func_150130B4');syms={n:g.COPY if n=='memcpy'else int(n.removesuffix('_game').rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};padded=g.bound_blob(data,refs,syms);assert padded==original
    return(original,raw,padded),pool

class Connected(g.Oracle):
    def __init__(self,words,c,pool,plan=1,empty=False,null=False):
        self.c=c;self.observed=[];g.FactoryOracle.__init__(self,words,g.fixture(c),c,entry=g.ENTRY,arguments=(c.record,),s={});self.visited=set();self.entry=CALLER;self.current_pc=CALLER;self.target_home-=40;self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
        self.code.update(helper_code())
        for p,n in((COUNT-16,64),(BASE-16,64),(ACCUM-16,64),(SUM-16,64),(CALLBACKS-16,256),(RESOURCE_COUNT-16,64),(ROOTLINK-16,64),(g.FOLLOW-160,640)):
            for i in range(n):self.memory.setdefault(p+i,(i*29+90)&255)
        self.memory.update(pool)
        for p,v in((COUNT,0 if empty else 1),(BASE,c.record),(ACCUM,0x87654321),(SUM,0x421c0000),(CALLBACKS+17*4,0 if null else g.ENTRY),(RESOURCE_COUNT,3),(RESOURCE_BASE,g.FOLLOW-160)):
            g.put(self.memory,p,v)
        wanted=g.get(self.memory,g.IDS+max(0,min(c.kind-13,5)),1)
        for i in range(3):g.put(self.memory,g.FOLLOW-160+i*160+114,wanted if c.found and i==1 else 255,1)
        if c.seed==5000:g.put(self.memory,g.IDS+max(0,min(c.kind-13,5)),0,1)
        if c.seed==5001:g.put(self.memory,RESOURCE_COUNT,0)
        rom=g.rom_bytes();address=0x8009f6c0;off=0x2275e0+address-0x80082b20
        for i,v in enumerate(rom[off:off+4]):self.memory[address+i]=v
        sm=spatial.fixture(spatial.Case(plan=plan,radius=10));root=spatial.read(sm,ROOTLINK)
        self.memory.update({SPATIAL+p-spatial.BASE:v for p,v in sm.items()if spatial.BASE<=p<spatial.BASE+160});g.put(self.memory,ROOTLINK,root+SPATIAL-spatial.BASE if root else 0)
        self.initial=dict(self.memory);self.r[4]=0xabcdef01
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==7:self.f[w>>6&31]=self.f[w>>11&31]^0x80000000
        else:super().execute(w)
    def record_call(self,t):
        if t in(SIN,COS):
            a=(self.f[12],);self.actual=(t,a);self.calls.append((t,a));self.events.append(('CALL',t,a));return
        counts={g.ENTRY:1,CONTEXT:1,ALLOCATOR:9}
        if t in counts:
            a=tuple(map(g.u32,self.arguments(counts[t])));self.actual=(t,a);self.calls.append((t,a));self.events.append(('CALL',t,a));return
        super().record_call(t)
    def hook(self,t):
        assert t in(SIN,COS,CONTEXT,ALLOCATOR),hex(t);c=self.c;a=self.actual[1];value=0xa5000002;float_result=None
        if t in(SIN,COS):float_result=g.bits((math.sin if t==SIN else math.cos)(g.floating(a[0])))
        elif t==CONTEXT:assert a==(0,);g.mutate(self.memory,c,4)
        else:g.mutate(self.memory,c,32);value=c.output if c.outcome else 0
        for i in range(0 if t in(SIN,COS)else 1 if t==CONTEXT else 4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value
        if float_result is not None:self.f[0]=float_result

def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.events,m.current_pc,m.delay_of,m.all_accesses
def finish(m):
    try:m.run();return None
    except AccessBoundary:return'cut'

def main():
    target_packet.prepare()
    words,pool=streams();count=0;visits=set();corpus=[]
    for kind,enabled,outcome,found,plan in itertools.product((0,*range(1,20),20,0xffffffff),(0,255),(0,1),(0,1),(0,2,5,7)):
        corpus.append((g.Case(kind=kind,spatial=enabled,outcome=outcome,found=found,selector=kind%5),plan))
    for kind,mutation in itertools.product((1,5,8,9,13,18,19,20),(4,32,36)):
        corpus.append((g.Case(kind=kind,mutation=mutation),1))
    corpus.extend((g.Case(kind=13,seed=seed),1)for seed in(5000,5001))
    for c,plan in corpus:
        machines=[]
        for i,w in enumerate(words):
            machine=Connected(w,c,pool,plan);assert finish(machine)is None
            assert all(machine.r[j]==machine.initial_gpr[j]for j in(*range(16,24),26,27,28,29,30,31))and machine.f[20:]==machine.initial_fpr[20:]
            visits.update(machine.visits);machines.append(machine)
        assert g.public(machines[0].memory)==g.public(machines[1].memory)==g.public(machines[2].memory),(c,plan,'public')
        assert machines[0].calls==machines[1].calls==machines[2].calls,(c,plan,'calls')
        assert machines[0].observed==machines[1].observed==machines[2].observed,(c,plan,'buffers')
        assert state(machines[0])==state(machines[2]),(c,plan,'complete normalized state')
        count+=1
        if count%100==0:print(json.dumps(dict(connected_cases_completed=count)),flush=True)
    for empty,null in((True,False),(False,True)):
        for w in words:
            machine=Connected(w,g.Case(),pool,empty=empty,null=null);assert finish(machine)is None and not machine.calls
            assert g.get(machine.memory,ACCUM)==g.get(machine.memory,SUM)==0
            visits.update(machine.visits)
    cuts=0
    for c in(g.Case(kind=8),g.Case(kind=13),g.Case(kind=19,spatial=0)):
        complete=Connected(words[0],c,pool);assert finish(complete)is None
        for cut in range(complete.all_accesses+1):
            machines=[];outcomes=[]
            for w in(words[0],words[2]):
                machine=Connected(w,c,pool);machine.cut=cut;outcomes.append(finish(machine));machines.append(machine)
            assert outcomes[0]==outcomes[1]and state(machines[0])==state(machines[1]);cuts+=1
    reached={name:len({p for p in visits if entry<=p<entry+n*4})for name,entry,n in HELPERS}
    assert reached['func_15013000']==45 and reached['func_151407D0']==53 and reached['memcpy']==11,reached
    q=dict(cases=count,executions=3*count,empty_or_null_callback_executions=6,original_words_present={name:n for name,entry,n in HELPERS},original_words_reached=reached,original_dispatcher_matrices_resource_scan_spatial_factory_and_copy_executed=True,raw_public_calls_and_complete_copied_packets_equal=True,original_normalized_complete_machine_state_equal=True,access_cut_pairs=cuts,trig_context_and_underlying_allocator_contracts_explicit=True,hardware_or_full_gameplay_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
    (g.O/'replay-connected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
