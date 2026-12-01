from tools.experiments import game_owner_segment_query_151c87e0_packet as target_packet
"""Independent segment-query protocol; bounded, mutable lower-provider contracts."""
from dataclasses import dataclass, replace
from functools import lru_cache
import itertools, json, struct
from tools.experiments import game_owner_segment_query_151c87e0_compile as r
from tools.tests.game_owner_segment_query_151c87e0_fp32 import bits, floating, arithmetic, self_check
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_actor_state_tick_integration import symbol_rows

O, R = r.O, r.R
ENTRY, DIM, NORM, HIT = 0x151C87E0, 0x1507C3E0, 0x15145128, 0x151451F0
ACTOR, OWNER, ALT, MODELS, MARK, TABLE = 0x100000, 0x110000, 0x120000, 0x130000, 0x140000, 0x800D1C90
u32 = lambda x: x & 0xFFFFFFFF
signed16 = lambda x: ((x & 65535) ^ 32768) - 32768

@dataclass(frozen=True)
class Case:
    identity: int = 1
    model: int = 9
    height: int = 6
    scale: int = bits(1.25)
    norm: int = 1
    hit: int = 1
    mode: int = 0
    alias: int = 0
    phase: int = 0
    fcsr: int = 0
    seed: int = 0

def owner(c): return ACTOR if c.alias else OWNER
def regions(c): return ((ACTOR-16, 0x420), (OWNER-16, 0x420), (ALT-16, 0x420), (MODELS, 0x80), (MARK, 32), (TABLE-16, 780))
def vector(m, p): return tuple(read(m, p+4*i) for i in range(3))
def public(m): return {p:b for p,b in m.items() if not STACK-2048 <= p < STACK+2048}
def public_hash(m,c):
    h=2166136261
    for base,n in regions(c):
        for i in range(n): h=u32((h^m[base+i])*16777619)
    return h

def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-2048,2048)}
    for base,n in regions(c): m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for base in (ACTOR,OWNER,ALT):
        m[base+4]=c.identity&255
        for off, values in ((0x14,(2.25,3.5,-4.75)),(0x34,(-5.,1.,-2.)),(0x40,(8.,7.,9.))):
            for i,v in enumerate(values): put(m,base+off+4*i,bits(v+c.seed*.125))
        put(m,base+0x14C,c.scale)
    for i in range(187): put(m,TABLE+4*i,MODELS+64*(i&1))
    put(m,MODELS+0x1A,c.model,2);put(m,MODELS+64+0x1A,c.model,2)
    return m

class Service:
    def __init__(self,m,c,home=None):
        self.mem=m;self.c=c;self.home=STACK+c.phase if home is None else home;self.frame=self.home-176
        self.calls=[];self.observations=[];self.steps=[];self.fcsr=c.fcsr
    def observe(self,t,args):
        args=tuple(map(u32,args));m=self.mem;f=self.frame
        vectors=() if t==DIM else (vector(m,args[0]),) if t==NORM else tuple(vector(m,p) for p in args[:3])
        self.calls.append((t,args));self.observations.append((t,args,public_hash(m,self.c),vectors,self.fcsr))
        step=dict(target=t,args=args,public_hash=public_hash(m,self.c),vectors=vectors,writes=[],answer=0)
        self.steps.append(step);return step
    def effect(self,t,args,step=None):
        m=self.mem;c=self.c;f=self.frame;before=dict(m) if step is not None else None
        if t==DIM:
            assert args==(ACTOR,f+0x4A,f+0x48,f+0x46)
            for p,v in zip(args[1:],(c.height,0x8001+c.seed,0x7FFF-c.seed)): put(m,p,v,2)
            if c.mode&1:
                for base,off in ((ACTOR,0x14),(owner(c),0x34),(owner(c),0x40)):
                    for i,v in enumerate((31.,-17.,43.)): put(m,base+off+4*i,bits(v+i+c.seed*.25))
                put(m,ACTOR+0x14C,bits(99.));put(m,MODELS+0x1A,0x8000,2);put(m,MODELS+64+0x1A,0x8000,2)
            if c.mode&8: put(m,self.home,ALT)
            answer=0xFEDCBA98
        elif t==NORM:
            assert args==(f+0x70,f+0x70,f+0x6C,f+0x40)
            for i,v in enumerate((.25,-.5,1.)): put(m,args[1]+4*i,bits(v))
            put(m,args[2],bits(17.5+c.seed*.25));put(m,args[3],bits(.125))
            if c.mode&2:
                for off in (0x14,0x18,0x1C,0x34,0x38,0x3C,0x40,0x44,0x48): put(m,owner(c)+off,bits(-101.))
            answer=u32(c.norm)
        else:
            assert t==HIT and args[:3]==(f+0x88,f+0x70,f+0x98) and args[5:]==(f+0x60,f+0x54,f+0x50,f+0x4C)
            for p,base in zip(args[5:7],(11.,21.)):
                for i in range(3): put(m,p+4*i,bits(base+i))
            for p,v in zip(args[7:],(-1.,10.)): put(m,p,bits(v))
            if c.mode&4:
                for p in args[:3]: put(m,p,bits(-333.))
            answer=u32(c.hit)
        put(m,MARK,read(m,MARK)+1);put(m,MARK+4,t)
        if step is not None: step.update(answer=answer,writes=[(p,m[p]) for p in sorted(m) if m[p]!=before.get(p)])
        return answer
    def invoke(self,t,args):
        step=self.observe(t,args);return self.effect(t,tuple(args),step)

