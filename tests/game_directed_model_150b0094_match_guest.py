"""Independent direction/descriptor/attachment protocol with real private homes."""
from tools.experiments.game_directed_model_150b0094_match import *
from dataclasses import dataclass
from functools import lru_cache
import math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_view_fov_transfer import fp
ENTRY=0x150b0094;NORMALIZE=0x15145128;ORIENT=0x15145974;MODEL=0x1513264c;COPY=0x10022ec0;CALLBACK=0x151b7328
FIRST=0x30000;SECOND=0x30100;CREATED=0x50000;OTHER=0x52000;RECORD=0x60000
U=lambda n:n&0xffffffff
@dataclass(frozen=True)
class Case:
    normalized:int=1
    allocated:int=1
    callback:int=1
    flags:int=255
    context:int=0
    sample:int=0
    mutate:int=0
    alias:int=0
    phase:int=0

def cases():
    import itertools
    for norm,alloc,callback,flags,sample,mutate,phase in itertools.product((0,1),(0,1),(0,1),(0,1,128,255),range(3),range(4),(0,8)):
        for alias in((0,1)if not norm else(0,)):
            yield Case(norm,alloc,callback,flags,(0,0xffffffff,0x80000000)[sample],sample,mutate,alias,phase)
    for flags in range(256):yield Case(flags=flags,sample=flags%3,mutate=flags%4,context=0x7fffffff)
    for flags in(0xffffffff,0x12345680):yield Case(flags=flags,context=0xa5c3e187,mutate=3,phase=8)

def homes(c):
    h=STACK+c.phase
    return dict(descriptor=h-124,direction=h-136,length=h-140,reciprocal=h-144,created=h-148,payload=h-156,attachment=h-164)

@lru_cache(maxsize=1)
def retail_globals():
    return{n:(O/'inventory-v3'/(n+'.bin')).read_bytes()for n in('D_8009F7D8','D_800A5480')}

def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.sample*31+165)&255 for i in range(-1536,256)}
    for base,size in((FIRST,256),(SECOND,256),(CREATED,0x200),(OTHER,0x200),(RECORD,64)):m.update({base+i:(i*13+c.sample*29+90)&255 for i in range(size)})
    first=((0.0,-0.0,1.0),(23.25,-19.5,6.125),(-256.0,128.0,-32.0))[c.sample]
    delta=((3.0,4.0,0.0),(0.0,0.0,-2.0),(1.0,2.0,2.0))[c.sample]
    for i,f in enumerate(first):
        put(m,FIRST+4*i,bits(f));put(m,SECOND+4*i,fp(bits(f),bits(delta[i]if c.normalized else 0.0),'add'))
    for n,blob in retail_globals().items():m.update({SYMBOLS[n]+i:b for i,b in enumerate(blob)})
    return m

def public(m,c):
    h=STACK+c.phase
    return{a:b for a,b in m.items()if not h-1536<=a<h+256}

def normalization(values):
    squares=[fp(v,v,'mul')for v in values];squared=fp(fp(squares[0],squares[1],'add'),squares[2],'add')
    if squared&0x7fffffff==0:return 0,None,None,None
    length=bits(math.sqrt(floating(squared)));reciprocal=bits(1.0/floating(length));out=tuple(fp(reciprocal,v,'mul')for v in values)
    return 1,out,length,reciprocal

def normal_effect(m,c):
    if c.mutate&1:
        for i in range(3):put(m,FIRST+4*i,bits((c.sample*3+i-5)*1.25))
        put(m,SYMBOLS['D_8009F7D8'],bits((c.sample+1)*0.125))

def oriented(values):
    return(fp(values[0],bits(0.25),'mul'),fp(values[2],bits(0.5),'add'))

def orient_effect(m,c,velocity):
    if c.mutate&2:
        for i in range(3):put(m,velocity+4*i,fp(read(m,velocity+4*i),bits((i+1)*0.5),'add'))
        for i in range(3):put(m,SYMBOLS['D_800A5480']+4*i,bits((c.sample+i+1)*0.25))

