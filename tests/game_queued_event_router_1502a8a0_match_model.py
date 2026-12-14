"""Independent event routing, whole natural MIPS streams and mutating provider ABI."""
from tools.experiments.game_queued_event_router_1502a8a0_match import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
import itertools
ENTRY=0x1502A8A0;PRIMARY=0x15083E90;SECONDARY=0x151149AC
FIRST=0x1502460C;MIDDLE=0x150265CC;FINAL=0x15029BB8
FLAGS=0x800C35E8;DESCRIPTORS=0x800C35F0;RECORDS=0x800C3958;MODE=0x800C3C88
DESCS=0x80010000;DATA=0x80020000;ACTOR=0x80040000;ALTERNATE=0x80050000;LINK=0x80070000;MARK=0x80080000
u32=lambda x:x&0xFFFFFFFF
@dataclass(frozen=True)
class Case:
    kind:int=0
    reference:int=7
    group:int=0
    channel:int=1
    mode:int=0
    flags:int=128
    found:int=1
    outcomes:tuple=(0,0,0)
    mutation:int=0
    phase:int=0
    value:int=0x80000000
    parameter:int=0xFFFF
    priority:int=0xFFFFFFFF

def descriptor(c):return DESCS+0x1000*c.group+8*c.channel
def fallback(c,alternate=False):return(ALTERNATE if alternate else DATA)+0x10000*c.group+0x44*c.channel
def regions(c):
    return((FLAGS-8,32),(RECORDS-8,32),(MODE-8,20),(descriptor(c)-16,48),(fallback(c)-16,100),(fallback(c,True)-16,100),(ACTOR-16,160),(LINK-16,160),(MARK,32))
def fixture(c):
    m={STACK+i:(i*17+0xA5)&255 for i in range(-768,512)}
    for base,size in regions(c):m.update({base+i:0xA5 for i in range(size)})
    for g in range(2):m[FLAGS+g]=c.flags;put(m,DESCRIPTORS+4*g,DESCS+0x1000*g);put(m,RECORDS+4*g,DATA+0x10000*g)
    m[MODE]=c.mode;put(m,descriptor(c),c.kind,2);m[descriptor(c)+2]=c.reference
    return m
def public(m):return{a:b for a,b in m.items()if not STACK-768<=a<STACK+512}
def args(c):return tuple(map(u32,(c.value,c.channel,c.parameter,c.priority,c.group)))
def result(c,t):
    if t in(PRIMARY,SECONDARY):return(ACTOR if t==PRIMARY else LINK)if c.found else 0
    return u32(c.outcomes[(FIRST,MIDDLE,FINAL).index(t)])
def effect(m,c,t,a,n):
    put(m,MARK,read(m,MARK)^u32(t+n))
    if t in(PRIMARY,SECONDARY)and c.mutation&1 or t==FIRST and c.mutation&2:
        m[FLAGS+c.group]^=0x5A;m[MODE]=0 if m[MODE]==2 else 2
        put(m,RECORDS+4*c.group,ALTERNATE+0x10000*c.group)
        put(m,descriptor(c),0,2);m[descriptor(c)+2]=255
    if t in(FIRST,MIDDLE,FINAL)and c.mutation&4:
        put(m,a[7],read(m,a[7])^u32(t+n))
def reference(initial,c):
    m=dict(initial);calls=[];snapshots=[];cached=m[FLAGS+c.group];meta=read(m,DESCRIPTORS+4*c.group)+8*c.channel
    category=read(m,meta,2);identity=m[meta+2];objects=[0,0];packet=0
    def call(t,a):
        calls.append((t,tuple(map(u32,a))));snapshots.append((m[FLAGS+c.group],m[MODE],read(m,RECORDS+4*c.group),read(m,meta,2),m[meta+2]));effect(m,c,t,a,len(calls));return result(c,t)
    if category in(2,3):
        index=category-2;objects[index]=call((PRIMARY,SECONDARY)[index],(identity,))
        if not objects[index]:return m,calls,snapshots
        if index==0:packet=objects[0]+20
    if not packet:packet=u32(read(m,RECORDS+4*c.group)+68*c.channel)
    special=m[MODE]==2;handlers=(FIRST,FINAL)if special else(FIRST,MIDDLE,FINAL)
    shared=(*args(c),*objects,packet,cached)
    for t in handlers:
        submitted=shared+(int(special),)if t==FINAL else shared
        if call(t,submitted):break
    return m,calls,snapshots

