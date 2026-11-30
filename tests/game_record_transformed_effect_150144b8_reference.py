"""Independent packet semantics, private workspace views and literal guest traces."""
from tools.experiments import game_record_transformed_effect_150144b8_packet as target_packet
from pathlib import Path
from dataclasses import dataclass,replace
import itertools,json,math,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x150144b8;MATRIX=0x150a8050;VECTOR=0x150a7960;ANGLES=0x15145974;RANDOM=0x150ada20;ATAN=0x150484a0;FACTORY=0x15149130;COPY=0x10022ec0
MODE=0x80082fa0;PRE=0x80096688;POST=0x8009668c;RECORD=0x30000;OUTPUT=0x50000
u32=lambda n:n&0xffffffff
signed=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
short=lambda n:((n&65535)^32768)-32768
rounded=lambda x:floating(bits(x))
def divide(x,y):return rounded(x/y if y else math.nan if not x else math.copysign(math.inf,x*math.copysign(1.0,y)))
class MemoryBoundary(Exception):pass
def get(m,p,n=4):
    p=u32(p)
    if p%n or any(p+i not in m for i in range(n)):raise MemoryBoundary(('R',p,n))
    return read(m,p,n)
def store(m,p,v,n=4):
    p=u32(p)
    if p%n or any(p+i not in m for i in range(n)):raise MemoryBoundary(('W',p,n))
    put(m,p,v,n)
@dataclass(frozen=True)
class Case:
    mode:int=0;flag:int=0;first:int=0xff017f40;second:int=0x80208040;h0:int=23;h1:int=-17;rx:int=0x41a00000;ry:int=0xc2340000;random:int=0xffffffff;pre:int=0x3c8efa35;post:int=0x3f490fdb;yaw:int=0x42340000;pitch:int=0xc2b40000;atan:int=0x3f123456;seed:int=0;outcome:int=1;mutation:int=0;phase:int=0;alias:int=0;fault:int=0
    @property
    def record(self):return PRE-0x18 if self.alias==3 else RECORD
    @property
    def output(self):return self.record if self.alias==1 else PRE-40 if self.alias==2 else OUTPUT
def fixture(c):
    m={STACK+c.phase+i:(i*17+165)&255 for i in range(-2048,2048)}
    for p,n in((MODE-16,48),(PRE-64,224),(RECORD-32,224),(OUTPUT-32,320)):
        m.update({p+i:(i*29+90)&255 for i in range(n)})
    for p,v in((MODE,c.mode),(PRE,c.pre),(POST,c.post),(c.record+0x18,c.first),(c.record+0x1c,c.second),(c.record+0xc,c.rx),(c.record+0x10,c.ry)):put(m,p,v)
    put(m,c.record+6,c.h0,2);put(m,c.record+8,c.h1,2);m[c.record+0x15]=20<<2;m[c.record+0x16]=c.flag
    holes={1:(MODE,4),2:(c.record+0xc,4),3:(c.record+0x10,4),4:(c.record+0x18,4),5:(c.record+0x1c,4),6:(PRE,4),7:(POST,4),8:(c.output+61,1),9:(c.output+14,2)}
    if c.fault:
        p,n=holes[c.fault]
        for i in range(n):m.pop(p+i,None)
    return m
def effect(m,c,t):
    if t==MATRIX and c.mutation&1:
        store(m,c.record+0xc,0xc2f00000);store(m,c.record+0x10,0x43000000);store(m,c.record+0x18,0x11223344)
    if t==ANGLES and c.mutation&2:
        store(m,PRE,0x3e800000);store(m,POST,0xbe800000);store(m,c.record+0x18,0x87654321);store(m,c.record+0x1c,0x12131415)
    if t==RANDOM and c.mutation&4:
        store(m,c.record+0x18,0x80ff00ff);store(m,c.record+0x1c,0xffaa7f80);store(m,c.record+6,0x8000,2);store(m,c.record+8,0x7fff,2)
    if t==ATAN and c.mutation&8:
        store(m,c.record+0x1c,0x5577aa33);store(m,POST,0x40000000);store(m,c.record+8,1,2)
    if t==FACTORY and c.mutation&16:
        store(m,PRE,0xbf800000);store(m,POST,0x40400000);m[c.record+0x16]^=0x5a
def matrix_values(c):
    return [bits((1.0 if i%5==0 else 0.0)+((i*7+c.seed*11)%17-8)/16.0)for i in range(16)]
def transform(m,p,a):
    xyz=list(map(floating,a));out=[]
    for axis in range(3):
        f=lambda i:floating(get(m,p+4*i+axis*4))
        left=rounded(rounded(f(0)*xyz[0])+rounded(f(4)*xyz[1]));right=rounded(rounded(f(8)*xyz[2])+f(12));out.append(bits(left+right))
    return out
def initialize(m,p):
    store(m,p+14,300,2)
    for off,v in((16,255),(17,0x2a),(18,255),(13,0),(19,0)):store(m,p+off,v,1)
    for i in range(16):store(m,p+20+i,0,1)
