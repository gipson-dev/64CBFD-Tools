"""Independent linked-timer contract, full guest packets and ordered opaque providers."""
from pathlib import Path
from dataclasses import dataclass
import itertools,json,struct,sys
from tools.experiments import game_linked_timer_150dfefc_match as p;from tools.tests import game_linked_timer_150dfefc_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=p.ENTRY;U=lambda n:n&0xffffffff;S16=lambda n:((n&65535)^32768)-32768
RNG,FRNG,HEADER,BURST,LAST=tuple(p.SYMBOLS[n] for n in ('func_150ADA20','func_150ADA68','func_151602C0','func_15107700','func_15107B78'))
ARITY={RNG:0,FRNG:0,HEADER:11,BURST:12,LAST:5}
DELTA=p.SYMBOLS['D_800BE9E4'];OWNER=0x30000;ACTORS=(0x50000,0x51000);OUTPUT,MARK=0x60000,0x70000
@dataclass(frozen=True)
class Case:
    timers:tuple=(-1,-1,-1);delta:int=1;active:int=1;selector_match:bool=True;actor_index:int=0
    rng:tuple=(0,1,2,10,120,128,20,60,140,25,0xffffffff,0x80000000)
    samples:tuple=(0x3e800000,0x3f000000,0x3f400000,0x3e000000)
    coords:tuple=(0x3fa00000,0xc0200000,0x40700000)
    seed:int=0;phase:int=0;mutation:int=0;rm:int=0;entry_csr:object=None
def home(c):return STACK+c.phase
def initial_csr(c):return c.entry_csr if c.entry_csr is not None else c.rm|((c.seed&3)<<2)|((c.seed&8)<<20)
def data(m,a,n):return bytes(m[a+j] for j in range(n))
def public(m,c):return {a:v for a,v in m.items() if not home(c)-2048<=a<home(c)+512}
def actor(c):return ACTORS[c.actor_index]
def fixture(c):
    m={home(c)+j:(j*17+c.seed*13+165)&255 for j in range(-2048,512)}
    regions=((OWNER-16,96),*[(a-16,96) for a in ACTORS],(OUTPUT,96),(MARK,32),(DELTA-4,12))
    assert all(a+n<=home(c)-2048 or a>=home(c)+512 for a,n in regions)
    assert all(a+n<=b or b+k<=a for i,(a,n) in enumerate(regions) for b,k in regions[i+1:])
    for a,n in regions:m.update({a+j:(j*29+c.seed*11+90)&255 for j in range(n)})
    put(m,DELTA,c.delta);put(m,MARK,0)
    for i,a in enumerate(ACTORS):
        put(m,a,c.active if i==c.actor_index else 1);m[a+59]=(c.seed*3+7+i)&255
        for j,v in enumerate(c.coords):put(m,a+20+4*j,v)
    put(m,OWNER+40,actor(c));m[OWNER+44]=m[actor(c)+59]^(0 if c.selector_match else 0x55)
    for j,v in enumerate(c.timers):put(m,OWNER+46+2*j,v,2)
    m[OWNER+1]=c.seed&255;m[OWNER+12]=(255-c.seed)&255;put(m,OWNER+14,100,2);return m
def provider_csr(c,n):return (initial_csr(c)&0x800000)|((c.rm+n)&3)|((n&31)<<2)
def effect(m,c,t,args,n,ri,fi):
    put(m,MARK,read(m,MARK)+1)
    if c.mutation&1:
        m[OWNER+1]=(n*17+c.seed)&255;m[OWNER+12]=(n*23+c.seed)&255
        for a in ACTORS:
            for j in range(3):put(m,a+20+4*j,fp.bits((n+j-7)/4))
    if c.mutation&2:put(m,OWNER+40,ACTORS[1-c.actor_index]);m[OWNER+44]=(n*29)&255
    if c.mutation&4:put(m,DELTA,U(c.delta+n*7))
    if t==HEADER:
        for j in range(6):m[OUTPUT+j]=m[args[0]+j]
        for j in range(12):m[OUTPUT+8+j]=m[args[1]+j]
        for j,v in enumerate(args[2:]):put(m,OUTPUT+20+4*j,v)
        if c.mutation&8:
            for a,length in ((args[0],6),(args[1],12)):
                for j in range(length):m[a+j]=(n*13+j*7)&255
    elif t==BURST:
        for j in range(4):m[OUTPUT+60+j]=m[args[9]+j]
        put(m,OUTPUT+64,args[5]);put(m,OUTPUT+68,args[6]);put(m,OUTPUT+72,args[10]);put(m,OUTPUT+76,args[11])
        if c.mutation&8:
            for j in range(4):m[args[9]+j]=(n*11+j*3)&255
    elif t==LAST:
        for j,v in enumerate(args[1:]):put(m,OUTPUT+80+4*j,v)
    return U(c.rng[ri%len(c.rng)]) if t==RNG else c.samples[fi%len(c.samples)] if t==FRNG else (0 if c.seed&1 else OUTPUT)
