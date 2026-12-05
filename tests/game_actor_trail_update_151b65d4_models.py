"""Independent trail interpolation/ring reference and complete emitted guest bodies."""
from pathlib import Path
from dataclasses import dataclass
import itertools,json,struct,sys
from tools.experiments import game_actor_trail_update_151b65d4_match as p
from tools.tests import game_actor_trail_update_151b65d4_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=p.ENTRY;HELPER=p.SYMBOLS['func_15143E64'];DT=p.SYMBOLS['D_800BE9A4'];FACTOR=p.SYMBOLS['D_800AA474'];TEXFACTOR=p.SYMBOLS['D_800AA478'];OWNER,ACTOR,PAYLOAD,RECORDS,ALT_PAYLOAD,ALT_RECORDS,MARK=0x30000,0x50000,0x60000,0x70000,0x80000,0x90000,0xa0000
U=lambda n:n&0xffffffff;S8=lambda n:((n&255)^128)-128;bits=fp.bits
@dataclass(frozen=True)
class Case:
    active:int=1;identity:int=37;actor_identity:int=37;speed:int=0x41a00000;capacity:int=4;head:int=3;tail:int=1;count:int=2;flags:int=0;fraction:int=0x3e800000;age:int=0x3e000000;texture:int=0x46800080;texture_end:int=0x47800080;distance:int=0x41200000;sample:int=0x40000000;dt:int=0x3e800000;factor:int=0x3f000000;texture_factor:int=0x3f000000;rm:int=0;seed:int=0;mutation:int=0;phase:int=0
def home(c):return STACK+c.phase
def data(m,a,n):return bytes(m[a+i]for i in range(n))
def public(m,c):return{a:v for a,v in m.items()if not home(c)-2048<=a<home(c)+1024}
def fixture(c,raw=False):
    m={home(c)+i:(i*17+c.seed*13+165)&255 for i in range(-2048,1024)}
    for a,n in((OWNER,192),(ACTOR,80),(PAYLOAD,64),(RECORDS-32,12*28+64),(ALT_PAYLOAD,64),(ALT_RECORDS-32,12*28+64),(MARK,16),(DT,4),(FACTOR,4),(TEXFACTOR,4)):m.update({a+j:(j*29+c.seed*11+90)&255 for j in range(n)})
    put(m,OWNER+0x98,PAYLOAD);put(m,OWNER+0x94,RECORDS);put(m,OWNER+0x1e,c.flags,2);m[OWNER+0x25]=c.capacity;m[OWNER+0x2c]=c.count&255;m[OWNER+0x2d]=c.tail&255;m[OWNER+0x2e]=c.head&255
    put(m,PAYLOAD,ACTOR);m[PAYLOAD+4]=c.identity;put(m,ACTOR,c.active);m[ACTOR+0x3b]=c.actor_identity;put(m,ACTOR+0x3c,c.speed)
    for j in range(3):put(m,ACTOR+20+4*j,bits(float(j*2+5)));put(m,PAYLOAD+8+4*j,bits(float(j-2)))
    for at,value in((20,c.fraction),(24,c.age),(28,c.texture_end),(32,c.texture),(36,c.distance)):put(m,PAYLOAD+at,value)
    put(m,DT,c.dt);put(m,FACTOR,c.factor);put(m,TEXFACTOR,c.texture_factor);put(m,MARK,0)
    if raw:
        base=home(c)-184;pairs=[(132,148,12),(72,76,4),(80,84,4)]
        for a,b,n in pairs:
            x,y=data(m,base+a,n),data(m,base+b,n)
            for j in range(n):m[base+a+j]=y[j];m[base+b+j]=x[j]
    return m
def provider_csr(c):return(c.rm+1)&3
def effect(m,c,delta):
    put(m,MARK,read(m,MARK)+1)
    if c.mutation&1:
        for j in range(3):put(m,delta+4*j,bits(float(j+1)/4));put(m,PAYLOAD+8+4*j,bits(float(j+1)))
        put(m,DT,bits(.5));put(m,FACTOR,bits(.75));put(m,TEXFACTOR,bits(.25))
    if c.mutation&2:put(m,OWNER+0x98,ALT_PAYLOAD);put(m,OWNER+0x94,ALT_RECORDS)
