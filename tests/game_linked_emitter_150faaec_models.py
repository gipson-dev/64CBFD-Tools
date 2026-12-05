"""Private finite-input semantic screen; not installation or matching credit."""
from pathlib import Path
from dataclasses import dataclass
import itertools,json,struct,sys
from tools.experiments import game_linked_emitter_150faaec_match as p
R,O=p.R,p.O
from tools.tests.game_linked_emitter_150faaec_fp import prepare as prepare_fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests import game_actor_corner_quad_1506e2cc_fp32 as fp
fp.target_packet.TOOLROOT=p.TOOLROOT
ENTRY=0x150faaec;RNG=0x150ada20;FRNG=0x150ada68;POINT=0x1514470c;EMIT=0x150f4570
RECORD=0x30000;FIRST=0x40000;SECOND=0x40040;PAIRS=0x50000;SCALES=0x60000;MARK=0x70000
COUNT=0x80088b2c;PAIR_PTR=0x80088b30;SCALE_PTR=0x80088b34;BASE=0x800a1db8;SPREAD=0x800a1dbc;STEP=0x800be9a4
U=lambda x:x&0xffffffff;bits=fp.bits
FLOATS=tuple(map(bits,(.125,.75,.375,.5,.25,.625)))
INTS=(0,1,0xffffffff,0x80000000,0x7fffffff,17,254,255)
@dataclass(frozen=True)
class Case:
    accumulator:float=0.;seed:int=0;effects:int=0;rm:int=0;phase:int=0

def public(memory,c):
    h=STACK+c.phase;return {a:v for a,v in memory.items() if not h-2048<=a<h+1024}
def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.seed*13+165)&255 for i in range(-2048,1024)}
    for address,n in ((RECORD,128),(FIRST,64),(SECOND,64),(PAIRS,128),(SCALES,256),(MARK,32),(COUNT,12),(BASE,8),(STEP,4)):
        m.update({address+i:(i*11+c.seed*7+53)&255 for i in range(n)})
    put(m,RECORD+0x28,FIRST);put(m,RECORD+0x2c,SECOND);put(m,RECORD+0x30,bits(c.accumulator))
    m[RECORD+1]=(c.seed*53+128)&255;m[RECORD+0xc]=(c.seed*29+129)&255
    m[COUNT]=16;put(m,PAIR_PTR,PAIRS);put(m,SCALE_PTR,SCALES)
    put(m,BASE,0x3da3d70b);put(m,SPREAD,0x3e3851ec);put(m,STEP,bits((0.,.5,1.)[c.seed%3]))
    for i in range(32):
        m[PAIRS+2*i]=i;m[PAIRS+2*i+1]=(3*i+7)&255;put(m,SCALES+4*i,bits((i+1)*.125))
    return m

def effect(m,c,t,ordinal,counts):
    put(m,MARK,ordinal);put(m,MARK+4,t);put(m,MARK+8,counts.get(EMIT,0))
    if c.effects&1:
        # Table values/pointers and scalar coefficients are live callback state.
        put(m,BASE,bits(.0625));put(m,SPREAD,bits(.125));put(m,STEP,bits(.5))
        if t==POINT:
            m[COUNT]=(3,7,16)[ordinal%3]
            put(m,RECORD+0x2c,FIRST if ordinal&1 else SECOND)
        if t==RNG:
            m[COUNT]=(3,7,16)[ordinal%3];put(m,PAIR_PTR,PAIRS+32*(ordinal&1));put(m,SCALE_PTR,SCALES+64*(ordinal&1))
        if t in (RNG,FRNG):
            m[RECORD+0xc]=(ordinal*19+129)&255;m[RECORD+1]=(ordinal*31+128)&255
    if c.effects&2 and t==EMIT:
        # Bound the adversarial loop while making the post-call reload visible.
        put(m,RECORD+0x30,bits(1.25 if counts[EMIT]==1 else .5))
        put(m,RECORD+0x28,SECOND if ordinal&1 else FIRST)

def point_values(descriptor,ordinal,c):return tuple(bits((descriptor-FIRST)/64.+j*.25+ordinal*.125+c.seed*.0625) for j in range(3))
def draw_value(t,count,c):return FLOATS[(count-1+c.seed)%len(FLOATS)] if t==FRNG else INTS[(count-1+c.seed)%len(INTS)]

def reference(initial,c,inclusive=False,early_tables=False):
    m=dict(initial);counts={RNG:0,FRNG:0,POINT:0,EMIT:0};calls=[];fcsr=c.rm;ordinal=0
    def op(a,b,fn):
        nonlocal fcsr
        value,flags=fp.operation(a,b,fn,fcsr&3);fcsr=fp.update_fcsr(fcsr,flags,condition=bool(value) if fn==60 else None);return value
    def call(t,a=()):
        nonlocal ordinal
        ordinal+=1;counts[t]+=1;calls.append((t,a));effect(m,c,t,ordinal,counts)
        return draw_value(t,counts[t],c) if t in (RNG,FRNG) else point_values(a[0],ordinal,c) if t==POINT else None
    value=call(FRNG)
    new=op(read(m,RECORD+0x30),op(op(read(m,BASE),op(value,read(m,SPREAD),2),0),read(m,STEP),2),0)
    put(m,RECORD+0x30,new)
    def accept():
        flag=op(bits(1.),read(m,RECORD+0x30),60)
        return flag or inclusive and read(m,RECORD+0x30)==bits(1.)
    iterations=0
    while accept():
        iterations+=1;assert iterations<16
        cached=(m[COUNT],read(m,PAIR_PTR),read(m,SCALE_PTR))
        first=call(POINT,(read(m,RECORD+0x28),));second=call(POINT,(read(m,RECORD+0x2c),))
        index=call(RNG)%(cached[0] if early_tables else m[COUNT])
        duration=op(op(call(FRNG),bits(25.),2),bits(30.),0)
        variation=call(FRNG);lifetime=call(RNG)%3+750
        reciprocal=op(bits(1.),duration,3);unit=op(op(variation,bits(1.),2),bits(1.),0)
        pair,scale=cached[1:] if early_tables else (read(m,PAIR_PTR),read(m,SCALE_PTR))
        amount=op(unit,read(m,scale+index*4),2)
        args=(first,second,m[pair+2*index+1],duration,reciprocal,amount,1,lifetime,m[RECORD+0xc],m[RECORD+1])
        call(EMIT,args);put(m,RECORD+0x30,op(read(m,RECORD+0x30),bits(1.),1))
    return dict(memory=public(m,c),calls=calls,fcsr=fcsr,iterations=iterations)