class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;super().__init__(words,fixture(c),c,entry=ENTRY,arguments=args(c));self.initial=dict(self.memory);self.snapshots=[];self.before_f=self.f[:]
    def record_call(self,t):
        counts={PRIMARY:1,SECONDARY:1,FIRST:9,MIDDLE:9,FINAL:10};assert t in counts,hex(t)
        a=tuple(self.arguments(counts[t]));self.calls.append((t,a));self.events.append(('CALL',t,a));c=self.c
        meta=descriptor(c);self.snapshots.append((self.memory[FLAGS+c.group],self.memory[MODE],read(self.memory,RECORDS+4*c.group),read(self.memory,meta,2),self.memory[meta+2]))
    def hook(self,t):
        a=self.calls[-1][1];effect(self.memory,self.c,t,a,len(self.calls));answer=result(self.c,t)
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=u32(answer)

def programs():
    raw=tuple(bound_blob(*payload(O/'selected-v8-owner.o',FN),SYMBOLS));original=struct.unpack('>147I',(O/'original-target.bin').read_bytes());fit=tuple(bound_blob(*payload(O/'selected-v9-generated.o',FN),SYMBOLS))
    assert raw==original==fit;return raw,original,fit
def check(words,c):
    m=Machine(words,c).run();expected,calls,snapshots=reference(m.initial,c)
    assert m.calls==calls,(c,'calls',m.calls,calls)
    assert m.snapshots==snapshots,(c,'boundary observations',m.snapshots,snapshots)
    assert public(m.memory)==public(expected),(c,'public memory')
    assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
    return m
def cases():
    outcomes=((0,0,0),(1,0,0),(0,1,0),(0,0,1),(-1,0,0),(0,-1,0))
    for kind,mode,flags,found,answers,mutation,phase in itertools.product((0,1,2,3,4,65535),(0,2,255),(0,128,255),(0,1),outcomes,(0,1,2,7),(0,8)):
        yield Case(kind=kind,mode=mode,flags=flags,found=found,outcomes=answers,mutation=mutation,phase=phase,group=(kind+flags+phase)&1)
    for byte in range(256):
        for kind in(2,3):yield Case(kind=kind,reference=byte,channel=byte,flags=byte,group=byte&1,found=int(byte!=0),mode=2 if byte&2 else 0,mutation=7)
    for value,parameter,priority in itertools.product((0,1,0x7FFFFFFF,0x80000000,0xFFFFFFFF),(0,0xFFFF,0x1234FFFF),(-1,0,0x7FFFFFFF)):
        yield Case(kind=3,value=value,parameter=parameter,priority=priority,mutation=3)
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.snapshots,m.trace,m.current_pc,m.delay_of)
def main():
    dest=O/'model-v10.json';assert not dest.exists();ws=programs();visits=set();count=0
    for c in cases():
        machines=[check(w,c)for w in ws];assert state(machines[0])==state(machines[1])==state(machines[2]);visits.update(machines[0].visits);count+=1
    missing=[i for i in range(147)if ENTRY+4*i not in visits]
    row=dict(passed=True,cases=count,runs=count*3,raw_original_and_fitted_identical_full_state=True,independent_reference_and_full_public_memory=True,all_nine_and_ten_argument_provider_boundaries=True,flags_snapshotted_before_lookup=True,inhibit_mode_reloaded_after_lookup_and_fixed_during_handler_sequence=True,live_fallback_table_after_secondary_lookup=True,all256_descriptor_reference_and_channel_bytes=True,full32_input_values_preserved=True,callee_saved_state_restored=True,reachable_words=147-len(missing),unexecuted_indices=missing,helper_placeholder_bodies_not_executed_and_full_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
