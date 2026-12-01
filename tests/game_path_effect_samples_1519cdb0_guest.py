"""Private finite ordinary-object path/callback screen; no match credit."""
from dataclasses import dataclass,replace
import itertools,json,struct,sys
from tools.experiments import game_path_effect_samples_1519cdb0_compile as r
from tools.experiments import game_path_effect_samples_1519cdb0_packet as target_packet
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY,CALL=0x1519CDB0,0x1505D1C4
ACTOR,CONTEXT,RECORDS,TABLE,MARK=0x30000,0x60000,0x50000,0x800CC2D0,0x70000
assert all(base+n<=STACK-2048 or base>=STACK+2048 for base,n in
           ((ACTOR,160),(CONTEXT,0x180),(RECORDS,8*40),(MARK,16),(TABLE,26*812)))
u32=lambda x:x&0xFFFFFFFF
signed=lambda x:((x&0xFFFFFFFF)^0x80000000)-0x80000000
byte=lambda x:((x&255)^128)-128
bits=lambda x:struct.unpack('>I',struct.pack('>f',x))[0]
flt=lambda x:struct.unpack('>f',struct.pack('>I',u32(x)))[0]
f32=lambda x:flt(bits(x))
def put(m,p,v,n=4):m.update(zip(range(p,p+n),u32(v).to_bytes(4,'big')[-n:]))
def get(m,p,n=4):return int.from_bytes(bytes(m[p+i] for i in range(n)),'big')
def public(m):return {p:v for p,v in m.items() if not STACK-2048<=p<STACK+2048}
@dataclass(frozen=True)
class Case:
    count:int=2
    head:int=3
    stop:int=1
    scale:int=bits(.25)
    step:int=bits(2.)
    effect:int=28
    mutation:int=0
    phase:int=0
    seed:int=0
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-2048,2048)}
    for base,n in ((ACTOR,160),(CONTEXT,0x180),(RECORDS,8*40),(MARK,16)):
        m.update({base+i:(i*29+c.seed*37+91)&255 for i in range(n)})
    for i in range(26):put(m,TABLE+i*812+0x76,(0,1,32767,32768,65535)[i%5],2)
    for off,v in ((0x94,RECORDS),(0x98,CONTEXT)):put(m,ACTOR+off,v)
    for off,v in ((0x25,8),(0x2C,c.count),(0x2D,c.stop),(0x2E,c.head)):put(m,ACTOR+off,v,1)
    for i in range(3):put(m,ACTOR+0x10+4*i,bits((3.5,-5.,7.)[i]))
    put(m,CONTEXT,TABLE+(c.seed%26)*812);put(m,CONTEXT+0x14C,c.step)
    for i in range(8):
        for j in range(3):put(m,RECORDS+40*i+4*j,bits((i-3.)*(j+1)+.125*(c.seed%4)))
        put(m,RECORDS+40*i+0x1C,bits((.125,.5,1.,2.)[(i+c.seed)%4]))
    return m
def effects(m,c,ordinal):
    put(m,MARK,ordinal+1)
    if c.mutation&1:
        # Captured pointers/spacing must survive changes through the provider.
        put(m,ACTOR+0x94,0x61000);put(m,ACTOR+0x98,0x62000)
        put(m,ACTOR+0x2E,255,1);put(m,CONTEXT+0x14C,bits(100.))
    if c.mutation&2:
        put(m,CONTEXT,TABLE+((c.seed+ordinal+1)%26)*812)
        put(m,ACTOR+0x2D,0,1)
