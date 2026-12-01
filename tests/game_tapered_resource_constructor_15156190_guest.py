"""Independent ordered field model, seeded retained bytes and helper/caller ISA."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_tapered_resource_constructor_15156190_compile as r
from tools.experiments import game_tapered_resource_constructor_15156190_packet as target_packet
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.game_paired_float_approach_1505a250_oracle import bits,floating
ENTRY,ALLOC,ZERO,WRAPPER=0x15156190,0x15167A68,0x100226F0,0x15156388
INPUT,OUTPUT,MARK=0x30000,0x50000,0x70000
u32=lambda n:n&0xFFFFFFFF
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
put=lambda m,p,v,n=4:m.update(zip(range(p,p+n),(v&((1<<(8*n))-1)).to_bytes(n,'big')))
get=lambda m,p,n=4:int.from_bytes(data(m,p,n),'big')
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
@dataclass(frozen=True)
class Case:
    seed:int=0;kind:int=0;slot:int=255;extra:int=0;context:int=0;outcome:int=1;mutation:int=0;alias:int=0;phase:int=0
def pointer(c):return OUTPUT if c.alias else INPUT
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
    for p,n in((INPUT,64),(OUTPUT-16,192),(MARK,16)):m.update({p+i:(i*29+c.seed*37+91)&255 for i in range(n)})
    p=pointer(c)
    for i,off in enumerate((0,4,8,12,16,20,24,28,48)):
        put(m,p+off,bits((1.,-2.,3.,.25,-.75,1.5,2.,-.5,4.)[(i+c.seed)%9]))
    put(m,p+42,(0x8000,0x7FFF,0,0xFFFF)[c.seed%4],2);put(m,p+44,c.seed*257,2)
    put(m,p+54,0x8001+c.seed,2);put(m,p+56,0x7FFF-c.seed,2)
    return m
def effect(m,c):
    put(m,MARK,0x13579BDF)
    if c.mutation:
        p=pointer(c)
        for i in range(32,60):m[p+i]^=(i*3+0x55)&255
        put(m,p+48,bits(-7.5));put(m,p+12,bits(.125));put(m,p+24,bits(3.))
def reference(initial,c):
    m=dict(initial);p=pointer(c);out=OUTPUT if c.outcome else 0
    calls=[(ALLOC,(83 if c.kind&255==1 else 44,u32(c.context),u32(c.extra+152),1,c.slot&255,1))]
    effect(m,c)
    if not out:return m,calls,0
    put(m,out+94,0,2)
    for j in range(4):
        value=get(m,p+36+j,1)
        if j==3:
            for off in(96,98,110):put(m,out+off,0,2)
        put(m,out+100+j,value,1)
    for j in range(4):
        value=get(m,p+32+j,1)
        if j==3:put(m,out+126,0,2)
        put(m,out+116+j,value,1)
    for j in range(4):put(m,out+132+j,get(m,p+32+j,1),1)
    position=data(m,p,12)
    m.update(zip(range(out+40,out+52),position));m.update(zip(range(out+16,out+28),position))
    for dest,direction,speed in((28,12,24),(32,16,24),(36,20,24),(52,12,28),(56,16,28),(60,20,28)):
        put(m,out+dest,bits(floating(get(m,p+direction))*floating(get(m,p+speed))))
    for dest,src,n in((64,40,1),(66,42,2),(68,44,2),(72,48,4),(76,52,1),(78,54,2),(80,56,2)):
        put(m,out+dest,get(m,p+src,n),n)
    calls.append((ZERO,(out+136,16)))
    for i in range(16):m[out+136+i]=0
    return m,calls,out
class Oracle(FactoryOracle):
    def __init__(self,words,m,c,entry=ENTRY,connected=None,arguments=None):
        super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=arguments or(pointer(c),c.kind,c.extra,c.slot,c.context))
        self.before_f=self.f[:]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn==2:self.f[fd]=bits(floating(self.f[fs])*floating(self.f[ft]));self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        n={ALLOC:6,ZERO:2,ENTRY:5,0x10003C6C:5,0x15168A4C:2}[t]
        args=tuple(map(u32,self.arguments(n)));self.calls.append((t,args));self.events.append(('CALL',t,args))
    def hook(self,t):
        c=self.case;a=self.calls[-1][1];answer=0xDEADBEEF
        if t in(ALLOC,0x10003C6C):effect(self.memory,c);answer=OUTPUT if c.outcome else 0
        elif t==ZERO:
            assert a[1]==16
            for i in range(16):self.memory[a[0]+i]=0
        elif t==0x15168A4C:
            # Descriptor provider remains bounded; execute real allocator's stores.
            pass
        else:raise AssertionError(hex(t))
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi=self.lo=0xA5000010;self.r[2]=u32(answer)
def truth():return struct.unpack('>126I',(r.O/'original-func_15156190.bin').read_bytes())
def load(label='selected'):
    b,refs=r.payload((target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o')),r.FN)
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    return tuple(r.bound_blob(b,refs,syms))
def corpus():
    for n in range(256):yield Case(seed=n,kind=n,slot=255-n,extra=(0,0x7FFFFFFF,0xFFFFFF68,0xFFFFFFFF)[n%4],context=u32(n*0x1020304),outcome=n%3!=0,mutation=n&1)
    for n,(kind,slot,outcome,mutation,alias,phase)in enumerate(itertools.product((0xABCD0000,0xABCD0001,0xABCD00FF),(0x12340000,0x123400FF),(0,1),(0,1),(0,1),(0,8))):
        yield Case(seed=n+256,kind=kind,slot=slot,extra=u32(-152),context=0x80000000,outcome=outcome,mutation=mutation,alias=alias,phase=phase)
def compare(c,images):
    initial=fixture(c);wanted,calls,answer=reference(initial,c);models=[]
    for label,words in images:
        m=Oracle(words,initial,c).run()
        assert m.calls==calls,('Calls',label,c,m.calls,calls)
        assert m.r[2]==answer,('Return',label,c)
        assert public(m.memory)==public(wanted),('Public bytes',label,c,[(hex(k),v,wanted.get(k))for k,v in public(m.memory).items()if v!=wanted.get(k)][:5])
        assert m.f[20:]==m.before_f[20:],('Saved FPR',label,c)
        models.append(m)
    traces=[[e for e in m.trace if not STACK-4096<=e[1]<STACK+4096]for m in models]
    assert all(t==traces[0]for t in traces),('Public access order',c)
    return models
def connected():
    rom=(r.R/'conker/conker.us.bin').read_bytes();code={}
    alloc=(r.O/'original-func_15167A68.bin').read_bytes();zero=rom[0x226F0:0x22790]
    assert(r.O/'original-bzero.bin').read_bytes()==zero
    for va,blob in((ALLOC,alloc),(ZERO,zero)):
        code.update(zip(range(va,va+len(blob),4),struct.unpack('>'+str(len(blob)//4)+'I',blob)))
    executions=0
    for c in(Case(kind=k,slot=s,outcome=o,mutation=u,seed=k+s)for k,s,o,u in itertools.product((0,1,255),(0,255),(0,1),(0,1))):
        initial=fixture(c);wanted,_,answer=reference(initial,c)
        if answer:wanted[OUTPUT+1]=c.context&255;wanted[OUTPUT+12]=c.slot&255
        for words in(truth(),load()):
            m=Oracle(words,initial,c,connected=code).run()
            assert m.r[2]==answer and public(m.memory)==public(wanted),('Connected allocator/bzero',c)
            assert m.f[20:]==m.before_f[20:]
            executions+=1
    return executions
def main():
    target_packet.prepare()
    label='production'if target_packet.installed()else'selected'
    images=[('original',truth()),(label,load(label))];count=0
    for c in corpus():compare(c,images);count+=1
    controls=[]
    for label,i,w in(('wrong-color',31,truth()[31]^1),('wrong-multiply',82,truth()[82]^64),('wrong-lifetime',106,truth()[106]^2),('wrong-return',120,truth()[120]^4)):
        bad=list(truth());bad[i]=w
        try:compare(Case(kind=1,seed=19,mutation=1),[(label,bad)])
        except(AssertionError,KeyError,ValueError):controls.append(label)
        else:raise AssertionError(('Ineffective guest control',label))
    n=connected()
    report=dict(function=r.FN,cases=count,executions=count*2,connected_original_allocator_and_bzero_executions=n,
        all256_kind_and_slot_bytes=True,upper_register_bits_and_wrapped_size=True,provider_mutations=True,
        packet_output_aliases=True,all_retained_public_bytes_and_ordered_accesses=True,return_pointer_or_null=True,
        numeric_scope='finite nearest rounding; arbitrary FP operation bit patterns covered by symbolic proof',
        effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