class Oracle(FactoryOracle):
    def __init__(self,words,c):
        super().__init__(words,fixture(c),c,entry=ENTRY,s={},arguments=(RECORD,))
        self.c=c;self.fcsr=c.rm;self.condition=False;self.counts={RNG:0,FRNG:0,POINT:0,EMIT:0};self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:];self.physical_calls=[]
    def execute(self,w):
        op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==0 and fn==27:
            left,right=U(self.r[rs]),U(self.r[rt]);assert right
            self.lo,self.hi=left//right,left%right;self.r[0]=0
        elif op==17 and rs==16 and fn in (0,1,2,3,60):
            value,flags=fp.operation(self.f[fs],self.f[rt],fn,self.fcsr&3);self.fcsr=fp.update_fcsr(self.fcsr,flags,condition=bool(value) if fn==60 else None)
            if fn==60:self.condition=bool(value)
            else:self.f[fd]=value
        else:super().execute(w)
    def record_call(self,t):
        assert t in self.counts,hex(t);n=2 if t==POINT else 10 if t==EMIT else 0;a=tuple(map(U,self.arguments(n)));self.physical_calls.append((t,a));self.counts[t]+=1
        logical=(a[0],) if t==POINT else (tuple(read(self.memory,a[0]+j*4) for j in range(3)),tuple(read(self.memory,a[1]+j*4) for j in range(3)),*a[2:]) if t==EMIT else ()
        self.calls.append((t,logical));self.events.append(('CALL',t,a))
        assert self.counts[EMIT]<16,'Unbounded test callback'
    def hook(self,t):
        ordinal=sum(self.counts.values());effect(self.memory,self.c,t,ordinal,self.counts)
        if t==POINT:
            a=self.physical_calls[-1][1]
            for j,v in enumerate(point_values(a[0],ordinal,self.c)):put(self.memory,a[1]+4*j,v)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+j for j in range(20)];self.lo,self.hi=0xa5000010,0xa5000011
        if t in (RNG,FRNG):
            v=draw_value(t,self.counts[t],self.c)
            if t==RNG:self.r[2]=v
            else:self.f[0]=v
    def observable(self):return dict(memory=public(self.memory,self.c),calls=self.calls,fcsr=self.fcsr,iterations=self.counts[EMIT])

def main():
    backend=prepare_fp();label='selected';report=json.loads((O/(label+'-report.json')).read_bytes())
    raw=R/report['raw_object'];blob,refs=p.payload(raw,p.FN)
    programs=(struct.unpack('>126I',(O/'original-target.bin').read_bytes()),p.bound_blob(blob,refs,p.SYMBOLS),struct.unpack('>126I',(O/'original-target.bin').read_bytes()));coverage=[set(),set(),set()];count=0;controls=set();iterations=set()
    for seed,acc,effects,rm,phase in itertools.product(range(8),(-1.,0.,1.,1.125,2.125,3.875),range(4),range(4),(0,8)):
        c=Case(acc,seed,effects,rm,phase);want=reference(fixture(c),c)
        for i,words in enumerate(programs):
            q=Oracle(words,c).run();assert q.observable()==want,(c,i,'contract',q.calls,want['calls'],q.fcsr,want['fcsr']);coverage[i]|=q.visits
            assert all(q.r[k]==q.initial_gpr[k] for k in (*range(16,24),26,27,28,29,30,31)) and q.f[20:]==q.initial_fpr[20:]
        iterations.add(want['iterations']);count+=1
        if len(controls)<2:
            for name,kw in (('inclusive-limit',{'inclusive':True}),('early-cached-resource-state',{'early_tables':True})):
                if reference(fixture(c),c,**kw)!=want:controls.add(name)
    row=dict(candidate=label,division_qualified_backend=backend,cases=count,executions=count*3,public_memory_logical_calls_values_preserved_registers_modeled_FCSR_equal=True,original_words=len(programs[0]),raw_words=len(programs[1]),covered_original_words=len(coverage[0]),covered_raw_words=len(coverage[1]),covered_normalized_words=len(coverage[2]),normalized_literal_identical_to_original=True,unreached_original=[hex(ENTRY+4*i) for i in range(len(programs[0])) if ENTRY+4*i not in coverage[0]],unreached_raw=[hex(ENTRY+4*i)for i in range(len(programs[1]))if ENTRY+4*i not in coverage[1]],observed_iteration_counts=sorted(iterations),effective_controls=sorted(controls),typed_opaque_helpers=True,helper_original_bodies_connected=False,workspace_pointer_values_abstracted=True,raw_private_frame_aliases_or_fault_or_full_register_identity_claimed=False,native_source_or_whole_image_qualification_complete=False,source_installed=False,matching_credit=0)
    (O/(label+'-semantic-v2.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
