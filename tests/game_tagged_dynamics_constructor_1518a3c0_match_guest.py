"""Independent constructor reference with literal RNG, factory and copy code."""
from tools.experiments.game_tagged_dynamics_constructor_1518a3c0_match import *
from dataclasses import dataclass,replace
import itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=0x1518a3c0;RNG=0x150ada20;FACTORY=0x151580b0;COPY=0x10022ec0;ALLOC=0x15167a68;ATTACH=0x1515d480;CLOCK=0x1515d440
POINTS=(0x30000,0x31000,0x32000,0x33000);OUTPUT=0x70000;MARK=0x80000;TABLE=0x8008d5b0;COUNT=0x80082fa0;SEED=0x800885b0;U=lambda x:x&0xffffffff;MASK64=(1<<64)-1
PROGRAMS={n:struct.unpack('>'+str(q['words'])+'I',(O/'interfaces-v8'/(n+'.bin')).read_bytes())for n,q in json.loads((O/'interfaces-v8.json').read_bytes())['captures'].items()}
@dataclass(frozen=True)
class Case:
    alloc:int=1;alternate:int=0;kind:int=7;duration:int=60;mode:int=255;parameter:int=0x81234567;extra:int=0;count:int=1;mutation:int=0;count_mutation:int=0;real:int=1;seed:int=0;phase:int=0;alias:int=0;draw:int=1
    scale:int=0x3f800000;first:int=0xc0000000;second:int=0x3f400000
def pointers(c):return(POINTS[0],POINTS[0]if c.alias==1 else POINTS[1],POINTS[0]if c.alias in(1,2)else POINTS[2],POINTS[1]if c.alias==2 else POINTS[0]if c.alias==1 else POINTS[3])
def args(c):
    p,r,v,a=pointers(c);return tuple(map(U,(p,r,c.scale,v,a,c.first,c.second,c.kind,c.duration,c.alternate,c.extra,c.mode,c.parameter)))