def reference(initial,c,home=None):
    m=dict(initial);s=Service(m,c,home);f=s.frame;home=s.home
    def calc(a,b,fn):
        z,flags=arithmetic(a,b,fn,s.fcsr&3);s.fcsr=(s.fcsr&~0x3F000)|flags;return z
    identity=m[ACTOR+4]
    radius=calc(read(m,ACTOR+0x14C),bits(float(signed16(read(m,read(m,TABLE+4*identity)+0x1A,2)))),2) if identity<187 and identity!=255 else bits(50.)
    put(m,f+0xA8,radius);put(m,home,ACTOR)
    s.invoke(DIM,(ACTOR,f+0x4A,f+0x48,f+0x46))
    actor=read(m,home);height=bits(float(signed16(read(m,f+0x4A,2))))
    s.fcsr&=~0x3F000
    zero=floating(height)==0.;s.fcsr=(s.fcsr&~0x800000)|(0x800000 if zero else 0)
    if zero: return m,s,0
    half=calc(height,bits(.5),2)
    center=(read(m,actor+0x14),calc(read(m,actor+0x18),half,0),read(m,actor+0x1C))
    scale=calc(radius,half,3)
    origin=(read(m,owner(c)+0x34),calc(calc(calc(read(m,owner(c)+0x38),center[1],1),scale,2),center[1],0),read(m,owner(c)+0x3C))
    endpoint=(read(m,owner(c)+0x40),calc(calc(calc(read(m,owner(c)+0x44),center[1],1),scale,2),center[1],0),read(m,owner(c)+0x48))
    direction=tuple(calc(a,b,1) for a,b in zip(endpoint,origin))
    for p,v in ((f+0x98,center),(f+0x88,origin),(f+0x70,direction)):
        for i,x in enumerate(v): put(m,p+4*i,x)
    if not s.invoke(NORM,(f+0x70,f+0x70,f+0x6C,f+0x40)):return m,s,0
    args=(f+0x88,f+0x70,f+0x98,read(m,f+0xA8),read(m,f+0x6C),f+0x60,f+0x54,f+0x50,f+0x4C)
    for i,v in enumerate(args[4:]):put(m,f+0x10+4*i,v)
    return m,s,int(bool(s.invoke(HIT,args)))

class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,home=None,entry=ENTRY,arguments=None,connected=None):
        super().__init__(words,fixture(c) if memory is None else memory,c,entry=entry,
            arguments=(ACTOR,owner(c)) if arguments is None else arguments,connected=connected)
        self.c=c;self.initial=dict(self.memory);self.before_f=self.f[:];self.fcsr=c.fcsr
        self.service=Service(self.memory,c,home);self.entries=[]
    def execute(self,w):
        op,fmt,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in (0,1,2,3):
            self.f[fd],flags=arithmetic(self.f[fs],self.f[rt],fn,self.fcsr&3);self.fcsr=(self.fcsr&~0x3F000)|flags
        elif op==17 and fmt==20 and fn==32:
            self.f[fd]=bits(float(((self.f[fs]^0x80000000)-0x80000000)));self.fcsr&=~0x3F000
        elif op==17 and fmt==16 and fn==50:
            self.condition=floating(self.f[fs])==floating(self.f[rt]);self.fcsr=(self.fcsr&~(0x3F000|0x800000))|(0x800000 if self.condition else 0)
        else:super().execute(w)
        self.r[0]=0
    def record_call(self,t):
        assert t in (DIM,NORM,HIT),hex(t)
        args=tuple(map(u32,self.arguments(9 if t==HIT else 4)))
        self.service.fcsr=self.fcsr;self.service.observe(t,args);self.calls.append((t,args));self.events.append(('CALL',t,args))
    def hook(self,t):
        value=self.service.effect(t,self.calls[-1][1])
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=u32(value)

