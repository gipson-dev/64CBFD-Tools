"""Independent finite FP packet model and original helper/dispatcher oracle."""
from tools.experiments.game_segment_emitter_150b6110_match import *
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,math
from collections import Counter
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
ENTRY=0x150B6110;RNGF=0x150ADA68;RNGI=0x150ADA20;SOUND=0x151494E0;POINT=0x1514373C;CREATE=0x15106F98;COS=0x15047C00;SIN=0x15047D60
RECORD=0x30000;ACTOR=0x60000;OUTPUT=0x50000;GLOBAL=(0x8009FCBC,0x8009FCC0,0x8009FCC4,0x8009FCC8,0x800BE9A4);PADDING=(30,31,45,46,47)
U=lambda n:n&0xffffffff
signed16=lambda n:((n&65535)^32768)-32768
def blob(m,p,n):return bytes(m[p+i]for i in range(n))
def mul(a,b):return bits(floating(a)*floating(b))
def add(a,b):return bits(floating(a)+floating(b))
def sub(a,b):return bits(floating(a)-floating(b))
@dataclass(frozen=True)
class Case:
    seed:int=0
    phase:int=0
    state:int=0
    previous:int=255
    accumulator:int=0x40200000
    mode:int=0
    stack:int=STACK
    actor:int=ACTOR
    record:int=RECORD