def observation(m,c,t,args,csr):
    packets=(data(m,args[0],6),data(m,args[1],12)) if t==HEADER else (data(m,args[9],4),) if t==BURST else ()
    return public(m,c),packets,csr
def reference(initial,c,h=None):
    h=home(c) if h is None else h;frame=h-176;m=dict(initial);calls=[];obs=[];events=[];csr=initial_csr(c);ri=fi=0
    def call(t,args=()):
        nonlocal csr,ri,fi
        args=tuple(map(U,args));calls.append((t,args));obs.append(observation(m,c,t,args,csr));value=effect(m,c,t,args,len(calls),ri,fi);ri+=int(t==RNG);fi+=int(t==FRNG);csr=provider_csr(c,len(calls));return value
    def calc(fn,a,b=0):
        nonlocal csr
        events.append((fn,a,b,csr&3));value,csr=fp.calc(fn,a,b,csr);return value
    cached=read(m,OWNER+40)
    if read(m,cached)==0 or m[OWNER+44]!=m[cached+59]:put(m,OWNER+14,0xffff,2);return m,calls,obs,events,csr
    def advance(off):put(m,OWNER+off,S16(read(m,OWNER+off,2))-read(m,DELTA),2);return S16(read(m,OWNER+off,2))<0
    if advance(46):
        for j in range(3):put(m,frame+148+4*j,calc(13,read(m,cached+20+4*j)))
        m[frame+160]=3;m[frame+161]=255;put(m,frame+162,call(RNG)%11+5,2);m[frame+164]=0;value=call(RNG)
        call(HEADER,(frame+160,frame+148,value%121+50,255,255,255,255,0,0,m[OWNER+12],m[OWNER+1]))
        put(m,OWNER+46,call(RNG)%81+69,2)
    if advance(48):
        count=call(RNG)%3+2;assert 2<=count<=4
        for _ in range(count):
            for j,v in enumerate((174,210,255)):m[frame+140+j]=v
            m[frame+143]=(call(RNG)%61+150)&255
            r0,r1,r2=call(RNG),call(RNG),call(RNG);sample=call(FRNG);product=calc(2,sample,0x41a00000);size=calc(0,product,0x41c80000)
            call(BURST,(cached,S16(r0&255),S16(U(r1%129-63)),S16(r2%21+10),4,0x42200000,size,0,2,frame+140,m[OWNER+12],m[OWNER+1]))
        put(m,OWNER+48,call(RNG)%141+25,2)
    if advance(50):
        r0,r1=call(RNG),call(RNG);call(LAST,(cached,S16(r0&255),S16(U((r1&127)-64)),m[OWNER+12],m[OWNER+1]));put(m,OWNER+50,call(RNG)%26+15,2)
    return m,calls,obs,events,csr