def reference(initial,c):
    m=dict(initial);calls=[]
    context=get(m,ACTOR+0x98);records=get(m,ACTOR+0x94)
    if byte(get(m,ACTOR+0x2C,1))<2:return m,calls
    spacing=f32(flt(get(m,context+0x14C))*flt(c.scale));accumulated=nextSample=0.
    previous=ACTOR+0x10;index=byte(get(m,ACTOR+0x2E,1))-1
    for bounded in range(32):
        if index<0:index=get(m,ACTOR+0x25,1)-1
        record=records+40*index;length=flt(get(m,record+0x1C))
        accumulated=f32(accumulated+length)
        if nextSample<=accumulated:
            owner=get(m,context);fraction=f32(f32(accumulated-nextSample)/length)
            coords=[]
            for j in range(3):
                base=flt(get(m,record+4*j));last=flt(get(m,previous+4*j))
                coords.append(bits(f32(base+f32(f32(last-base)*fraction))))
            offset=signed(u32(owner-TABLE));ownerIndex=(abs(offset)//812)*(-1 if offset<0 else 1)
            args=(*coords,u32(c.effect),u32(ownerIndex),get(m,owner+0x76,2),0,0)
            calls.append((CALL,args));effects(m,c,len(calls)-1)
            nextSample=f32(nextSample+spacing)
        previous=record
        if index==byte(get(m,ACTOR+0x2D,1)):return m,calls
        index-=1
    raise AssertionError('Reference fixture failed to terminate')
class Oracle(FactoryOracle):
    def execute(self,w):
        if w>>26==0 and w&63==38:
            self.r[w>>11&31]=u32(self.r[w>>21&31]^self.r[w>>16&31]);self.r[0]=0
            return
        return super().execute(w)
    def __init__(self,words,m,c):
        self.ordinal=0
        super().__init__(words,m,c,entry=ENTRY,s={},arguments=(ACTOR,c.scale,c.effect))
        self.hi,self.lo,self.condition=0x89ABCDEF,0x76543210,False
    def record_call(self,t):
        assert t==CALL,hex(t)
        a=(self.f[12],self.f[14],self.r[6],self.r[7],
           *(self.get(self.r[29]+16+4*i,4) for i in range(4)))
        self.calls.append((t,tuple(map(u32,a))));self.events.append(('CALL',t,a))
    def hook(self,t):
        assert t==CALL
        effects(self.memory,self.case,self.ordinal);self.ordinal+=1
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
        self.f[:20]=[0xA5000000+i for i in range(20)]
        self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=0xDEADBEEF
def load(label):
    symbols={n:row[1] for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes()) if n}
    blob,refs=r.payload((target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o')),r.FN)
    return tuple(r.bound_blob(blob,refs,symbols))
def compare(c,images):
    initial=fixture(c);expected,calls=reference(initial,c);models=[]
    for name,words in images:
        model=Oracle(words,initial,c)
        try:model.run()
        except AssertionError as error:
            raise AssertionError((name,c,hex(model.current_pc),model.trace[-12:],str(error))) from error
        assert model.calls==calls,('Calls',name,c,model.calls,calls)
        assert public(model.memory)==public(expected),('Public memory',name,c)
        assert model.r[29]==STACK+c.phase
        assert all(model.r[i]==model.before[i] for i in (*range(16,24),28,30,31)),('Saved registers',name,c)
        models.append(model)
    traces=[[event for event in m.trace if not STACK-2048<=event[1]<STACK+2048] for m in models]
    return [trace==traces[0] for trace in traces[1:]]
def main(labels=None):
    target_packet.prepare()
    truth=struct.unpack('>112I',(r.O/'original-func_1519CDB0.bin').read_bytes())
    labels=('selected',) if labels is None else tuple(labels)
    images=[('original',truth)]+[(label,load(label)) for label in labels]
    counts={label:0 for label in labels};total=0
    for seed,(head,stop,scale,mutation) in enumerate(itertools.product(range(8),range(8),(0.,.2,.25,.5,1.,4.),range(4))):
        c=Case(head=head,stop=stop,scale=bits(scale),mutation=mutation,phase=(seed&1)*8,seed=seed)
        equal=compare(c,images)
        for label,ok in zip(labels,equal):counts[label]+=ok
        total+=1
    for count in (-128,-1,0,1,2,127,128,255):
        compare(Case(count=count),images);total+=1
    controls=[]
    for label,index,word in (('wrong-count-threshold',22,0x29C10003),('wrong-record-stride',34,0x2416002C),('wrong-fraction-operation',54,0x46163002)):
        changed=list(truth);changed[index]=word;c=Case()
        caught=False
        try:compare(c,[('negative-control',tuple(changed))])
        except (AssertionError,KeyError,ZeroDivisionError):caught=True
        assert caught,('Ineffective control',label);controls.append(label)
    q=dict(cases=total,executions=total*len(images),labels=labels,calls_and_public_bytes_equal=True,public_access_traces_equal_cases=counts,trace_cases=total-8,
           effective_controls=controls,all_input_proof=False,native_execution=False,connected_real_callee=False,source_installed=target_packet.installed(),matching_credit=0)
    destination='replay-selected-semantic-guest-screen.json' if labels in (('selected',),('production',)) else 'semantic-guest-screen.json'
    (r.O/destination).write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps(q),flush=True)
    return q
