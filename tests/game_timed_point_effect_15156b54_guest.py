"""Finite independent state model plus emitted MIPS execution; no live gameplay claim."""
from dataclasses import dataclass,replace
import itertools,json,math,struct
from tools.experiments import game_timed_point_effect_15156b54_compile as r
from tools.experiments import game_timed_point_effect_15156b54_packet as target_packet
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.experiments.game_actor_classifier_candidates import sections
ENTRY,RNG,POINT,EFFECT=0x15156B54,0x150ADA20,0x15156D24,0x151602C0
OWNER,TABLE,TICKS,OUT,RECORD,MARK=0x30000,0x800DCA30,0x800BE9E4,0x50000,0x60000,0x70000
DISPATCH,REGISTER=0x15149264,0x8008A4E8
put=lambda m,p,v,n=4:m.update(zip(range(p,p+n),(v&((1<<(8*n))-1)).to_bytes(n,'big')))
get=lambda m,p,n=4:int.from_bytes(bytes(m[p+i]for i in range(n)),'big')
u32=lambda x:x&0xFFFFFFFF
s16=lambda x:((x&65535)^32768)-32768
bits=lambda x:struct.unpack('>I',struct.pack('>f',x))[0]
flt=lambda x:struct.unpack('>f',struct.pack('>I',x))[0]
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
@dataclass(frozen=True)
class Case:
    timer:int=0;ticks:int=1;minimum:int=5;maximum:int=11
    rng:tuple=(0x80000000,0xFFFFFFFF,0xFFFFFFFF,0x80000000,0x87654321)
    zero:int=-1;mutation:int=0;phase:int=0;seed:int=0;outcome:int=2
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
    for p,n in((OWNER,64),(TABLE,480),(OUT,256),(RECORD,256),(MARK,16)):
        m.update({p+i:(i*29+c.seed*37+91)&255 for i in range(n)})
    for i in range(30):
        for j,v in enumerate((12.75+i,-26.5-i,31.875+i)):put(m,TABLE+i*16+j*4,bits(v))
    p=TABLE+((c.rng[0]%3)*10+c.rng[1]%10)*16
    if c.zero>=0:put(m,p+(c.zero%3)*4,0x80000000 if c.zero>=3 else 0)
    put(m,OWNER+0x28,c.minimum,2);put(m,OWNER+0x2A,c.maximum,2);put(m,OWNER+0x2C,c.timer,2)
    put(m,TICKS,c.ticks);m[OWNER+0xC]=0xE1;m[OWNER+1]=0x87
    return m
def effects(m,c,kind,ordinal=0):
    p=TABLE+((c.rng[0]%3)*10+c.rng[1]%10)*16
    if kind==POINT and c.mutation&1:
        for j,v in enumerate((-40.5,52.25,6.75)):put(m,p+4*j,bits(v))
        m[OWNER+0xC]=0xFE;m[OWNER+1]=0x81
    if kind==RNG and ordinal==2 and c.mutation&2:
        for j,v in enumerate((99.25,-105.75,7.5)):put(m,p+4*j,bits(v))
        put(m,OWNER+0x28,-32768,2);put(m,OWNER+0x2A,32767,2);put(m,TICKS,0x80000000)
    if kind==EFFECT and c.mutation&4:
        put(m,OWNER+0x28,-1,2);put(m,OWNER+0x2A,-2,2)
    if kind==RNG and ordinal==3 and c.mutation&8:
        m[OWNER+0xC]=0xD7;m[OWNER+1]=0xF1
def reference(initial,c,home=None):
    home=STACK+c.phase if home is None else home;m=dict(initial);calls=[];ordinal=0
    def random():
        nonlocal ordinal
        calls.append((RNG,()));effects(m,c,RNG,ordinal);v=c.rng[ordinal%5];ordinal+=1;return v
    put(m,OWNER+0x2C,get(m,OWNER+0x2C,2)-get(m,TICKS),2)
    if s16(get(m,OWNER+0x2C,2))<0:
        group=random()%3;index=random()%10;p=TABLE+(group*10+index)*16
        if all(flt(get(m,p+4*j))!=0.0 for j in range(3)):
            calls.append((POINT,(p,m[OWNER+0xC])));effects(m,c,POINT)
            third=random();header=(3,255,*((third%11+5).to_bytes(2,'big')),0,m[home-15])
            position=tuple(u32(math.trunc(flt(get(m,p+4*j))))for j in range(3))
            size=random()%156+100
            args=(home-20,home-32,size,255,255,255,255,0,0,m[OWNER+0xC],m[OWNER+1])
            calls.append((EFFECT,args,header,position));effects(m,c,EFFECT)
        final=random();maximum=s16(get(m,OWNER+0x2A,2));minimum=s16(get(m,OWNER+0x28,2))
        divisor=u32(maximum+1)
        if divisor==0:return m,calls,True
        put(m,OWNER+0x2C,final%divisor+minimum,2)
    return m,calls,False
