"""Independent packet semantics, raw C, guarded code and literal access prefixes."""
from tools.experiments import game_record_radial_effect_15013de8_packet as target_packet
from pathlib import Path
from dataclasses import dataclass,replace
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x15013de8;RANDOM=0x150ada20;CREATE=0x15149550;RECORD=0x30000;CONSTANTS=0x80096654
GLOBALS=tuple(range(CONSTANTS,CONSTANTS+40,4));INITIALIZED=tuple(i for i in range(72)if i not in(0x35,0x36,0x37))
u32=lambda n:n&0xffffffff
s16=lambda n:((n&65535)^32768)-32768
class MemoryBoundary(Exception):pass
def get(m,p,n=4):
    p=u32(p)
    if p%n or any(u32(p+i)not in m for i in range(n)):raise MemoryBoundary(('R',p,n))
    return read(m,p,n)
def store(m,p,v,n=4):
    p=u32(p)
    if p%n or any(u32(p+i)not in m for i in range(n)):raise MemoryBoundary(('W',p,n))
    put(m,p,v,n)
@dataclass(frozen=True)
class Case:
    vector:int=0;flag:int=0;mode:int=0;random:int=0;mutation:int=0;phase:int=0;pattern:int=0;alias:int=0
    @property
    def record(self):return RECORD if not self.alias else CONSTANTS-20 if self.alias==1 else CONSTANTS-4
