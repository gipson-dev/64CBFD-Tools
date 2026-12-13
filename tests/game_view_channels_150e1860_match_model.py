"""Independent four-channel reference and existing bounded MIPS FP oracle."""
from tools.experiments.game_view_channels_150e1860_match import *
from dataclasses import dataclass,replace,asdict
import itertools,math
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
ENTRY=0x150E1860;QUERY=0x1509BE40;SUBMIT=0x1509BFB0;SMOOTH=0x150495B0
VIEW=0x30000;SIZE=0x9A0;GLOBALS=tuple(range(0x80088990,0x800889E0,4))
bits,floating,u32=fp.bits,fp.floating,fp.u32

@dataclass(frozen=True)
class Case:
    replies:tuple=(1,0,1,0,1)
    flags:int=0x13579BDF
    colors:tuple=tuple(bits(v)for v in(63.75,255.5,256.25,511.5))
    current:tuple=tuple(bits(v)for v in(10.,30.,90.,200.))
    velocity:tuple=tuple(bits(v)for v in(1.,-2.,3.,-4.))
    dt:int=bits(.125)
    mode:int=0
    phase:int=0
    fcsr:int=0

def fixture(c):
    m={STACK+i:(i*17+0xA5)&255 for i in range(-1024,512)}
    m.update({VIEW+i:(i*19+0xA5)&255 for i in range(-16,SIZE+16)})
    put(m,VIEW+0x84,c.flags);put(m,VIEW+0x7B4,c.dt)
    values=c.current+tuple(bits(v)for v in(12.,34.,56.,78.))+c.velocity+(0x4010,0x4020,0x4030,0x4040)+(0x3010,0x3020,0x3030,0x3040)
    for p,v in zip(GLOBALS,values):put(m,p,v)
    return m

def public(m):return{a:v for a,v in m.items()if not STACK-1024<=a<STACK+512}
def snapshot(m):return(read(m,VIEW+0x84),read(m,VIEW+0x7B4),*(read(m,p)for p in GLOBALS))
def conversion(word):
    value=floating(word)
    return u32(math.trunc(value))&255 if math.isfinite(value)and -1.<value<4294967296. else 255

def effect(m,c,t,args,ordinal):
    if t==QUERY:
        if c.mode&1:
            put(m,VIEW+0x84,read(m,VIEW+0x84)^0xF0F0FFFF)
            put(m,VIEW+0x7B4,bits(.125*ordinal))
            if ordinal<4:
                p=GLOBALS[12+ordinal];put(m,p,read(m,p)^0x11)
                p=GLOBALS[16+ordinal-1];put(m,p,read(m,p)^0x20)
        return u32(c.replies[ordinal-1])
    if t==SMOOTH:
        put(m,args[0],c.colors[ordinal-1]);put(m,args[2],bits(float(ordinal)))
        if c.mode&2:
            put(m,VIEW+0x7B4,bits(.25*ordinal));put(m,VIEW+0x84,read(m,VIEW+0x84)^0x108)
            put(m,GLOBALS[4+ordinal-1],bits(-float(ordinal)))
        return 0xABCDEF00+ordinal
    assert t==SUBMIT
    if c.mode&4:
        put(m,VIEW+0x84,read(m,VIEW+0x84)^0x80000001)
        for j,p in enumerate(GLOBALS[:4]):put(m,p,bits(17.25+ordinal*31+j))
    return 0x12340000+ordinal

def reference(initial,c,provider=None):
    m=dict(initial);calls=[];observations=[];counts={}
    def call(t,*args):
        args=tuple(map(u32,args));calls.append((t,args));observations.append(snapshot(m));counts[t]=counts.get(t,0)+1
        return effect(m,c,t,args,counts[t])if provider is None else provider(m,c,t,args,counts[t])
    put(m,VIEW+0x84,read(m,VIEW+0x84)|0x10);active=False
    for i in range(4):
        if call(QUERY,1,read(m,GLOBALS[12+i]),6,0x9000):
            put(m,GLOBALS[4+i],bits(192.));active=True
            put(m,VIEW+0x84,read(m,VIEW+0x84)|0x80021010)
        else:put(m,GLOBALS[4+i],bits(255.))
        call(SMOOTH,GLOBALS[i],read(m,GLOBALS[4+i]),GLOBALS[8+i],bits(4.),bits(6.),read(m,VIEW+0x7B4))
        call(SUBMIT,1,read(m,GLOBALS[16+i]),0x12,conversion(read(m,GLOBALS[i])))
    if not active:put(m,VIEW+0x84,read(m,VIEW+0x84)&0x7FFDEFFF)
    flags=read(m,VIEW+0x84)
    result=call(QUERY,1,0x403D,6,0x2000)
    # The last provider may mutate flags; retail reloads after this call too.
    flags=read(m,VIEW+0x84)
    put(m,VIEW+0x84,flags&0x7FFFFFFF if result else flags|0x80000000)
    return m,calls,observations

