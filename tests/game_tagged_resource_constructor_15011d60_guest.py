from tools.experiments import game_tagged_resource_constructor_15011d60_packet as target_packet
"""Original query/clamp/factory/SDK chain and real callback dispatcher.

RNG, resource lookup and lower allocation are explicit providers. Query,
clamp, factory, bzero, memcpy and the dispatcher execute original instructions.
Mapped public storage excludes private frames and incoming argument homes.
"""
from dataclasses import dataclass
import hashlib,itertools,json,struct,sys
from tools.experiments import game_tagged_resource_constructor_15011d60_compile as r
from tools.tests.test_game_record_query_match import QueryOracle
from tools.tests.test_game_actor_triangle_transform_match import TriangleOracle
from tools.tests.test_game_queued_segment_writer import STACK
ENTRY=0x15011D60;CALLER=0x15013FC4;ZERO=0x100226F0;COPY=0x10022EC0
RNG=0x150ADA20;LOOKUP=0x151149AC;QUERY=0x151438D8;CLAMP=0x15143D18;FACTORY=0x15149130;LOWER=0x15167A68
SOURCE=0x21000;OBJECT=0x24000;RECORDS=0x26000;COUNT=0x800D3094;TABLE=0x800D3098;RESOURCE_TABLE=0x800A1C00;REGISTRY=0x80082F40
u32=lambda n:n&0xFFFFFFFF
def put(m,p,v,n=4):m.update({p+i:b for i,b in enumerate((v&((1<<(8*n))-1)).to_bytes(n,'big'))})
def get(m,p,n=4):return int.from_bytes(bytes(m[p+i]for i in range(n)),'big')
def at(m,p,n):return bytes(m[p+i]for i in range(n))
def fb(v):return struct.unpack('>I',struct.pack('>f',v))[0]
def sh(v):return((v&65535)^32768)-32768
def public(m):return{p:v for p,v in m.items()if not STACK-0x800<=p<STACK+0x100}
@dataclass(frozen=True)
class Case:
    tag:int=4
    random:int=120
    count:int=4
    matches:int=2
    success:int=1
    phase:int=0
    alias:int=0
    mutation:int=0
def cases():
    seen=set()
    for tag,rng,count,pattern,success,phase in itertools.product((0,3,4,7,8,255),(0,120,121,0xFFFFFFFF),(-2,0,4),(0,2),(0,1),(0,8)):
        c=Case(tag,rng,count,pattern,success,phase,(tag+rng+count)&1,(tag^rng^pattern)&1)
        if c not in seen:seen.add(c);yield c
    for rng in range(121):
        c=Case(random=rng,matches=1,phase=(rng&1)*8,alias=(rng>>1)&1)
        if c not in seen:seen.add(c);yield c
def source(c):return OBJECT+0x10 if c.alias else SOURCE
def fixture(c,slot=9):
    m={STACK+c.phase+i:(i*23+61+c.matches*13)&255 for i in range(-0x800,0x100)}
    for base,n in((SOURCE-16,96),(OBJECT-16,0x300),(RECORDS-4*52,10*52),(COUNT-16,48),(REGISTRY,48)):
        m.update({base+i:(i*17+93+c.matches*31)&255 for i in range(n)})
    data=(r.O/'resource-table-window.bin').read_bytes();m.update({RESOURCE_TABLE+i:b for i,b in enumerate(data)})
    put(m,source(c)+0x1C,0xA5C30000|c.tag);put(m,source(c)+0x1B,slot,1)
    put(m,COUNT,c.count);put(m,TABLE,RECORDS);put(m,REGISTRY+9*4,ENTRY);put(m,REGISTRY+4,0)
    for i in range(-4,6):
        p=RECORDS+i*52;enabled=c.matches==2 or c.matches==1 and i%2==0
        for off,v in((0,(-32768,32767,1)[i%3]),(4,(32767,-32768,-2)[i%3]),(6,(-1,0,32767)[i%3])):put(m,p+off,v,2)
        put(m,p+21,12|(i&3),1);put(m,p+23,21 if enabled else 20,1);put(m,p+24,c.tag)
    return m
def rng_effect(m,c):
    if c.mutation:put(m,source(c)+0x1C,0xFACA0000|(c.tag^3))