def reference(initial,c):
    m=dict(initial);ops=[];calls=[];obs=[];csr=c.rm;delta=home(c)-24;point=home(c)-52;outer=wraps=0
    def calc(fn,a,b=0):
        nonlocal csr
        ops.append((fn,a,b,csr));value,csr=fp.calc(fn,a,b,csr);return value
    def lt(a,b):return bool(calc(60,a,b))
    aux=read(m,OWNER+0x98);records=read(m,OWNER+0x94);actor=read(m,aux)
    if read(m,actor)==0 or m[aux+4]!=m[actor+59]or lt(read(m,actor+60),bits(15.)):
        m[OWNER+48]=0;put(m,OWNER+30,read(m,OWNER+30,2)|8,2);return m,ops,calls,obs,csr,outer,wraps
    # Keep the measured owner-position reload lifetime at the exposed call.
    x,y=read(m,actor+20),read(m,actor+24);put(m,OWNER+16,x);ox=read(m,OWNER+16);put(m,OWNER+20,y);z=read(m,actor+28);put(m,OWNER+24,z)
    for j,(a,b)in enumerate(((ox,read(m,aux+8)),(read(m,OWNER+20),read(m,aux+12)),(read(m,OWNER+24),read(m,aux+16)))):put(m,delta+4*j,calc(1,a,b))
    calls.append((HELPER,(delta,)));obs.append((public(m,c),data(m,delta,12),csr));effect(m,c,delta);csr=provider_csr(c);length=c.sample
    scaled=calc(2,length,read(m,FACTOR));advance=calc(2,scaled,read(m,DT));put(m,aux+20,calc(0,read(m,aux+20),advance));texture_advance=calc(2,length,read(m,TEXFACTOR));fraction=read(m,aux+20);more=lt(bits(1.),fraction);put(m,aux+28,calc(0,read(m,aux+28),texture_advance))
    if more:
        reciprocal=calc(3,bits(1.),fraction);position=[read(m,aux+8+4*j)for j in range(3)];age=calc(0,read(m,aux+24),read(m,DT));texture=read(m,aux+32);texture_gap=calc(1,read(m,aux+28),texture);emitted=read(m,aux+36)
        age_step=calc(2,age,reciprocal);step=[]
        step.append(calc(2,read(m,delta),reciprocal));step.append(calc(2,read(m,delta+4),reciprocal));age_step=calc(7,age_step,0);step.append(calc(2,read(m,delta+8),reciprocal));texture_step=calc(2,texture_gap,reciprocal);distance_step=calc(2,length,reciprocal)
        while True:
            outer+=1;assert outer<=64,('unbounded outer',c);record=U(records+28*S8(m[OWNER+46]));wrap=lt(bits(16384.),texture)
            for j,v in enumerate(position):put(m,record+4*j,v)
            m[record+16]=155;put(m,record+20,texture);put(m,record+12,calc(1,bits(13.),age));age=calc(0,age,age_step)
            if wrap:
                while True:
                    wraps+=1;assert wraps<=256,('unbounded wrap',c);put(m,record+20,calc(1,read(m,record+20),bits(32768.)))
                    if not lt(bits(16384.),read(m,record+20)):break
            put(m,record+24,emitted);m[OWNER+46]=(m[OWNER+46]+1)&255
            if S8(m[OWNER+46])==m[OWNER+37]:m[OWNER+46]=0
            m[OWNER+44]=(m[OWNER+44]+1)&255
            if S8(m[OWNER+45])==S8(m[OWNER+46]):
                m[OWNER+45]=(m[OWNER+45]+1)&255
                if S8(m[OWNER+45])==m[OWNER+37]:m[OWNER+45]=0
                m[OWNER+44]=(m[OWNER+44]-1)&255
            position=[calc(0,position[j],step[j])for j in range(3)];texture=calc(0,texture,texture_step);emitted=calc(0,emitted,distance_step);put(m,aux+20,calc(1,read(m,aux+20),bits(1.)))
            if not lt(bits(1.),read(m,aux+20)):break
        for j,v in enumerate(position):put(m,aux+8+4*j,v)
        put(m,aux+32,texture);put(m,aux+36,emitted);put(m,aux+24,age)
    return m,ops,calls,obs,csr,outer,wraps