class Oracle(fp.Oracle):
    def __init__(self,words,c,entry=ENTRY,connected=None,memory=None,arguments=None):
        self.c=c
        FactoryOracle.__init__(self,words,fixture(c)if memory is None else memory,c,entry=entry,arguments=(VIEW,)if arguments is None else arguments,connected=connected)
        self.initial=dict(self.memory);self.before_f=self.f[:];self.fcsr=c.fcsr;self.counts={};self.observations=[]
    def record_call(self,t):
        assert t in(QUERY,SUBMIT,SMOOTH,ENTRY),hex(t)
        args=tuple(map(u32,self.arguments(6 if t==SMOOTH else 1 if t==ENTRY else 4)))
        self.calls.append((t,args));self.events.append(('CALL',t,args));self.counts[t]=self.counts.get(t,0)+1;self.observations.append(snapshot(self.memory))
    def clobber(self,value):
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=u32(value)
    def hook(self,t):self.clobber(effect(self.memory,self.c,t,self.calls[-1][1],self.counts[t]))

def streams():
    data,refs=payload(O/'candidate-v7-0-implicit-owner.o',FN)
    return tuple(bound_blob(data,refs,SYMBOLS)),struct.unpack('>147I',(O/'original-target.bin').read_bytes())

def state(m):return(m.memory,m.r,m.f,m.fcsr,m.hi,m.lo,m.calls,m.observations,m.trace,m.current_pc,m.delay_of,m.condition)
def check(ws,c):
    m=Oracle(ws,c).run();expected,calls,observations=reference(m.initial,c)
    assert m.calls==calls,(c,'calls',m.calls,calls)
    assert m.observations==observations,(c,'snapshots',m.observations,observations)
    assert public(m.memory)==public(expected),(c,'memory')
    assert m.fcsr==c.fcsr,(c,'FCSR',hex(m.fcsr),hex(c.fcsr))
    assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
    return m

def cases():
    replies=list(itertools.product((0,1),repeat=5))+[(0xFFFFFFFF,0x80000000,2,0xFFFFFFFF,0x80000000)]
    yield from(Case(replies=q,flags=f,mode=mode,phase=phase,fcsr=rm|0x54)for q,f,mode,phase,rm in itertools.product(replies,(0,0xFFFFFFFF,0x13579BDF),(0,7),(0,8),range(4)))
    values=(0,0x80000000,bits(-.5),bits(-1.),bits(63.75),bits(192.),bits(255.),bits(256.),bits(511.5),bits(2147483520.),bits(2147483648.),bits(4294967040.),bits(4294967296.),0x7F800000,0xFF800000,0x7FC00001)
    yield from(Case(colors=(v,)*4,mode=mode,fcsr=rm|0x54)for v,mode,rm in itertools.product(values,(0,7),range(4)))

def main():
    dest=O/'model-v13.json';assert not dest.exists()
    for n in('schedule-v11','interface-v12'):assert json.loads((O/(n+'.json')).read_bytes())['passed']
    raw,truth=streams();count=0;visits=set()
    for c in cases():
        a,b=check(raw,c),check(truth,c)
        assert(a.memory,a.r,a.f,a.fcsr,a.hi,a.lo,a.calls,a.observations)==(b.memory,b.r,b.f,b.fcsr,b.hi,b.lo,b.calls,b.observations),(c,'final raw/original')
        visits.update(b.visits);count+=1
    missed=[i for i in range(147)if ENTRY+4*i not in visits]
    row=dict(passed=True,cases=count,runs=2*count,raw_and_original_complete_final_state_equal=True,independent_reference=True,call_and_snapshot_count=13,reachable_words=147-len(missed),unexecuted_indices=missed,four_rounding_modes_and_sticky_flags=True,unsigned_fallbacks_guest_only=True,raw_fault_prefix_identity_claimed=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