def lookup_effect(m,c,index,tag):
    if c.mutation and index==3:
        put(m,COUNT,0 if c.count else 4)
        p=RESOURCE_TABLE+(index+1)*8+tag;put(m,p,get(m,p,1)^128,1)
def lower_effect(m,c):
    if c.mutation:put(m,source(c)+0x1C,0xDEADBEEF);put(m,RESOURCE_TABLE,0xAA,1)
def resource(index,identifier):return 0x90000000+index*0x400+identifier*4
def reference(c):
    m=fixture(c);rng_effect(m,c);tag=get(m,source(c)+0x1C)&255
    data=bytearray(76);struct.pack_into('>I',data,0,source(c));data[4:6]=bytes((tag,int(tag>=4)));struct.pack_into('>H',data,6,c.random%121+300)
    ids=[]
    for i in range(8):
        identifier=get(m,RESOURCE_TABLE+i*8+tag,1);ids.append(identifier);struct.pack_into('>I',data,12+4*i,resource(i,identifier));lookup_effect(m,c,i,tag)
    count=get(m,COUNT);count=(count^0x80000000)-0x80000000;selected=0
    for i in range(min(0,count),max(0,count)):
        p=get(m,TABLE)+i*52
        if get(m,p+21,1)>>2==3 and get(m,p+23,1)==21 and get(m,p+24)==tag:selected=p
    if selected:
        for off,src in((64,0),(68,4),(72,6)):struct.pack_into('>I',data,off,fb(sh(get(m,selected+src,2))))
    else:struct.pack_into('>I',data,72,fb(10.0))
    lower_effect(m,c)
    if c.success:
        put(m,OBJECT+0xE,300,2)
        for off,v in((0x10,255),(0x11,255),(0x12,255),(0xD,0),(0x13,56)):put(m,OBJECT+off,v,1)
        for i in range(16):put(m,OBJECT+0x14+i,0,1)
        for i,b in enumerate(data):put(m,OBJECT+0x28+i,b,1)
    return public(m),bytes(data),ids,selected