def model_effect(m,c):
    if c.mutate&1:put(m,FIRST,bits(73.5));put(m,SYMBOLS['D_8009F7D8'],bits(0.875))

def callback_effect(m,c,payload):
    if c.mutate&2:put(m,payload,OTHER);put(m,CREATED+0x170,OTHER)

def reference(initial,c):
    m=dict(initial);h=homes(c);calls=[];descriptors=[];orientations=[];copied=[];payloads=[]
    put(m,h['payload']+4,0)
    end=FIRST if c.alias else SECOND
    values=tuple(fp(read(m,end+4*i),read(m,FIRST+4*i),'sub')for i in range(3))
    for i,v in enumerate(values):put(m,h['direction']+4*i,v)
    calls.append((NORMALIZE,(h['direction'],h['direction'],h['length'],h['reciprocal'])))
    status,norm,length,reciprocal=normalization(values);normal_effect(m,c)
    if not status:return dict(memory=public(m,c),calls=calls,descriptors=descriptors,orientations=orientations,copied=copied,payloads=payloads,direction=values)
    for i,v in enumerate(norm):put(m,h['direction']+4*i,v)
    put(m,h['length'],length);put(m,h['reciprocal'],reciprocal);d=h['descriptor']
    for off,v in((0,bits(1.0)),(4,bits(1.0)),(12,read(m,SYMBOLS['D_8009F7D8'])),(8,read(m,SYMBOLS['D_8009F7D8']))):put(m,d+off,v)
    for i in range(3):put(m,d+40+4*i,read(m,FIRST+4*i));put(m,d+52+4*i,fp(norm[i],bits(80.0),'mul'))
    vec=tuple(read(m,d+52+4*i)for i in range(3));orientations.append(vec);calls.append((ORIENT,(d+52,d+20,d+16)))
    yaw,pitch=oriented(vec);put(m,d+20,yaw);put(m,d+16,pitch);orient_effect(m,c,d+52)
    for off in(28,32,36):put(m,d+off,bits(1.0))
    put(m,d+24,0)
    for i in range(3):put(m,d+64+4*i,read(m,SYMBOLS['D_800A5480']+4*i))
    for off,v in((80,0x19a0),(92,0),(108,0),(120,0),(76,0)):put(m,d+off,v)
    for off,v in((84,300),(86,210),(114,1),(116,255)):put(m,d+off,v,2)
    for off,v in((88,7),(96,255),(97,8),(98,0),(99,0),(100,0),(101,0),(102,0),(103,0),(104,2),(106,0),(112,0)):m[d+off]=v
    calls.append((MODEL,(d,3,255,0,4,c.flags&255,U(c.context))));descriptors.append(bytes(m[d+i]for i in range(124)));model_effect(m,c)
    if c.allocated:
        calls.append((COPY,(CREATED+0x170,h['payload']+4,4)));data=bytes(m[h['payload']+4+i]for i in range(4));copied.append(data)
        for i,v in enumerate(data):m[CREATED+0x170+i]=v
        put(m,h['payload'],CREATED);calls.append((CALLBACK,(h['payload'],1,8,c.flags&255,U(c.context))));payloads.append((read(m,h['payload']),read(m,h['payload']+4)))
        callback_effect(m,c,h['payload']);put(m,CREATED+0x170,RECORD if c.callback else 0)
    return dict(memory=public(m,c),calls=calls,descriptors=descriptors,orientations=orientations,copied=copied,payloads=payloads,direction=values)

