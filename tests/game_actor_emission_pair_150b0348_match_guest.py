"""Independent snapshot, live-global and two-preset protocol over original words."""
from tools.experiments.game_actor_emission_pair_150b0348_match import *
from dataclasses import dataclass
from functools import lru_cache
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_view_fov_transfer import fp
ENTRY=0x150b0348;EMISSION=0x15153634;BURST=0x15152190;ACTOR=0x30000
U=lambda n:n&0xffffffff
GLOBALS=('D_8009F790','D_8009F7A4','D_8009F7DC','D_8009F7E0','D_8009F7E4','D_8009F7E8','D_8009F7EC','D_8009F7F0','D_8009F7F4','D_8009F7F8','D_8009F7FC','D_8009F800')
@dataclass(frozen=True)
class Case:
    flags:int=255
    context:int=1
    sample:int=0
    mutate:int=0
    phase:int=0
def cases():
    import itertools
    for sample,flags,mutate,phase in itertools.product(range(6),(0,1,128,255),range(4),(0,8)):
        yield Case(flags,(0,1,0xffffffff,0x80000000,0x7fffffff,0xa5c3e187)[sample],sample,mutate,phase)
    for flags in range(256):yield Case(flags,0xdecafbad,flags%6,flags%4,8)
    for flags in(0xffffffff,0x12345680):yield Case(flags,0x80000000,5,3,0)
@lru_cache(maxsize=1)
def globals_bytes():return {n:(O/'inventory-v3'/(n+'.bin')).read_bytes()for n in GLOBALS}
def homes(c):
    h=STACK+c.phase;return dict(position=h-12,emission=h-120,burst=h-180)
def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.sample*31+165)&255 for i in range(-1536,256)}
    m.update({ACTOR+i:(i*13+c.sample*29+90)&255 for i in range(0x400)})
    xyz=((0.0,-0.0,1.0),(23.25,-19.5,6.125),(-256.,128.,-32.),(-0.,0.,-0.),(65536.,-65536.,0.125),(-4.5,-29.75,3.5))[c.sample]
    for i,f in enumerate(xyz):put(m,ACTOR+0x14+4*i,bits(f))
    for n,blob in globals_bytes().items():m.update({SYMBOLS[n]+i:b for i,b in enumerate(blob)})
    return m
def field(m,at,size,value):
    for i,b in enumerate(U(value).to_bytes(4,'big')[-size:]):m[at+i]=b
def effect(m,c,descriptor):
    if c.mutate&1:
        for i in range(3):put(m,ACTOR+0x14+4*i,bits((i+c.sample+1)*1.25))
        # The first writable packet is distinct from the retained snapshot.
        for i in range(3):put(m,descriptor+0x38+4*i,bits(500.+i))
    if c.mutate&2:
        for i,n in enumerate(GLOBALS[7:]):put(m,SYMBOLS[n],bits((i+c.sample+1)*0.25))
        put(m,SYMBOLS['D_8009F790'],0x321+c.sample)
        put(m,SYMBOLS['D_8009F7A4'],bits(0.5+c.sample))