def fixture(c):
    m={U(c.stack+i):(i*17+c.seed*13+0xA5)&255 for i in range(-0x600,0x500)}
    for p,n in((c.record,64),(c.actor,32),(OUTPUT,160)):
        m.update({U(p+i):(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for p,v in zip(GLOBAL,(0.125,0.25,8.5,0.375,0.5)):put(m,p,bits(v))
    for i in range(5):put(m,c.actor+2*i,(0x7fff,0x8000,0xffff,0,32766)[(i+c.seed)%5],2)
    m[c.actor+20]=c.state&255;m[c.record+48]=c.previous&255;put(m,c.record+44,c.accumulator);put(m,c.record+40,c.actor)
    m[c.record+13]=0;m[c.record+17]=70;put(m,c.record+14,10,2);return m

def public(m,c):
    return tuple((p,m[p])for p in sorted(m)if not U(c.stack-0x600)<=p<U(c.stack+0x500))

def wire(m,c,native=False):
    r=bytearray(blob(m,c.record,64));a=bytearray(blob(m,c.actor,32));r[40:44]=(0x40000).to_bytes(4,'big')
    return bytes(r+a)+b''.join(blob(m,p,4)for p in GLOBAL)+blob(m,OUTPUT,160)

def rng_value(c,ordinal):return (0,255,0xffffffff,0x80000000,128,129,257,0x7fffffff)[(c.seed+ordinal)%8]
def trig_value(c,t,ordinal):return bits((0.0,-0.0,0.5,-1.0,1.5,-0.75,2.0)[(c.seed+ordinal+(t==SIN))%7])
def effect(m,c,t,ordinal):
    if t==RNGF and c.mode==1:
        put(m,GLOBAL[0],bits(0.5));put(m,GLOBAL[1],bits(0.75));put(m,GLOBAL[4],bits(0.25));put(m,c.record+44,bits(2.25))
    elif t==RNGI and c.mode==2:
        put(m,c.actor,ordinal*11-30,2);put(m,c.actor+4,32767-ordinal,2);put(m,c.actor+6,ordinal*23-50,2)
    elif t==CREATE:
        put(m,OUTPUT+152,ordinal);put(m,OUTPUT+156,c.mode)
        if c.mode==3 and ordinal==0:put(m,c.record+44,bits(.75))
        elif c.mode==4 and ordinal==0:put(m,c.record+44,bits(2.5))
        elif c.mode==5:
            put(m,c.actor,ordinal*13+7,2);put(m,c.actor+4,ordinal*17-3,2);put(m,c.actor+6,-32000+ordinal,2)
            put(m,GLOBAL[3],bits(99.25));m[c.record+12]^=0x55;m[c.record+1]^=0xAA
        elif c.mode==6:
            p=c.stack+c.phase-200+140;put(m,p+4,bits(12.25));m[p+44]^=0x80
    elif t==SOUND:put(m,OUTPUT+148,0x4A)

def reference(initial,c):
    m=dict(initial);calls=[];snapshots=[];counts=Counter();home=c.stack+c.phase-200;p=home+140;start=home+128;end=home+116
    def call(t,args):
        ordinal=counts[t];counts[t]+=1;args=tuple(map(U,args));calls.append((t,args));effect(m,c,t,ordinal)
        if t==RNGF:return bits((c.seed&65535)/65536.)
        if t==RNGI:return rng_value(c,ordinal)
        if t in(COS,SIN):return trig_value(c,t,ordinal)
        return 0
    actor=read(m,c.record+40);previous=m[c.record+48];state=m[actor+20];m[c.record+48]=state
    if m[actor+20]==1:
        if previous!=m[c.record+48]:call(SOUND,(0,0x4a))
    else:
        sample=call(RNGF,());value=add(read(m,c.record+44),mul(add(read(m,GLOBAL[0]),mul(sample,read(m,GLOBAL[1]))),read(m,GLOBAL[4])));put(m,c.record+44,value)
        if floating(read(m,c.record+44))>1.0:
            for i,v in enumerate((35.,35.,76.,103.)):put(m,p+4*i,bits(v))
            put(m,p+16,read(m,GLOBAL[2]))
            for off,v,n in ((20,40,2),(22,0,2),(24,4,2),(26,3,2),(28,7,2),(32,4,4),(36,3,4),(40,126,1),(41,249,1),(42,255,1),(43,127,1),(44,128,1)):put(m,p+off,v,n)
            y=bits(float(signed16(read(m,actor+2,2))+signed16(read(m,actor+8,2))));put(m,start+4,y)
            y=bits(float(signed16(read(m,actor+2,2))+signed16(read(m,actor+8,2))));put(m,end+4,y);width=read(m,GLOBAL[3]);iterations=0
            while True:
                first=call(RNGI,())&255
                for point,angle in ((start,first),(end,None)):
                    if angle is None:angle=(first+call(RNGI,())%129+64)&255
                    angleBits=bits(float(angle));radius=bits(float(signed16(read(m,actor+6,2))));call(POINT,(angleBits,radius,point,point+8))
                    co=call(COS,(angleBits,));si=call(SIN,(angleBits,));put(m,point,mul(radius,si));put(m,point+8,mul(radius,co))
                    put(m,point,add(read(m,point),bits(float(signed16(read(m,actor,2))))));put(m,point+8,add(read(m,point+8),bits(float(signed16(read(m,actor+4,2))))))
                args=(start,end,4,p,width,1,m[c.record+12],m[c.record+1]);snapshot=(blob(m,start,12),blob(m,end,12),blob(m,p,48),args[4:]);snapshots.append(snapshot)
                for i,b in enumerate(snapshot[0]+snapshot[1]+snapshot[2]):m[OUTPUT+i]=b
                call(CREATE,args);value=sub(read(m,c.record+44),bits(1.));put(m,c.record+44,value);iterations+=1
                assert iterations<16,('bounded case must terminate',c)
                if not floating(read(m,c.record+44))>1.:break
    return m,calls,snapshots

@lru_cache(maxsize=1)
def helper_code():
    d=(O/'original-helper-func_1514373C-v36.bin').read_bytes();return dict(zip(range(POINT,POINT+len(d),4),struct.unpack('>22I',d)))
class Oracle(FactoryOracle):
    def __init__(self,words,c,initial=None,entry=ENTRY,connected=None):
        super().__init__(words,fixture(c)if initial is None else initial,c,entry=entry,s={},arguments=(c.record,),connected=helper_code()if connected is None else connected)
        self.r[29]=U(c.stack+c.phase);self.before=self.r[:];self.before_f=self.f[:];self.snapshots=[];self.counts=Counter()
    def record_call(self,t):
        assert t in(RNGF,RNGI,SOUND,POINT,CREATE,COS,SIN),hex(t)
        if t==POINT:a=(self.f[12],self.f[14],self.r[6],self.r[7])
        elif t in(COS,SIN):a=(self.f[12],)
        else:a=tuple(self.arguments(8 if t==CREATE else 2 if t==SOUND else 0))
        self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==CREATE:self.snapshots.append((blob(self.memory,a[0],12),blob(self.memory,a[1],12),blob(self.memory,a[3],48),a[4:]))
    def hook(self,t):
        assert t!=POINT
        ordinal=self.counts[t];self.counts[t]+=1
        if t==CREATE:
            for i,b in enumerate(b''.join(self.snapshots[-1][:3])):self.memory[OUTPUT+i]=b
        effect(self.memory,self.case,t,ordinal)
        value=bits((self.case.seed&65535)/65536.)if t==RNGF else rng_value(self.case,ordinal)if t==RNGI else trig_value(self.case,t,ordinal)if t in(COS,SIN)else 0
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011
        if t in(RNGF,COS,SIN):self.f[0]=value
        else:self.r[2]=value

def compare(words,c,initial=None):
    initial=fixture(c)if initial is None else initial;want,calls,snapshots=reference(initial,c);m=Oracle(words,c,initial);m.run()
    assert m.calls==calls,(c,'calls',m.calls,calls);assert m.snapshots==snapshots,(c,'all48 packet bytes and both points',m.snapshots,snapshots)
    assert public(m.memory,c)==public(want,c),(c,'complete public memory')
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:],(c,'O32 saved ABI')
    return m
def cases():
    rows=[]
    for state,previous,acc,phase,mode in itertools.product((0,1,2,255),(0,1,255),(0xBF800000,0,0x3F7FFFFF,0x3F800000,0x3F800001,0x40200000,0x40880000,0x7FC12345),(0,8),range(7)):
        rows.append(Case(len(rows)*7919,phase,state,previous,acc,mode))
    rows.append(Case(seed=0,accumulator=0x3F700000))
    return rows
def main():
    dest=O/'model-v42b.json';assert not dest.exists()and json.loads((O/'schedule-v41.json').read_bytes())['passed'];truth=struct.unpack('>208I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v28-owner.o',FN),SYMBOLS));rows=cases();visited=set()
    for i,c in enumerate(rows):
        a=compare(truth,c);b=compare(raw,c);assert a.r==b.r and a.f==b.f and a.memory==b.memory and a.calls==b.calls and a.snapshots==b.snapshots;visited.update(a.visits)
        if i%500==0:print(json.dumps(dict(stage='segment_model',cases=i)),flush=True)
    unvisited=[i for i in range(208)if ENTRY+4*i not in visited]
    controls=[]
    for name,w,new,c in [('command',0x2405004A,0x2405004B,Case(state=1,previous=0)),('strict-threshold',0x4608A03C,0x4608A03E,Case(accumulator=0x3F700000,seed=0)),('descriptor-byte',0x240E00F9,0x240E00F8,Case()),('second-angle-offset',0x26100040,0x26100041,Case()),('late-accumulator-reload',0xC6440004,0xC6440000,Case(mode=3))]:
        assert w in truth,name;bad=list(truth);at=bad.index(w);bad[at]=new;assert ENTRY+4*at in compare(truth,c).visits
        try:compare(tuple(bad),c)
        except(AssertionError,KeyError):pass
        else:raise AssertionError(('ineffective control',name))
        controls.append(dict(name=name,index=at))
    row=dict(passed=True,cases=len(rows),runs=2*len(rows),root_words=208,visited_root_words=208-len(unvisited),unvisited_indices=unvisited,unreachable_unsigned_conversion_fallbacks_and_constant_nonzero_divisor_break_need_separate_static_proof=True,original22_word_point_helper_connected=True,cos_sin_RNG_sound_and_creator_are_bounded_services=True,full_trig_rng_allocator_FCSR_hardware_or_gameplay_not_claimed=True,all48_copied_packet_bytes_and_both12byte_points=True,padding_bytes_preserved_in_guest=list(PADDING),original_raw_final_GP_FP_RAM_calls_and_snapshots_literal_equal=True,only13_disjoint_private_store_order_words_differ=True,helper_mutation_modes=7,controls=controls,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