class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.descriptors=[];self.orientations=[];self.copied=[];self.payloads=[];self.normal_input=None;self.normal_answer=None
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=(FIRST,FIRST if c.alias else SECOND,c.flags,U(c.context)))
        self.initial=dict(self.memory);self.before_f=self.f[:]
    def record_call(self,target):
        counts={NORMALIZE:4,ORIENT:3,MODEL:7,COPY:3,CALLBACK:5};assert target in counts,hex(target)
        a=tuple(self.arguments(counts[target]));self.calls.append((target,a));self.events.append(('CALL',target,a))
        if target==NORMALIZE:self.normal_input=tuple(read(self.memory,a[0]+4*i)for i in range(3));self.normal_answer=normalization(self.normal_input)
        elif target==ORIENT:self.orientations.append(tuple(read(self.memory,a[0]+4*i)for i in range(3)))
        elif target==MODEL:self.descriptors.append(bytes(self.memory[a[0]+i]for i in range(124)))
        elif target==COPY:self.copied.append(bytes(self.memory[a[1]+i]for i in range(a[2])))
        else:self.payloads.append((read(self.memory,a[0]),read(self.memory,a[0]+4)))
    def hook(self,target):
        a=self.calls[-1][1];value=0
        if target==NORMALIZE:
            value,out,length,reciprocal=self.normal_answer;normal_effect(self.memory,self.c)
            if value:
                for i,v in enumerate(out):put(self.memory,a[1]+4*i,v)
                put(self.memory,a[2],length);put(self.memory,a[3],reciprocal)
        elif target==ORIENT:
            yaw,pitch=oriented(self.orientations[-1]);put(self.memory,a[1],yaw);put(self.memory,a[2],pitch);orient_effect(self.memory,self.c,a[0])
        elif target==MODEL:model_effect(self.memory,self.c);value=CREATED if self.c.allocated else 0
        elif target==COPY:
            data=bytes(self.memory[a[1]+i]for i in range(a[2]))
            for i,v in enumerate(data):self.memory[a[0]+i]=v
            value=a[0]
        else:callback_effect(self.memory,self.c,a[0]);value=RECORD if self.c.callback else 0
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value
    def verify(self):
        v=reference(self.initial,self.c)
        assert self.calls==v['calls']and self.descriptors==v['descriptors']and self.orientations==v['orientations']and self.copied==v['copied']and self.payloads==v['payloads'],(self.c,'service protocol')
        assert self.normal_input==v['direction']and public(self.memory,self.c)==v['memory'],(self.c,'public state')
        assert all(self.r[r]==self.before[r]for r in(*range(16,24),28,29,30))and self.f[20:]==self.before_f[20:]
        return self
@lru_cache(maxsize=1)
def streams():
    truth=struct.unpack('>139I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v11-owner.o',FN),SYMBOLS));final=tuple(bound_blob(*payload(O/'selected-v14-generated.o',FN),SYMBOLS));assert truth==final
    return truth,raw,final
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.descriptors,m.orientations,m.copied,m.payloads,m.trace,m.condition)
def main():
    dest=O/'guest-v13.json';assert not dest.exists();count=0;seen=set()
    for c in cases():
        original,raw,normal=[Machine(w,c).run().verify()for w in streams()]
        assert state(original)==state(raw)==state(normal),(c,'complete returned state and access trace')
        count+=1;seen.update(original.visits)
    visited=sum(ENTRY+4*i in seen for i in range(139));assert visited==139,visited
    result=dict(passed=True,cases=count,executions=count*3,retail_words_visited=visited,original_raw_normalized_complete_returned_states_and_access_traces_equal=True,
        all_private_object_addresses_and_values_equal=True,all4_root_lanes_and7_factory_and5_callback_lanes_checked=True,
        full124_descriptor_8_payload_and4_copy_bytes_observed=True,live_start_after_normalizer_and_globals_after_orientation_checked=True,
        alias_zero_direction_normalizer_fail_model_fail_callback_NULL_and_all256_flags_checked=True,
        callback_mutated_payload_owner_does_not_redirect_saved_attachment=True,
        five_original_services_explicitly_bounded_here=True,unmatched_factory_and3451_word_caller_not_newly_executed=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