class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False,memory=None,entry=ENTRY,args=None,connected=None):
        super().__init__(words,fixture(c,raw)if memory is None else memory,c,entry=entry,s=p.SYMBOLS,arguments=(OWNER,)if args is None else args,connected=connected);self.c=c;self.raw=raw;self.fcsr=c.rm;self.condition=bool(c.rm&0x800000);self.fp_ops=[];self.observations=[];self.initial=dict(self.memory);self.before_f=self.f[:]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(0,1,2,3,4,7,60):
            a,b=self.f[fs],0 if fn in(4,7)else self.f[ft];self.fp_ops.append((fn,a,b,self.fcsr));v,self.fcsr=fp.calc(fn,a,b,self.fcsr)
            if fn==60:self.condition=bool(v)
            else:self.f[fd]=v
        else:super().execute(w)
        self.r[0]=0
    def record_call(self,t):
        assert t==HELPER,hex(t);a=(U(self.r[4]),);self.calls.append((t,a));self.observations.append((public(self.memory,self.c),data(self.memory,a[0],12),self.fcsr));self.events.append(('CALL',t,a))
    def hook(self,t):
        assert t==HELPER;effect(self.memory,self.c,self.calls[-1][1][0])
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.f[0]=self.c.sample;self.hi,self.lo=0xa5000010,0xa5000011;self.fcsr=provider_csr(self.c);self.condition=False
    def frame(self):
        base=home(self.c)-184
        def off(j):
            if not self.raw:return j
            if 132<=j<144:return j+16
            if 148<=j<160:return j-16
            if 72<=j<80:return j+4 if j<76 else j-4
            if 80<=j<88:return j+4 if j<84 else j-4
            return j
        return bytes(self.memory[base+off(j)]for j in range(184)if not 88<=j<92)
def streams():
    original=struct.unpack('>213I',(p.O/'original-target.bin').read_bytes());out=[original]
    for name in('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/name,p.FN);out.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(out)
def corpus():
    for j in range(384):yield Case(active=0 if j%11==0 else 1,actor_identity=36 if j%13==0 else 37,speed=(bits(14.),bits(15.),bits(30.),0x7fc12345)[j%4],capacity=(1,2,3,4,7,8,10,12)[j%8],head=j%((1,2,3,4,7,8,10,12)[j%8]),tail=(j//3)%((1,2,3,4,7,8,10,12)[j%8]),count=j%((1,2,3,4,7,8,10,12)[j%8]),fraction=tuple(map(bits,(0.,.5,1.,1.25,2.,3.75,7.)))[j%7],sample=tuple(map(bits,(0.,.125,1.,2.,4.)))[j%5],texture=tuple(map(bits,(0.,16384.,16385.,65537.)))[j%4],mutation=j%4,rm=j%4,seed=j%16,phase=(j&1)*8)
    for fraction,sample,rm in itertools.product((0,0x80000000,0x7fc12345,0xff800000,bits(1.),bits(1.000000119)),(bits(0.),bits(.5),bits(2.)),range(4)):yield Case(fraction=fraction,sample=sample,rm=rm)
def check(w,c,raw=False):
    q=Machine(w,c,raw).run();expected,ops,calls,obs,csr,outer,wraps=reference(q.initial,c);assert q.calls==calls and q.observations==obs,(c,'calls');assert q.fp_ops==ops,(c,'FP trace',next(((i,a,b)for i,(a,b)in enumerate(zip(q.fp_ops,ops))if a!=b),None),len(q.fp_ops),len(ops));assert public(q.memory,c)==public(expected,c),(c,'public');assert q.r[2]==1 and q.fcsr==csr and q.r[29]==home(c)and q.r[16:24]==q.before[16:24]and q.r[28:]==q.before[28:]and q.f[20:]==q.before_f[20:];return q,outer,wraps
def main():
    fp.main();programs=streams();seen=[set(),set(),set()];count=outer=wraps=0
    for c in corpus():
        states=[check(w,c,raw=j==1)for j,w in enumerate(programs)];a,b,n=[q[0]for q in states]
        assert(a.calls,a.observations,a.fp_ops,a.frame())==(b.calls,b.observations,b.fp_ops,b.frame())
        assert(a.memory,a.r,a.f,a.fcsr,a.condition,a.hi,a.lo,a.trace,a.calls)==(n.memory,n.r,n.f,n.fcsr,n.condition,n.hi,n.lo,n.trace,n.calls)
        for j,q in enumerate((a,b,n)):seen[j]|=q.visits
        count+=1;outer+=states[0][1];wraps+=states[0][2]
    assert set(range(ENTRY,ENTRY+852,4))-{ENTRY+132}<=seen[0]and set(range(ENTRY,ENTRY+840,4))-{ENTRY+132}<=seen[1]
    row=dict(cases=count,executions=count*3,reachable_original_words=212,reachable_raw_words=209,unreachable_duplicate_word_byte_qualified=True,all_owner_payload_and_twelve_record_arenas_compared=True,outer_iterations=outer,wrap_iterations=wraps,all_four_rounding_modes=True,live_delta_global_and_cached_pointer_mutations=True,mapped_private_frames_excluding_unpassed_denominator_spill_equal=True,normalized_literal_state_and_accesses_equal=True,helper_body_typed_opaque=True,hardware_FP_or_gameplay_acceptance_claimed=False,source_installed=False,matching_credit=0);(p.O/'semantic-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