def public(m):return{p:v for p,v in m.items()if not STACK-3072<=p<STACK+3072}
class Semantics:
    def __init__(self,c,initial=None,raw=False):self.c=c;self.m=fixture(c)if initial is None else dict(initial);self.calls=[];self.observed=[];self.raw=raw
    def run(self):
        m=self.m;c=self.c;frame=STACK+c.phase-192;point=frame+56+(4 if self.raw else 0);matrix=point+12;packet=frame+136
        store(m,c.record+0x16,get(m,c.record+0x16,1)|4,1)
        if signed(get(m,MODE))>=2:return
        self.calls.append((MATRIX,(matrix,get(m,c.record+0xc),get(m,c.record+0x10),0)))
        for i,v in enumerate(matrix_values(c)):store(m,matrix+4*i,v)
        effect(m,c,MATRIX)
        self.calls.append((VECTOR,(matrix,0,bits(100.0),0,point,point+4,point+8)))
        for i,v in enumerate(transform(m,matrix,(0,bits(100.0),0))):store(m,point+4*i,v)
        self.calls.append((ANGLES,(point,packet+28,packet+32)));effect(m,c,ANGLES)
        pre=floating(get(m,PRE));yaw=bits(floating(c.yaw)*pre);pitch=bits(floating(c.pitch)*pre)
        first=get(m,c.record+0x18);minimum=first&255;span=first>>8&255
        self.calls.append((RANDOM,()));effect(m,c,RANDOM);selected=(c.random%(span+1)+minimum)&0xffffffff
        first=get(m,c.record+0x18);second=get(m,c.record+0x1c);code0=first>>16&255;code1=first>>24&255
        weight0=bits(float(second&255)/64.0);weight1=bits(float(second>>8&255)/64.0);duration=float(second>>24&255);reciprocal=divide(1.0,duration);rate=bits(float(short(get(m,c.record+8,2)))*reciprocal)
        self.calls.append((ATAN,(bits(float(short(get(m,c.record+6,2)))),bits(float(short(get(m,c.record+8,2)))))));effect(m,c,ATAN)
        value=bits(rounded(float(get(m,c.record+0x1c)>>16&255)/256.0)*floating(get(m,POST)))
        payload_bytes=struct.pack('>4I2H9I',c.record,selected,minimum,span,code0,code1,weight0,weight1,yaw,pitch,c.atan,value,bits(duration),bits(reciprocal),rate)
        assert len(payload_bytes)==56
        self.calls.append((FACTORY,(300,0xffffffff,0x2a,0xffffffff,0,0,56,255,0)));effect(m,c,FACTORY)
        if not c.outcome:return
        initialize(m,c.output);self.calls.append((COPY,(c.output+40,packet,56)));self.observed.append(payload_bytes)
        for i,v in enumerate(payload_bytes):store(m,c.output+40+i,v,1)