class DivideBreak(Exception):pass
class Oracle(FactoryOracle):
    def __init__(self,words,m,c,entry=ENTRY,connected=None):
        self.ordinal=0;self.home=STACK+c.phase;self.connected_mode=connected is not None
        super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=(OWNER,))
        self.observed=[];self.break_seen=False
    def execute(self,w):
        if w>>26==0 and w&63==27 and self.r[w>>16&31]==0:
            self.hi=self.r[w>>21&31];self.lo=0xFFFFFFFF;return
        if w>>26==0 and w&63==13:self.break_seen=True;raise DivideBreak
        return super().execute(w)
    def record_call(self,t):
        counts={RNG:0,POINT:2,EFFECT:11,ENTRY:1,0x1515D5F8:10,0x1516037C:5,0x15167A68:6,0x1515F10C:1,0x10022EC0:3}
        assert t in counts,hex(t)
        args=tuple(map(u32,self.arguments(counts[t])))
        if t==ENTRY:self.home=self.r[29]
        if t==EFFECT:
            self.observed.append((t,args,tuple(self.get(args[0]+i,1)for i in range(6)),tuple(self.get(args[1]+4*i,4)for i in range(3))))
        else:self.observed.append((t,args))
        self.calls.append((t,args));self.events.append(('CALL',t,args))
    def hook(self,t):
        a=self.calls[-1][1];answer=0xDEADBEEF
        if t==RNG:
            effects(self.memory,self.case,t,self.ordinal);answer=self.case.rng[self.ordinal%5];self.ordinal+=1
        elif t in(POINT,EFFECT):effects(self.memory,self.case,t)
        elif t==0x1515D5F8:answer=RECORD if self.case.outcome else 0
        elif t==0x15167A68:answer=OUT if self.case.outcome==2 else 0
        elif t==0x1515F10C:pass
        elif t==0x10022EC0:
            assert a[2]==6
            for i in range(6):self.memory[a[0]+i]=self.memory[a[1]+i]
            answer=a[0]
        else:raise AssertionError(hex(t))
        for i in range(4):self.put(self.r[29]+i*4,0xB5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi=self.lo=0xA5000010;self.r[2]=u32(answer)
def load(label='selected'):
    blob,refs=r.payload((target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o')),r.FN)
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    return tuple(r.bound_blob(blob,refs,syms))
def truth():return struct.unpack('>116I',(r.O/'original-func_15156B54.bin').read_bytes())
def corpus():
    for seed,(group,index,zero,mutation)in enumerate(itertools.product(range(3),range(10),(-1,0,1,2,3,4,5),(0,1,2,4,7,8,15))):
        yield Case(rng=(0xFFFFFFFC+group,0xFFFFFFF0+index,0xFFFFFFFF,0x80000000,0x87654321),zero=zero,mutation=mutation,phase=(seed&1)*8,seed=seed)
    for seed,(timer,ticks)in enumerate(itertools.product((-32768,-1,0,1,32767,32768,65535),(0,1,32767,32768,0x7FFFFFFF,0x80000000,0xFFFFFFFF))):
        yield Case(timer=timer,ticks=ticks,seed=seed)
    for minimum,maximum in itertools.product((-32768,-1,0,1,32767),(-32768,-2,0,1,32767)):
        yield Case(minimum=minimum,maximum=maximum)
def compare(c,images):
    initial=fixture(c);expected,calls,broken=reference(initial,c);models=[]
    for label,words in images:
        m=Oracle(words,initial,c)
        try:m.run()
        except DivideBreak:assert broken
        assert m.break_seen==broken,(label,c)
        assert m.observed==calls,('Calls',label,c,m.observed,calls)
        # Divide-by-zero HI is implementation-defined; only a common guest prefix is claimed below.
        assert public(m.memory)==public(expected),('Public bytes',label,c)
        models.append(m)
    a=[[e for e in m.trace if not STACK-4096<=e[1]<STACK+4096]for m in models]
    assert all(x==a[0]for x in a),('Public access order',c)
    return models
def connected_screen(images):
    code={}
    for fn in('func_151602C0','func_1516037C'):
        entry=int(fn[5:],16);blob=(r.O/('original-'+fn+'.bin')).read_bytes()
        code.update(zip(range(entry,entry+len(blob),4),struct.unpack('>%dI'%(len(blob)//4),blob)))
    table=sections(r.B/'conker/build/conker.us.elf')['.game_data'];at=REGISTER-table[0]
    assert struct.unpack_from('>I',table[1],at+7*4)[0]==ENTRY
    rom=(r.R/'conker/conker.us.bin').read_bytes();off=0x2D4B0+DISPATCH-0x15000000
    caller=struct.unpack_from('>45I',rom,off);code.update(zip(range(DISPATCH,DISPATCH+180,4),caller))
    executions=0
    for seed,(outcome,mutation,phase,dispatch)in enumerate(itertools.product(range(3),(0,1,2,7),(0,8),(False,True))):
        c=Case(outcome=outcome,mutation=mutation,phase=phase,seed=seed);initial=fixture(c)
        # Dispatcher decrements a different lifetime and selects table entry7; it ignores V0.
        initial[OWNER+0xD]=0;put(initial,OWNER+0xE,100,2);initial[OWNER+0x10]=255;initial[OWNER+0x11]=7
        initial.update(zip(range(REGISTER,REGISTER+64),table[1][at:at+64]));models=[]
        for label,words in images:
            allcode=dict(code);allcode.update(zip(range(ENTRY,ENTRY+len(words)*4,4),words))
            m=Oracle(caller if dispatch else words,initial,c,entry=DISPATCH if dispatch else ENTRY,connected=allcode).run()
            models.append(m);executions+=1
        assert all(m.observed==models[0].observed and public(m.memory)==public(models[0].memory)for m in models)
        effect=next(x for x in models[0].observed if x[0]==EFFECT)
        if outcome==2:
            packet=bytearray(effect[2]);packet[0]|=2
            assert bytes(models[0].memory[OUT+14+i]for i in range(6))==packet
            assert get(models[0].memory,OUT+20)==RECORD
        assert any(x[0]==0x1515D5F8 for x in models[0].observed)
    return executions
def main():
    target_packet.prepare()
    label='production'if target_packet.installed()else'selected'
    images=[('original',truth()),(label,load(label))];cases=0
    for c in corpus():compare(c,images);cases+=1
    controls=[]
    for label,i,w in(('wrong-timer-field',8,0xA618002A),('wrong-point-stride',30,0x000360C0),
                      ('wrong-owner-byte',50,0x92050001),('wrong-opaque-header-address',93,0x27A4005E)):
        bad=list(truth());bad[i]=w
        try:compare(Case(zero=0)if label=='wrong-point-stride'else Case(),[(label,tuple(bad))])
        except(AssertionError,KeyError):controls.append(label)
        else:raise AssertionError(('Ineffective control',label))
    # Both images preserve the implementation-defined zero-divisor prefix and original BREAK7.
    c=Case(maximum=-1);states=[]
    for _,words in images:
        m=Oracle(words,fixture(c),c)
        try:m.run()
        except DivideBreak:pass
        assert m.break_seen;states.append((m.observed,public(m.memory)))
    assert states[0]==states[1]
    connected=connected_screen(images)
    q=dict(function=r.FN,cases=cases,executions=cases*2,connected_original_consumer_and_dispatcher_executions=connected,
        both_stack_phases=True,all_six_header_bytes_checked=True,all480_table_and64_owner_bytes_compared=True,
        RNG_order_width_timer_wrap_coordinate_reloads_and_bounds_reloads=True,public_access_order_equal=True,
        original_void_table_callback_index=7,original_consumer_copies_six_bytes=True,
        dynamic_zero_divisor_guest_prefix_and_BREAK7_preserved=True,effective_controls=controls,
        native_execution=False,all_input_proof=False,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