def streams():
    symbols={n:v[1] for _,n,v,_ in symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes()) if n}
    truth=list(struct.unpack('>111I',(O/'original-function.bin').read_bytes()))
    result=[truth]
    for n in ('replay-owner-after-make/src/game/generated_1F4650.c.o.compact','replay-proposed-generated.o','replay-proposed-generic.o','replay-original-target.o'):
        result.append(r.bound_blob(*r.payload(O/n,r.FN),symbols))
    assert sum(a!=b for a,b in zip(result[1],truth))==25 and all(x==truth for x in result[2:])
    return result

def check(words,c,initial=None):
    initial=fixture(c) if initial is None else initial;expected,service,value=reference(initial,c)
    m=Machine(words,c,initial).run()
    assert m.r[2]==value,('return',c,m.r[2],value)
    assert m.calls==service.calls,('calls',c,m.calls,service.calls)
    assert m.service.observations==service.observations,('boundaries',c,[(a,b) for a,b in zip(m.service.observations,service.observations) if a!=b][:1])
    assert public(m.memory)==public(expected),('public bytes',c)
    assert m.fcsr==service.fcsr,('FCSR',c,hex(m.fcsr),hex(service.fcsr))
    assert m.r[16:24]==m.before[16:24] and m.r[28:]==m.before[28:] and m.f[20:]==m.before_f[20:]
    return m

def cases():
    for identity,height,norm,hit,mode,alias,phase in itertools.product(range(256),(0,6),(0,256),(0,-1),(0,7),(0,1),(0,8)):
        yield Case(identity=identity,height=height,norm=norm,hit=hit,mode=mode,alias=alias,phase=phase,seed=identity%7)
    for height,model,scale,rm,mode in itertools.product((-32768,-1,1,32767),(-32768,-1,0,32767),(bits(-1.25),0,0x80000000,bits(1.25)),range(4),(0,7)):
        yield Case(height=height,model=model,scale=scale,fcsr=rm,mode=mode,identity=128)
    for height,phase in itertools.product((0,1,6),(0,8)): yield Case(height=height,phase=phase,mode=15)

def literal_state(m):return (m.memory,m.r,m.f,m.fcsr,m.hi,m.lo,m.condition,m.calls,m.service.observations,m.trace,m.current_pc,m.delay_of,m.all_accesses)

def main():
    target_packet.prepare()
    self_check();programs=streams();count=0;seen=set()
    for c in cases():
        initial=fixture(c);machines=[check(w,c,initial) for w in programs]
        assert all(literal_state(m)==literal_state(machines[0]) for m in machines[2:])
        seen.update(machines[0].visits);count+=1
        if count%4096==0:print(json.dumps(dict(cases_qualified=count)),flush=True)
    missed=[i for i in range(111) if ENTRY+4*i not in seen]
    assert missed==[44,105],missed
    prefixes=0
    for c in (Case(height=0),Case(norm=0),Case(hit=0),Case(mode=15,alias=1,phase=8)):
        complete=check(programs[0],c)
        for cut in range(complete.all_accesses):
            states=[]
            for words in (programs[0],*programs[2:]):
                m=Machine(words,c);m.cut=cut
                try:m.run();raise RuntimeError('access cut did not fire')
                except AccessBoundary:pass
                states.append(literal_state(m))
            assert all(s==states[0] for s in states[1:]);prefixes+=1
    controls=[]
    for label,index,new,c in (
        ('signed-tag',4,0x80820004,Case(identity=200)),
        ('unsigned-model-height',17,0x95F8001A,Case(identity=128,model=-1)),
        ('wrong-height-output-home',5,0x27A50048,Case(height=0)),
        ('wrong-fallback-radius',24,0x3C014250,Case(identity=255)),
        ('wrong-Y-scale-operation',51,0x46003082,Case()),
        ('non-normalized-hit-return',104,0x24020002,Case(hit=256))):
        bad=list(programs[0]);assert bad[index]!=new;bad[index]=new
        try:check(bad,c)
        except (AssertionError,KeyError):controls.append(label)
        else:raise RuntimeError('ineffective control '+label)
    q=dict(cases_per_stream=count,streams=5,executions=count*5,raw_and_four_literal_streams=True,
        all256_unsigned_tags=True,signed_model_and_dimension_extrema=True,four_rounding_modes=True,
        exact_finite_normal_result_arithmetic=True,unsupported_FP_domains_rejected=True,
        bounded_mutable_dimension_normalizer_intersection_contracts=True,original_providers_not_connected=True,
        valid_actor_owner_alias=True,all_public_bytes_and_nine_argument_boundaries=True,
        natural_target_words_executed=109,unreachable_target_word_indices=missed,
        literal_fault_prefix_quads=prefixes,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
if __name__=='__main__':main()