class Oracle(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.observed=[]
        super().__init__(words,fixture(c),c,entry=ENTRY,arguments=(c.record,));self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def get(self,p,n):get(self.memory,p,n);return super().get(p,n)
    def put(self,p,v,n):
        if self.recording and(p%n or any(p+i not in self.memory for i in range(n))):raise MemoryBoundary(('W',p,n))
        super().put(p,v,n)
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63 in(4,5,7):
            v=self.f[w>>11&31];fn=w&63;self.f[w>>6&31]=bits(math.sqrt(floating(v))if floating(v)>=0 else math.nan)if fn==4 else v&0x7fffffff if fn==5 else v^0x80000000
        else:super().execute(w)
    def record_call(self,t):
        assert t in(MATRIX,VECTOR,ANGLES,RANDOM,ATAN,FACTORY,COPY),hex(t)
        a=(self.f[12],self.f[14])if t==ATAN else tuple(map(u32,self.arguments({MATRIX:4,VECTOR:7,ANGLES:3,RANDOM:0,FACTORY:9,COPY:3}.get(t,0))))
        self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==COPY:self.observed.append(bytes(self.memory[a[1]+i]for i in range(a[2])))
    def hook(self,t):
        c=self.c;m=self.memory;a=self.calls[-1][1];result=0xa5000002
        if t==MATRIX:
            for i,v in enumerate(matrix_values(c)):store(m,a[0]+i*4,v)
        elif t==VECTOR:
            for p,v in zip(a[4:],transform(m,a[0],a[1:4])):store(m,p,v)
        elif t==ANGLES:store(m,a[1],c.yaw);store(m,a[2],c.pitch)
        elif t==RANDOM:result=c.random
        elif t==ATAN:pass
        elif t==FACTORY:
            effect(m,c,t)
            result=c.output if c.outcome else 0
            if result:initialize(m,result)
        else:
            dest,src,n=a;assert n==56
            for i in range(n):store(m,dest+i,get(m,src+i,1),1)
            result=dest
        if t!=FACTORY:effect(m,c,t)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=u32(result)
        if t==ATAN:self.f[0]=c.atan
def streams():
    target_packet.prepare()
    original=list(struct.unpack('>165I',(O/'original-function.bin').read_bytes()));out=[original]
    for name in('qualified-owner.o','replay-proposed-generic.o'):
        data,refs=payload(O/name,'func_150144B8');syms={n:COPY if n=='memcpy'else int(n.rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};out.append(bound_blob(data,refs,syms))
    assert original==out[2];return out
def cases():
    for mode,outcome in itertools.product((0,1,2,0x7fffffff,0x80000000,0xffffffff),(0,1)):yield Case(mode=mode,outcome=outcome)
    for span,random in itertools.product(range(256),(0,1,255,256,0x80000000,0xffffffff)):yield Case(first=0x80ff0000|(span<<8)|(255-span),random=random,outcome=span&1)
    for flag in range(256):yield Case(flag=flag,seed=flag,second=(flag<<24)|(flag<<16)|(flag<<8)|flag)
    packed=(0,1,255,0xff000000,0x80008000,0xffffffff,0x12345678)
    for a,b in itertools.product(packed,packed):yield Case(first=a,second=b,random=(a^b)&0xffffffff)
    for a,b in itertools.product((-32768,-1,0,1,23,32767),repeat=2):yield Case(h0=a,h1=b)
    for mutation,alias,phase in itertools.product(range(1,32),range(4),(0,8)):yield Case(mutation=mutation,alias=alias,phase=phase)
    for pre,post in itertools.product((0,0x80000000,0x3f800000,0xbf800000,0x7f800000,0x7fc12345),repeat=2):yield Case(pre=pre,post=post)
    retail=json.loads((O/'bindings.json').read_bytes())['retail_float_bits']
    for a,b in itertools.product(packed,packed):yield Case(first=a,second=b,pre=retail['D_80096688'],post=retail['D_8009668C'])
    for fault,mode,outcome in itertools.product(range(1,10),(0,2),(0,1)):yield Case(fault=fault,mode=mode,outcome=outcome)
def finish(m):
    try:m.run();return None
    except MemoryBoundary as e:return e.args
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.events,m.current_pc,m.delay_of,m.all_accesses
def unreachable(w):
    dests={i+1+(((x&65535)^32768)-32768)for i,x in enumerate(w)if x>>26 in(1,4,5,6,7,20,21,22,23)}
    assert w[14]>>16==0x1000 and 16 not in dests;dead={16}
    for mask,branch,target in((75,77,82),(87,89,94),(99,101,106),(128,130,135)):
        x=w[mask];reg=x>>16&31;assert x>>26==12 and x&65535==255
        assert w[branch]>>26==1 and w[branch]>>16&31==1 and w[branch]>>21&31==reg and branch+1+(w[branch]&65535)==target
        assert not(dests&set(range(mask+1,branch+1)))and not(dests&set(range(branch+2,target)))
        dead.update(range(branch+2,target))
    assert w[55]&65535==1 and w[55]>>26==9 and w[57]&63==16
    assert w[67]>>26==5 and w[67]>>21&31==24 and w[67]>>16&31==0 and w[69]==0x0007000d and 69 not in dests
    # The divisor is a snapshotted ANDI-255 value plus1, hence in1..256.
    assert w[49]>>26==12 and w[49]&65535==255 and w[51]>>26==43 and w[52]>>26==35
    dead.add(69);assert len(dead)==14;return dead
def main():
    target_packet.prepare()
    ws=streams();dead=[unreachable(w)for w in ws];visits=[set()for _ in ws];count=faults=0
    for c in cases():
        machines=[]
        for index,w in enumerate(ws):
            model=Semantics(c,raw=index==1)
            try:model.run();wanted=None
            except MemoryBoundary as e:wanted=e.args
            m=Oracle(w,c);failure=finish(m)
            assert(public(m.memory),m.calls,m.observed,failure)==(public(model.m),model.calls,model.observed,wanted),(index,c,'effects/calls/fault',m.calls,model.calls,failure,wanted)
            if failure is None:assert m.r[2]==1 and all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
            visits[index].update((p-ENTRY)//4 for p in m.visits if ENTRY<=p<ENTRY+660);machines.append(m)
        assert state(machines[0])==state(machines[2]),c
        count+=1;faults+=wanted is not None
    assert all(v==set(range(165))-d for v,d in zip(visits,dead)),[len(v)for v in visits]
    cuts=0
    for c in(Case(mode=2),Case(),Case(mutation=31,alias=2,phase=8)):
        end=Oracle(ws[0],c);assert finish(end)is None
        for cut in range(end.all_accesses):
            pair=[]
            for w in(ws[0],ws[2]):
                m=Oracle(w,c);m.cut=cut
                try:m.run();raise AssertionError('missed access cutoff')
                except AccessBoundary:pair.append(m)
            assert state(pair[0])==state(pair[1]),(c,cut);cuts+=1
    q=dict(cases=count,executions=3*count,fault_cases=faults,raw_model_uses_its_own_private_workspace_addresses=True,raw_original_public_effects_and_payload_equal=True,original_guarded_complete_machine_and_trace_equal=True,words_per_stream=165,reachable_words_per_stream=[len(v)for v in visits],provably_unreachable_words=14,unsigned_correction_words=12,zero_divisor_break_words=1,no_incoming_edge_clone_words=1,access_cut_pairs=cuts,saved_state_and_return1_checked=True,hardware_FCSR_or_exception_EPC_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