class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False,memory=None,entry=ENTRY,args=None,connected=None):
        super().__init__(words,fixture(c) if memory is None else memory,c,entry=entry,s=p.SYMBOLS,arguments=(OWNER,) if args is None else args,connected=connected)
        self.c=c;self.raw=raw;self.fcsr=initial_csr(c);self.condition=bool(self.fcsr&0x800000);self.observations=[];self.fp_events=[];self.initial=dict(self.memory);self.before_f=self.f[:];self.ri=self.fi=self.provider_count=0
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in (0,2,13):
            a,b=self.f[fs],self.f[ft] if fn!=13 else 0;self.fp_events.append((fn,a,b,self.fcsr&3));self.f[fd],self.fcsr=fp.calc(fn,a,b,self.fcsr)
        else:super().execute(w)
        self.r[0]=0
    def record_call(self,t):
        assert t in ARITY,hex(t);args=tuple(map(U,self.arguments(ARITY[t])));self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append(observation(self.memory,self.c,t,args,self.fcsr));self.provider_count+=1
    def hook(self,t):
        value=effect(self.memory,self.c,t,self.calls[-1][1],self.provider_count,self.ri,self.fi);self.ri+=int(t==RNG);self.fi+=int(t==FRNG)
        for j in range(max(4,ARITY[t])):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in (1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
        if t==FRNG:self.f[0]=value
        self.fcsr=provider_csr(self.c,self.provider_count);self.condition=bool(self.fcsr&0x800000)
    def verify(self):
        m,calls,obs,events,csr=reference(self.initial,self.c)
        assert self.calls==calls,(self.c,'calls',self.calls,calls)
        assert self.observations==obs,(self.c,'observations',next((j for j,(a,b) in enumerate(zip(self.observations,obs)) if a!=b),None))
        assert public(self.memory,self.c)==public(m,self.c) and self.fp_events==events and self.fcsr==csr,(self.c,'public/FP state')
        assert self.r[29]==home(self.c) and self.r[16:24]==self.before[16:24] and self.r[28:]==self.before[28:] and self.f[20:]==self.before_f[20:],(self.c,'ABI')
def streams():
    result=[struct.unpack('>241I',(p.O/'original-target.bin').read_bytes())]
    for name in ('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/name,p.FN);result.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(result)
def corpus():
    times=(-32768,-1,0,1,32767);deltas=(0,1,2,255,256,65535,65536,0xffffffff,0x7fffffff,0x80000000)
    for j in range(320):yield Case(timers=tuple(times[(j//(i+1))%5] for i in range(3)),delta=deltas[j%10],rng=tuple(U(x+j) for x in Case().rng),seed=j%256,phase=(j&1)*8,mutation=(j//5)%16,rm=(j//7)%4,actor_index=(j//11)%2)
    for active,match,rm in itertools.product((0,1),(False,True),range(4)):yield Case(active=active,selector_match=match,rm=rm,seed=rm)
    for value,rm in itertools.product((0,0x80000000,1,0x80000001,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc12345,0x4f000000,0xcf000000),range(4)):yield Case(coords=(value,)*3,samples=(value,)*4,rm=rm)
    for count in range(3):yield Case(timers=(1,-1,1),delta=0,rng=(count,))
def main(*, direct=False):
    fp.main();programs=streams();seen=[set(),set(),set()];count=0;bursts=set();pads=set()
    for c in corpus():
        states=[]
        for side,words in enumerate(programs):q=Machine(words,c,raw=side==1).run();q.verify();seen[side]|=q.visits&set(range(ENTRY,ENTRY+len(words)*4,4));states.append(q)
        a,b,n=states;assert (a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.condition,a.trace,a.calls)==(n.memory,n.r,n.f,n.hi,n.lo,n.fcsr,n.condition,n.trace,n.calls)
        assert (a.memory,a.calls,a.observations,a.fp_events,a.fcsr)==(b.memory,b.calls,b.observations,b.fp_events,b.fcsr)
        bursts.add(sum(t==BURST for t,_ in a.calls));pads.update(packet[0][5] for t,packet in ((t,ob[1]) for (t,_),ob in zip(a.calls,a.observations)) if t==HEADER);count+=1
    assert seen[0]==seen[2]==set(range(ENTRY,ENTRY+964,4))-{ENTRY+4*j for j in (29,132,173,177)} and seen[1]==set(range(ENTRY,ENTRY+(964 if direct else 960),4))-{ENTRY+4*j for j in (29,132,173,177)}
    assert {0,2,3,4}<=bursts and len(pads)>1
    row=dict(cases=count,executions=count*3,original_words_reached=237,raw_words_reached=len(seen[1]),unreachable_duplicate_and_nonzero_divisor_break_words=[29,132,173,177],all_four_rounding_modes=True,burst_counts=sorted(bursts),all_three_narrowed_signed_timers_and_fresh_delta_reads=True,invalid_actor_and_selector_expire_record=True,cached_actor_retained_across_public_state_mutations=True,all_6_header_12_coordinate_and_4_color_bytes_compared_at_calls=True,uninitialized_header_byte5_guest_values=len(pads),all_11_12_and_5_word_packets_and_live_tags=True,opaque_providers_mutate_public_and_exposed_packets=True,normalized_literal_all_register_memory_FP_status_and_accesses_equal=True,raw_all_memory_calls_packets_and_FP_events_equal=True,masked_SSE_only=True,hardware_traps_or_gameplay_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (p.O/'semantic-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