def reference(initial,c):
    m=dict(initial);h=homes(c)
    xyz=[read(m,ACTOR+0x14+4*i)for i in range(3)];xyz[1]=fp(xyz[1],bits(30.),'add')
    emission=[(0,2,10),(2,2,7),(4,1,108),(6,2,0x5103),(8,4,0x200005),(12,4,0),
        (16,2,30),(18,2,15),(20,4,0),(24,4,0),(28,1,127),(29,1,75),(30,1,6),(31,1,255),
        (32,1,128),(33,1,83),(34,1,0),(35,1,100),(36,1,100),(37,1,255),
        (38,2,32),(40,2,7),(42,2,32),
        (44,4,read(m,SYMBOLS['D_8009F7DC'])),(48,4,read(m,SYMBOLS['D_8009F7E0'])),(52,4,bits(200.)),
        *((56+4*i,4,v)for i,v in enumerate(xyz)),(68,2,0),(70,2,-25),(72,2,255),(74,2,21),
        (76,4,bits(5.)),(80,4,bits(25.)),(84,4,read(m,SYMBOLS['D_8009F7E4'])),(88,4,read(m,SYMBOLS['D_8009F7E8'])),
        (92,4,0x40e07),(96,1,16),(97,1,-1),(98,1,8),(99,1,6),(100,1,1),(104,4,read(m,SYMBOLS['D_8009F7EC']))]
    for off,size,value in emission:field(m,h['emission']+off,size,value)
    first=bytes(m[h['emission']+i]for i in range(108));effect(m,c,h['emission'])
    burst=[(0,4,36),(4,4,10),*((8+4*i,4,v)for i,v in enumerate(xyz)),
        (20,2,0),(22,2,255),(24,2,-40),(26,2,20),(28,4,bits(11.)),(32,4,bits(8.)),
        (36,4,read(m,SYMBOLS['D_8009F7F0'])),(40,4,read(m,SYMBOLS['D_8009F7F4'])),(44,2,34),(46,2,15),
        (48,4,read(m,SYMBOLS['D_8009F7F8'])),(52,4,read(m,SYMBOLS['D_8009F7FC'])),(56,4,read(m,SYMBOLS['D_8009F800']))]
    for off,size,value in burst:field(m,h['burst']+off,size,value)
    second=bytes(m[h['burst']+i]for i in range(60))
    calls=[(EMISSION,(h['emission'],255,c.flags&255,U(c.context))),
        (BURST,(h['burst'],SYMBOLS['D_8009F790'],SYMBOLS['D_8009F7A4'],5,bits(65.),0,c.flags&255,U(c.context)))]
    tables=[bytes(m[SYMBOLS[n]+i]for i in range(20))for n in GLOBALS[:2]]
    return dict(emission=first,burst=second,calls=calls,tables=tables,
        defined_emission_fields=[(off,size)for off,size,value in emission],defined_burst_fields=[(off,size)for off,size,value in burst])
class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.emissions=[];self.bursts=[];self.tables=[]
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=(ACTOR,U(c.flags),U(c.context)))
        self.initial=dict(self.memory);self.before_f=self.f[:]
    def record_call(self,target):
        assert target in(EMISSION,BURST),hex(target)
        a=tuple(self.arguments(4 if target==EMISSION else 8));self.calls.append((target,a));self.events.append(('CALL',target,a))
        if target==EMISSION:self.emissions.append(bytes(self.memory[a[0]+i]for i in range(108)))
        else:
            self.bursts.append(bytes(self.memory[a[0]+i]for i in range(60)))
            self.tables.append([bytes(self.memory[a[j]+i]for i in range(20))for j in(1,2)])
    def hook(self,target):
        if target==EMISSION:effect(self.memory,self.c,self.calls[-1][1][0])
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
    def verify(self):
        v=reference(self.initial,self.c)
        assert self.calls==v['calls']and self.emissions==[v['emission']]and self.bursts==[v['burst']]and self.tables==[v['tables']],(self.c,'descriptor protocol')
        assert all(self.r[r]==self.before[r]for r in(*range(16,24),28,29,30))and self.f[20:]==self.before_f[20:]
        return self
@lru_cache(maxsize=1)
def streams():
    truth=struct.unpack('>177I',(O/'original-target.bin').read_bytes())
    raw=tuple(bound_blob(*payload(O/'candidate-v7-owner.o',FN),SYMBOLS))
    normal=tuple(bound_blob(*payload(O/'selected-v8-generated.o',FN),SYMBOLS));assert truth==normal
    return truth,raw,normal
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.emissions,m.bursts,m.tables,m.condition)
def main():
    dest=O/'guest-v9.json';assert not dest.exists();count=0;seen=set();different_raw_traces=0
    for c in cases():
        original,raw,normal=[Machine(w,c).run().verify()for w in streams()]
        assert state(original)==state(raw)==state(normal),(c,'complete returned state')
        assert original.trace==normal.trace
        different_raw_traces+=original.trace!=raw.trace;count+=1;seen.update(original.visits)
    visited=sum(ENTRY+4*i in seen for i in range(177));assert visited==177
    result=dict(passed=True,cases=count,executions=count*3,retail_words_visited=visited,
        original_raw_normalized_complete_returned_state_and_calls_equal=True,all_private_object_addresses_and_values_equal=True,
        original_normalized_complete_access_traces_equal=True,raw_initialization_access_traces_differ_in_cases=different_raw_traces,
        full108_emission_and60_burst_bytes_observed=True,both5_entry_tables_and_all4_and8_service_lanes_checked=True,
        all256_priority_bytes_full_contexts_signed_zero_and_two_stack_phases_checked=True,
        snapshot_preserved_across_actor_and_first_packet_mutations=True,second_globals_and_tables_loaded_live=True,
        both_provider_services_explicitly_bounded_here=True,unmatched228_word_burst_provider_and252_word_parent_not_newly_executed=True,
        raw_fault_prefix_identity_claimed=False,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