def data(m,p,n):return bytes(m[p+i]for i in range(n))
def fixture(c):
    home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    for p,n in((*((v,32)for v in POINTS),(OUTPUT,384),(MARK,24))):m.update({p+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for j,p in enumerate(POINTS):
        for i in range(3):put(m,p+4*i,U(0x80000000+(j*3+i)*0x00123456+c.seed))
    for j in range(4):put(m,TABLE+j*4,U(0x12340000+j*0x345+c.seed))
    put(m,COUNT,c.count);put(m,SEED,U(0x12345678^c.seed*0x10203));put(m,SEED+4,U(0xaabbccdd^c.seed*0x76543))
    for i in range(6):put(m,MARK+i*4,0)
    for i,v in enumerate(args(c)):
        if i>=4:put(m,home+4*i,v)
    return m
def public(m,c):return{a:v for a,v in m.items()if not STACK+c.phase-2048<=a<STACK+c.phase}
def effect(m,c,t,ordinal):
    stage={RNG:0,ALLOC:1,ATTACH:2,CLOCK:3}[t];put(m,MARK+4*stage,read(m,MARK+4*stage)+1)
    if c.mutation&(1<<stage):
        for j,p in enumerate(POINTS):
            for i in range(3):put(m,p+i*4,U(0x7f123456+j*4096+i*32+ordinal))
        if t==RNG:
            for i in range(4):put(m,TABLE+i*4,U(0xfedc0000+i*79+ordinal))
    if t==ATTACH and ordinal==0 and c.count_mutation:put(m,COUNT,-1 if c.count_mutation==1 else 3)
def step_seed(m):
    value=(read(m,SEED)<<32)|read(m,SEED+4);mixed=(((value<<63)&MASK64)>>31)|(((value<<31)&MASK64)>>32);mixed^=((value<<44)&MASK64)>>32;value=(((mixed>>20)&4095)^mixed)&MASK64;put(m,SEED,value>>32);put(m,SEED+4,U(value));return U(value)
def reference(initial,c):
    m=dict(initial);home=STACK+c.phase;frame=home-176;desc,dyn,tag=frame+104,frame+56,frame+48;p,r,v,a=pointers(c);put(m,home,p)
    for dst,src,n in((dyn,r,12),(dyn+16,v,12),(dyn+28,a,12)):
        blob=data(m,src,n)
        for i,b in enumerate(blob):m[dst+i]=b
    for off,val in((12,c.scale),(40,c.first),(44,c.second)):put(m,dyn+off,val)
    m[desc+2]=m[desc+3]=1;m[desc]=c.kind&255;put(m,desc+4,c.duration,2)
    calls=[(RNG,())];effect(m,c,RNG,0);draw=step_seed(m)if c.real else U(c.draw);m[desc+6]=read(m,TABLE+(8 if c.alternate&255 else 0)+4*(draw&1))&255
    for off,val in((8,0),(12,0x220205),(16,0x40600),(20,1),(24,74),(28,128),(32,32),(48,0)):put(m,desc+off,val)
    for off,val in((1,1),(36,0),(37,7),(52,0),(53,2)):m[desc+off]=val
    for i in range(8):m[desc+40+i]=255
    blob=data(m,p,12)
    for i,b in enumerate(blob):m[desc+56+i]=b
    put(m,tag,12,2);put(m,tag+4,21);root_packet=(data(m,tag,8),data(m,dyn,48),data(m,desc,68));copies=[]
    a=(desc,3,255,1,U(c.extra+56),c.mode&255,U(c.parameter));calls.append((FACTORY,a));calls.append((ALLOC,(85,U(c.parameter),U(c.extra+304),1,c.mode&255,1)));effect(m,c,ALLOC,0)
    if not c.alloc:return m,calls,0,root_packet,copies
    def copy(dst,src,n):
        calls.append((COPY,(dst,src,n)));blob=data(m,src,n);copies.append((dst,src,n,blob))
        for i,b in enumerate(blob):m[dst+i]=b
    copy(OUTPUT+16,desc,68);put(m,OUTPUT+216,3);put(m,OUTPUT+244,255);m[OUTPUT+220]=0
    for i in range(4):put(m,OUTPUT+224+4*i,0)
    put(m,OUTPUT+240,0);i=0
    while i<=((read(m,COUNT)^0x80000000)-0x80000000):
        assert i<4;calls.append((ATTACH,(3,)));effect(m,c,ATTACH,i);put(m,OUTPUT+224+4*i,0xabc00000+i);i+=1
    calls.append((CLOCK,()));effect(m,c,CLOCK,0);put(m,OUTPUT+240,0x1234abcd)
    copy(OUTPUT+248,tag,8);copy(OUTPUT+256,dyn,48);return m,calls,OUTPUT,root_packet,copies
class ProviderCode(TrackedCode):
    def __getitem__(self,pc):
        if pc in self.owner.provider_returns:
            self.owner.provider_returns.remove(pc)
            for r in(1,2,3,*range(4,16),24,25):self.owner.r[r]=U(self.owner.r[r])
        return super().__getitem__(pc)
class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.counts={t:0 for t in(RNG,ALLOC,ATTACH,CLOCK)};self.provider_returns=set();self.packet=None;self.copies=[];code={}
        for n,entry in(('func_151580B0',FACTORY),('memcpy',COPY),*([('func_150ADA20',RNG)]if c.real else [])):code.update(zip(range(entry,entry+4*len(PROGRAMS[n]),4),PROGRAMS[n]))
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=args(c),connected=code);self.before=self.r[:];self.before_f=self.f[:];self.initial=dict(self.memory);self.code=ProviderCode(self.code,self)
    def execute(self,w):
        op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if self.c.real and RNG<=self.current_pc<RNG+72 and(op in(55,63,15,12)or op==0 and fn in(56,58,60,62,63,37,38)):
            prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
            try:
                imm=((w&65535)^32768)-32768
                if op==15:self.r[rt]=(w&65535)<<16
                elif op==12:self.r[rt]=self.r[rs]&(w&65535)
                elif op==55:self.r[rt]=self.get(U(self.r[rs]+imm),8)
                elif op==63:self.put(U(self.r[rs]+imm),self.r[rt],8)
                elif fn in(37,38):self.r[rd]=(self.r[rs]|self.r[rt])if fn==37 else(self.r[rs]^self.r[rt])
                else:
                    value=self.r[rt]&MASK64;shift=sa+(32 if fn in(60,62,63)else 0);self.r[rd]=((value<<shift)if fn in(56,60)else((value^(1<<63))-(1<<63))>>shift if fn==63 else value>>shift)&MASK64
                self.r[0]=0;return
            finally:self.own_instruction=prior
        return super().execute(w)
    def record_call(self,t):
        arity={RNG:0,FACTORY:7,COPY:3,ALLOC:6,ATTACH:1,CLOCK:0};assert t in arity,hex(t);a=tuple(map(U,self.arguments(arity[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==FACTORY:
            frame=STACK+self.c.phase-176;self.packet=(data(self.memory,frame+48,8),data(self.memory,frame+56,48),data(self.memory,a[0],68))
        elif t==COPY:self.copies.append((*a,data(self.memory,a[1],a[2])))
        elif t==RNG and self.c.real:effect(self.memory,self.c,t,0);self.counts[t]+=1;self.provider_returns.add(self.r[31])
    def hook(self,t):
        assert t in(RNG,ALLOC,ATTACH,CLOCK);ordinal=self.counts[t];self.counts[t]+=1;effect(self.memory,self.c,t,ordinal)
        value=U(self.c.draw)if t==RNG else OUTPUT if t==ALLOC and self.c.alloc else 0 if t==ALLOC else 0xabc00000+ordinal if t==ATTACH else 0x1234abcd
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True;self.r[2]=U(value)
    def verify(self):
        m,calls,value,packet,copies=reference(self.initial,self.c);assert public(self.memory,self.c)==public(m,self.c),('public',self.c);assert self.calls==calls,('calls',self.c,self.calls,calls)
        assert self.packet==packet and self.copies==copies,('records',self.c);assert self.r[2]==value
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]and self.f[20:]==self.before_f[20:];return self
def streams():return(struct.unpack('>141I',(O/'original-target.bin').read_bytes()),tuple(bound_blob(*payload(O/'selected-v31-owner.o',FN),SYMBOLS)),tuple(bound_blob(*payload(O/'selected-v23-generated.o',FN),SYMBOLS)))
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.packet,m.copies,m.trace)
def corpus():
    for i,(alloc,alternate,count,mutation,cm,real)in enumerate(itertools.product((0,1),(0,1,0x100,0x1ff),(-1,0,3),(0,1,2,4,15),(0,1,2),(0,1))):
        if i%3:continue
        yield Case(alloc=alloc,alternate=alternate,count=count,mutation=mutation,count_mutation=cm,real=real,seed=i,phase=8*(i%2),alias=i%3,kind=0xa5c30000|(i&255),duration=(0xdead8000,0x12347fff,0xffffffff)[i%3],mode=0xabcd0000|(i&255),extra=(0,32,0xfffffff0,0x7fffffff)[i%4],draw=i,scale=U(0x80000000+i),first=U(0x7fc00000+i),second=U(0x7f800000+i))
    for v in range(256):yield Case(kind=v,mode=255-v,alternate=v&1,seed=v,real=v%2,count=v%4-1)
def main():
    path=O/'guest-v24.json';assert not path.exists();programs=streams();seen=set();providers={n:set()for n in('func_150ADA20','func_151580B0','memcpy')};count=0
    for c in corpus():
        models=[]
        for words in programs:
            m=Machine(words,c).run().verify();models.append(m)
        assert models[0].packet==models[1].packet and models[0].copies==models[1].copies
        assert state(models[0])==state(models[2])
        m=models[0];seen|={p for p in m.visits if ENTRY<=p<ENTRY+564}
        for n,start in(('func_150ADA20',RNG),('func_151580B0',FACTORY),('memcpy',COPY)):providers[n]|={p for p in m.visits if start<=p<start+4*len(PROGRAMS[n])}
        count+=1
        if count%200==0:print(json.dumps(dict(guest_cases=count)),flush=True)
    assert len(seen)==141 and len(providers['func_150ADA20'])==18 and len(providers['memcpy'])==11
    assert [(p-FACTORY)//4 for p in range(FACTORY,FACTORY+296,4)if p not in providers['func_151580B0']]==[17]
    q=dict(passed=True,cases=count,executions=3*count,all141_root_and18_RNG73_reachable_factory11_copy_words_visited=True,factory_word17_unreachable_because_root_passes_alternate1=True,original_and_raw_full_public_memory_calls_return_and_all_packets_equal=True,original_normalized_complete_states_equal=True,all124_root_local_record_bytes_observed=True,
           seven_unknown_bytes_observed_without_initializing_production_gaps=True,all13_o32_argument_words_and7_factory_words_checked=True,actual_three_memcpy_calls_copy_every_byte=True,
           before_after_RNG_input_aliases_palette_and_allocator_mutations_checked=True,full_kind_and_mode_byte_sweep=True,dynamic_entry_count_reload_and_allocator_failure_checked=True,
           allocator_entry_and_clock_engines_typed_opaque=True,fullwidth_guest_inputs_and_wrapping_allocator_sizes_are_typed_extensions=True,no_hardware_FCSR_acceptance_claimed=True,source_installed=False,matching_credit=0)
    path.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