def load():
    rom=(r.R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((r.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    blob,refs=r.payload(r.O/'interleaved-owner.o',r.FN);raw=tuple(r.bound_blob(blob,refs,syms));original=struct.unpack('>109I',(r.O/'original-function.bin').read_bytes());helpers={}
    for name,entry,off,n in(('query',QUERY,0x170D88,272),('clamp',CLAMP,0x1711C8,36),('factory',FACTORY,0x1765E0,49),('bzero',ZERO,0x226F0,39),('copy',COPY,0x22EC0,11)):
        data=rom[off:off+4*n];helpers.update(zip(range(entry,entry+4*n,4),struct.unpack('>'+str(n)+'I',data)));(r.O/('replay-original-'+name+'.bin')).write_bytes(data)
    caller=struct.unpack_from('>16I',rom,0x41474);(r.O/'replay-original-caller.bin').write_bytes(rom[0x41474:0x414B4])
    return original,raw,helpers,caller
class Oracle(QueryOracle):
    def __init__(self,words,c,helpers,caller=None,slot=9):
        self.case=c;self.calls=[];self.observed=[];self.lookups=0;self.query_reads=[];self.query_address=None
        code=dict(helpers)
        if caller is not None:code.update(zip(range(ENTRY,ENTRY+4*len(words),4),words));program,entry=caller,CALLER
        else:program,entry=words,ENTRY
        TriangleOracle.__init__(self,program,fixture(c,slot),phase=c.phase,entry=entry,arguments=(source(c),),connected=code)
        self.hi=0
        self.before_f=self.f[:]
    def execute(self,w):
        op,fn=w>>26,w&63
        if op==32:
            rs,rt=w>>21&31,w>>16&31;off=w&65535;off=off if off<32768 else off-65536
            self.r[rt]=u32((self.get(u32(self.r[rs]+off),1)^128)-128);self.r[0]=0
        elif op==0 and fn==27:
            dividend,divisor=self.r[w>>21&31],self.r[w>>16&31];assert divisor!=0
            self.lo,self.hi=divmod(dividend,divisor)
        elif op==0 and fn==16:self.r[w>>11&31]=self.hi;self.r[0]=0
        else:super().execute(w)
    def get(self,p,n):
        if self.query_address is not None and self.query_address<=p<self.query_address+52:self.query_reads.append((p-self.query_address,n))
        return super().get(p,n)
    def record_call(self,t):
        n={ENTRY:1,ZERO:2,RNG:0,LOOKUP:1,QUERY:4,CLAMP:4,FACTORY:9,LOWER:6,COPY:3}[t]
        a=tuple(self.arguments(n))
        if t==ENTRY:assert a==(source(self.case),)
        if t==QUERY:
            self.query_address=a[3];record=(t,a,at(self.memory,a[3],52))
        elif t==COPY:record=(t,a,at(self.memory,a[1],a[2]))
        else:record=(t,a)
        self.calls.append(record)
    def hook(self,t):
        c=self.case
        if t==RNG:rng_effect(self.memory,c);value=c.random
        elif t==LOOKUP:
            identifier=self.r[4];assert 0<=identifier<=255
            tag=(c.tag^3)if c.mutation else c.tag;value=resource(self.lookups,identifier);lookup_effect(self.memory,c,self.lookups,tag);self.lookups+=1
        else:
            assert t==LOWER,hex(t);assert tuple(self.arguments(6))==(35,1,116,1,255,1)
            lower_effect(self.memory,c);value=OBJECT if c.success else 0
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
        self.f[:20]=[0xA5000000+i for i in range(20)];self.r[2]=value
        self.hi,self.lo=0xA5000010,0xA5000011
def main():
    target_packet.prepare()
    original,raw,helpers,caller=load();coverage=[set(),set()];pairs=0;query_offsets=set();callback_pairs=0
    for c in cases():
        expected,data,ids,selected=reference(c)
        for mode in(0,1):
            models=[]
            for index,words in enumerate((original,raw)):
                m=Oracle(words,c,helpers,caller if mode else None).run();models.append(m);coverage[index].update(m.visits);query_offsets.update(m.query_reads)
                assert m.r[2]==1 and m.lookups==8,(c,index,'return/loop')
                assert public(m.memory)==expected,(c,index,mode,'public bytes')
                assert [row[1][0]for row in m.calls if row[0]==LOOKUP]==ids
                if c.success:assert at(m.memory,OBJECT+0x28,76)==data
                qcall=next(row for row in m.calls if row[0]==QUERY);assert qcall[1][:3]==(0,get(m.memory,COUNT),0x11A0)
            a,b=models
            assert a.memory==b.memory and a.r==b.r and a.f==b.f and a.calls==b.calls and(a.hi,a.lo)==(b.hi,b.lo),(c,mode,'complete final state/calls')
            pairs+=1;callback_pairs+=mode
    c=Case();a=Oracle(original,c,helpers,caller,slot=1).run();b=Oracle(raw,c,helpers,caller,slot=1).run();assert a.calls==b.calls==[]and a.memory==b.memory and a.r[2]==b.r[2]==1
    coverage[0].update(a.visits);coverage[1].update(b.visits)
    assert query_offsets=={(21,1),(23,1),(24,4)},query_offsets
    q=dict(cases=sum(1 for _ in cases()),direct_pairs=pairs-callback_pairs,callback_pairs=callback_pairs,executions=pairs*2,null_callback_pairs=1,all76_payload_bytes_and_public_results_equal=True,entire_final_memory_GPR_FPR_and_recorded_calls_equal=True,all_full52_query_buffers_and_argument_addresses_equal=True,all_eight_lookup_arguments_equal=True,all121_random_remainders_exercised=True,target_words_reached=[len({p for p in s if ENTRY<=p<ENTRY+436})for s in coverage],query_words_reached=[len({p for p in s if QUERY<=p<QUERY+1088})for s in coverage],clamp_words_reached=[len({p for p in s if CLAMP<=p<CLAMP+144})for s in coverage],factory_words_reached=[len({p for p in s if FACTORY<=p<FACTORY+196})for s in coverage],SDK_bzero_words_reached=[len({p for p in s if ZERO<=p<ZERO+156})for s in coverage],SDK_copy_words_reached=[len({p for p in s if COPY<=p<COPY+44})for s in coverage],caller_words_reached=[len({p for p in s if CALLER<=p<CALLER+64})for s in coverage],providers=['RNG','resource lookup','lower allocation'],native_full256_tag_domain_not_claimed=True,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