def vector(c):return ((1,-2,3,40,-50),(-32768,32767,-1,-32768,32767),(0,0,0,0,0),(32767,32767,32767,32767,32767),(-1,-1,-1,-1,-1),(12345,-23456,30001,256,-257))[c.vector%6]
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.pattern*13+165)&255 for i in range(-1024,1024)}
    for p,n in((RECORD-32,128),(CONSTANTS-64,192)):
        m.update({p+i:(i*29+c.pattern*11+90)&255 for i in range(n)})
    values=(0x3dcccccd,0x3e4ccccd,0x3f800000,0x40000000,0x40400000,0x3f000000,0xbe800000,0x3e000000,0xbf400000,0x3f800001)
    if c.pattern==-1:values=tuple(row['bits']for row in json.loads((O/'bindings.json').read_bytes())['bindings'])
    specials=(0,0x80000000,1,0x80000001,0x3f800001,0xbf800001,0x7f7fffff,0x7f800000,0xff800000,0x7fc12345)
    for i,(p,v)in enumerate(zip(GLOBALS,values)):put(m,p,specials[(c.pattern-1)%10]if c.pattern>0 and i==(c.pattern-1)//10%10 else v)
    for i,v in enumerate(vector(c)):put(m,c.record+2*i,v,2)
    m[c.record+0x16]=c.flag;m[c.record+0x17]=14;put(m,c.record+0x18,c.mode)
    return m
def effect(m,c,t):
    if t==RANDOM and c.mutation&1:
        for i,p in enumerate(GLOBALS):store(m,p,bits((-1.0 if i&1 else 1.0)*(i+2)/16.0))
        for i in range(5):store(m,c.record+2*i,0x8000+i,2)
        store(m,c.record+0x18,0 if c.mode else 0x80000000)
        m[c.record+0x16]^=0x80
    if t==CREATE and c.mutation&2:
        m[c.record+0x16]^=0x5a;store(m,c.record+0x18,0x87654321)
        store(m,GLOBALS[0],0xbf800000)
def public(m):return{p:v for p,v in m.items()if not STACK-2048<=p<STACK+2048}
def reference(c):
    m=fixture(c);p=STACK+c.phase-72;packet={i:m[p+i]for i in range(72)}
    def field(off,value,n=4):put(packet,off,value,n)
    first,second=s16(get(m,c.record+6,2)),s16(get(m,c.record+8,2))
    m[c.record+0x16]|=4
    a=bits(first*floating(get(m,GLOBALS[0])));b=bits(second*floating(get(m,GLOBALS[1])))
    fixed=[get(m,q)for q in GLOBALS[2:5]]
    for i in range(3):field(4*i,bits(float(s16(get(m,c.record+2*i,2)))))
    for off,v in((0x20,0x6231),(0x22,0x1a4d),(0x24,300),(0x2a,0)):field(off,v,2)
    for off,v in((0x26,0),(0x27,0),(0x28,0),(0x29,255),(0x2d,255),(0x2e,0),(0x2f,0),(0x34,0)):field(off,v,1)
    field(0x30,0);field(0x38,0)
    for off,v in zip((0x3c,0x40,0x44),fixed):field(off,v)
    calls=[(RANDOM,())];effect(m,c,RANDOM);field(0x2c,(c.random&0xffffffff)%56+200,1)
    for off,constant,scale in((0xc,GLOBALS[5],a),(0x14,GLOBALS[6],a),(0x10,GLOBALS[7],b),(0x18,GLOBALS[8],b),(0x1c,GLOBALS[9],b)):
        field(off,bits(floating(get(m,constant))*floating(scale)))
    args=(p,10,1,2 if get(m,c.record+0x18)else 1,255,1);calls.append((CREATE,args))
    observed=bytes(packet[i]for i in range(72));effect(m,c,CREATE)
    return public(m),calls,observed
class Oracle(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.observed=[]
        super().__init__(words,fixture(c),c,entry=ENTRY,arguments=(c.record,))
        self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def get(self,p,n):get(self.memory,p,n);return super().get(p,n)
    def put(self,p,v,n):
        if self.recording and(p%n or any(p+i not in self.memory for i in range(n))):raise MemoryBoundary(('W',p,n))
        super().put(p,v,n)
    def record_call(self,t):
        assert t in(RANDOM,CREATE),hex(t)
        a=tuple(map(u32,self.arguments(0 if t==RANDOM else 6)));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==CREATE:self.observed.append(bytes(self.memory[a[0]+i]for i in range(72)))
    def hook(self,t):
        effect(self.memory,self.c,t)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        self.r[2]=self.c.random&0xffffffff if t==RANDOM else 0x87654321
def streams():
    target_packet.prepare()
    truth=list(struct.unpack('>109I',(O/'original-function.bin').read_bytes()))
    raw,refs=payload(O/'qualified-owner.o','func_15013DE8');syms={n:int(n.rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};raw=bound_blob(raw,refs,syms)
    data,refs=payload(O/'replay-proposed-generic.o','func_15013DE8');guarded=bound_blob(data,refs,syms);assert guarded==truth
    return truth,raw,guarded
def cases():
    for v,mode,rng in itertools.product(range(6),(0,1,0x80000000,0xffffffff),(0,1,55,56,57,0x80000000,0xffffffff)):
        yield Case(vector=v,mode=mode,random=rng,flag=(v*43)&255)
    for flag in range(256):yield Case(flag=flag,mode=flag,random=0xffffffff)
    for pattern in range(1,101):yield Case(pattern=pattern,vector=pattern%6,random=0x80000001,mode=pattern&1)
    for mutation,mode,phase,alias in itertools.product(range(1,4),(0,0xffffffff),(0,8),(0,1,2)):
        yield Case(mutation=mutation,mode=mode,phase=phase,alias=alias,random=0xffffffff,flag=0x81)
    for vector,mode,random in itertools.product(range(6),(0,0xffffffff),(0,0xffffffff)):
        yield Case(vector=vector,mode=mode,random=random,pattern=-1)
def run(m):
    try:m.run();return None
    except MemoryBoundary as e:return e.args
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.events,m.current_pc,m.delay_of,m.all_accesses
def main():
    target_packet.prepare()
    ws=streams();visits=[set(),set(),set()];count=0
    for c in cases():
        expected,calls,packet=reference(c);machines=[]
        for index,w in enumerate(ws):
            m=Oracle(w,c);assert run(m)is None,c
            assert public(m.memory)==expected,(index,c,'memory')
            assert m.calls==calls and m.observed==[packet],(index,c,'packet/calls',m.calls,calls,m.observed,[packet])
            assert m.r[2]==1 and all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
            visits[index].update(set(m.visits)&set(range(ENTRY,ENTRY+436,4)));machines.append(m)
        assert state(machines[0])==state(machines[2]),c
        count+=1
    cuts=0
    for c in(Case(),Case(mode=1,random=0xffffffff,mutation=3),Case(alias=1,mutation=1,phase=8)):
        end=Oracle(ws[0],c);assert run(end)is None
        for cut in range(end.all_accesses):
            pair=[]
            for w in(ws[0],ws[2]):
                m=Oracle(w,c);m.cut=cut
                try:m.run();raise AssertionError('missed access boundary')
                except AccessBoundary:pair.append(m)
            assert state(pair[0])==state(pair[1]),(c,cut);cuts+=1
    controls=[]
    for label,index,change,c in(('missing-flag',5,lambda w:w&~4,Case()),('signed-remainder',ws[1].index(0x0041001b),lambda w:(w&~63)|26,Case(random=0xffffffff)),('stale-mode',ws[1].index(0x8c880018),lambda w:(w&~65535)|0x1c,Case()),('wrong-return',104,lambda w:w+1,Case())):
        changed=ws[1][:];assert changed[index]!=change(changed[index]);changed[index]=change(changed[index]);m=Oracle(changed,c)
        failure=run(m);wanted,calls,packet=reference(c)
        assert failure is not None or public(m.memory)!=wanted or m.calls!=calls or m.observed!=[packet]or m.r[2]!=1,('ineffective',label)
        controls.append(label)
    q=dict(cases=count,executions=count*3,original_raw_guarded_packet_and_public_effects_equal=True,original_guarded_complete_machine_and_trace_equal=True,initialized_packet_bytes=69,guest_padding_also_compared=3,coverage_per_stream=[len(v)for v in visits],words_per_stream=109,access_cut_pairs=cuts,effective_instruction_controls=controls,full_callback_ABI_saved_state_and_result_checked=True,hardware_FCSR_or_exception_EPC_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
