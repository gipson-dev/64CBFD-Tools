from tools.experiments import game_position_burst_dispatch_15108120_packet as target_packet
"""Complete target, original event caller and connected original effect chain.

The broad corpus uses typed providers. Bounded connected cases execute the
actual timed effect, burst loop, factory, SDK copy and event's classify-99 path.
Lower RNG, vector generation, allocation, classification and emission remain
explicit providers. This is not FCSR, fault-prefix or gameplay acceptance.
"""
from dataclasses import dataclass,replace
import hashlib,itertools,json,struct
from tools.experiments import game_position_burst_dispatch_15108120_compile as r
from tools.tests.test_game_record_query_match import QueryOracle
from tools.tests.test_game_actor_triangle_transform_match import TriangleOracle
from tools.tests.test_game_queued_segment_writer import STACK
ENTRY=0x15108120;CALLER=0x1509D180;RNG=0x150ADA20;FLOAT=0x150ADA68
TIMED=0x150E83AC;BURST=0x15152190;EVENT=0x15136C3C;FACTORY=0x15149130;COPY=0x10022EC0;ZERO=0x100226F0;LOWER=0x15167A68
VECTOR=0x15143794;PARTICLE=0x15132A4C;GEOMETRY=0x1515C244;CLASSIFY=0x15134070;LOOKUP=0x1505EEF4
ACTOR=0x21000;OBJECT=0x25000;COMMAND=0x27000;TABLE=0x8009F0D4;GLOBALS=0x800A2430
LABEL='range-first-early';u32=lambda x:x&0xFFFFFFFF
def put(m,p,v,n=4):m.update({p+i:b for i,b in enumerate((v&((1<<(8*n))-1)).to_bytes(n,'big'))})
def get(m,p,n=4):return int.from_bytes(bytes(m[p+i]for i in range(n)),'big')
def at(m,p,n):return bytes(m[p+i]for i in range(n))
def fb(v):
    try:return struct.unpack('>I',struct.pack('>f',v))[0]
    except OverflowError:return 0xFF800000 if v<0 else 0x7F800000
def ff(v):return struct.unpack('>f',struct.pack('>I',v))[0]
def public(m):return {p:v for p,v in m.items()if not STACK-0x1000<=p<STACK+0x1000}
@dataclass(frozen=True)
class Case:
    random:int=200
    y:int=0x42480000
    channel:int=0xA5C300FF
    context:int=0x87654321
    phase:int=0
    mutation:int=0
    alias:int=0
    success:int=1
def cases():
    seen=set()
    for rng in range(201):
        c=Case(random=rng,phase=(rng&1)*8,mutation=rng%8,alias=(rng>>1)&1,success=rng&1)
        if c not in seen:seen.add(c);yield c
    ys=(0,0x80000000,1,0x80000001,0x007FFFFF,0x00800000,0x3F800000,0xBF800000,0xC28C0000,0x7F7FFFFF,0xFF7FFFFF,0x7F800000,0xFF800000,0x7FC12345,0x7FA12345)
    for i,(y,rng,ch,phase)in enumerate(itertools.product(ys,(0xFFFFFFFF,0x80000000),(0,255),(0,8))):
        c=Case(rng,y,0xFACA0000|ch,0x89ABCDEF if i&1 else 0,phase,i%8,(i>>1)&1,i&1)
        if c not in seen:seen.add(c);yield c
def actor(c):return STACK+128 if c.alias else ACTOR
def fixture(c):
    m={STACK+i:(i*23+c.random*7+61)&255 for i in range(-0x1000,0x1000)}
    for base,n in((ACTOR-16,0x360),(OBJECT-16,0x200),(COMMAND,32),(GLOBALS-8,40)):
        m.update({base+i:(i*17+c.random*11+93)&255 for i in range(n)})
    m.update({GLOBALS+i:b for i,b in enumerate((r.O/'original-globals.bin').read_bytes())})
    table=(r.O/'original-caller-table.bin').read_bytes();m.update({TABLE+i:b for i,b in enumerate(table)})
    for off,val in((0x14,0x3F800001),(0x18,c.y),(0x1C,0xC0400001),(0x14C,0x41200000),(0x150,0x41A00000)):put(m,actor(c)+off,val)
    put(m,COMMAND+4,0xFACEB123)
    return m
def mutate(m,c,stage):
    if c.mutation&stage:
        for off,val in((0x14,0xC1100000|stage),(0x18,0x42C80000|stage),(0x1C,0x80000000|stage)):put(m,actor(c)+off,val)
        for i,val in enumerate((227,0x3F000000,0x3F400000,0xBE800000,0x3E800000,0x41200000)):put(m,GLOBALS+i*4,val)
def packet_reference(c):
    m=fixture(c);point=at(m,actor(c)+0x14,12);raised=point[:4]+struct.pack('>I',fb(ff(c.y)+30.0))+point[8:]
    mutate(m,c,1);mutate(m,c,2)
    packet=struct.pack('>2I',15,8)+raised+struct.pack('>4h2I',0,255,-64,41,0x41000000,0x41200000)+at(m,GLOBALS+12,8)+struct.pack('>2h',39,20)+at(m,GLOBALS+8,4)*2+at(m,GLOBALS+20,4)
    assert len(packet)==60
    return point,packet
def load():
    rom=(r.R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((r.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    s={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    d,refs=r.payload(r.O/(LABEL+'-owner.o'),r.FN);raw=tuple(r.bound_blob(d,refs,s));original=struct.unpack('>105I',(r.O/'original-function.bin').read_bytes());helpers={};counts={}
    for name,entry,off,n in(('timed',TIMED,0x11585C,49),('burst',BURST,0x17F640,228),('event',EVENT,0x1640EC,197),('factory',FACTORY,0x1765E0,49),('copy',COPY,0x22EC0,11),('bzero',ZERO,0x226F0,39)):
        data=rom[off:off+n*4];(r.O/('replay-original-'+name+'.bin')).write_bytes(data);helpers.update(zip(range(entry,entry+len(data),4),struct.unpack('>'+str(n)+'I',data)));counts[name]=n
    # Copy the real jump table for the actual dispatcher route, never a synthetic table.
    elf=(r.B/'conker/build/conker.us.elf').read_bytes();h=struct.unpack_from('>16sHHIIIIIHHHHHH',elf);ss=[struct.unpack_from('>10I',elf,h[6]+i*h[11])for i in range(h[12])];sec=next(x for x in ss if x[2]&2 and x[1]!=8 and x[3]<=TABLE<TABLE+208<=x[3]+x[5]);table=elf[sec[4]+TABLE-sec[3]:sec[4]+TABLE-sec[3]+208]
    (r.O/'replay-original-caller-table.bin').write_bytes(table);indices=[i for i,x in enumerate(struct.unpack('>52I',table))if x==0x1509D1EC];assert len(indices)==1
    caller=struct.unpack('>384I',(r.O/'original-caller-func_1509D180.bin').read_bytes())
    return original,raw,helpers,caller,indices[0],counts
class Oracle(QueryOracle):
    def __init__(self,words,c,helpers=None,caller=None,opcode=0,null=False):
        self.case=c;self.calls=[];self.rngcalls=0;self.floatcalls=0;self.observed=[];self.connected_mode=helpers is not None;self.null=null
        code=dict(helpers or {})
        if caller is not None:code.update(zip(range(ENTRY,ENTRY+len(words)*4,4),words));program,entry=caller,CALLER;args=(opcode,COMMAND)
        else:program,entry=words,ENTRY;args=(actor(c),c.channel,c.context)
        TriangleOracle.__init__(self,program,fixture(c),phase=c.phase,entry=entry,arguments=args,connected=code);self.hi=0
    def execute(self,w):
        op,fn=w>>26,w&63
        if op==32:
            rs,rt=w>>21&31,w>>16&31;off=((w&65535)^32768)-32768;self.r[rt]=u32((self.get(u32(self.r[rs]+off),1)^128)-128);self.r[0]=0
        elif op==0 and fn==27:
            a,b=self.r[w>>21&31],self.r[w>>16&31];assert b;self.lo,self.hi=divmod(a,b)
        elif op==0 and fn==16:self.r[w>>11&31]=self.hi;self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        n={ENTRY:3,RNG:0,FLOAT:0,TIMED:4,BURST:8,EVENT:8,FACTORY:9,COPY:3,ZERO:2,LOWER:6,VECTOR:4,PARTICLE:6,GEOMETRY:4,CLASSIFY:1,LOOKUP:1}[t];a=tuple(self.arguments(n));extra=None
        if t==TIMED:extra=at(self.memory,a[0],12)
        elif t==BURST:extra=at(self.memory,a[0],60)
        elif t==PARTICLE:extra=at(self.memory,a[0],88)
        elif t==COPY:extra=at(self.memory,a[1],a[2])
        if t in(TIMED,BURST,EVENT):self.observed.append((t,a,extra))
        self.calls.append((t,a,extra))
    def hook(self,t):
        c=self.case;value=0;float_value=None
        if t==RNG:
            value=u32(c.random+self.rngcalls*17)
            if self.rngcalls==0:mutate(self.memory,c,1)
            self.rngcalls+=1
        elif t==FLOAT:float_value=fb((self.floatcalls%4)*0.25);self.floatcalls+=1
        elif t==TIMED:
            mutate(self.memory,c,2);put(self.memory,self.r[4],0xFEDCBA98)
        elif t==BURST:mutate(self.memory,c,4)
        elif t==EVENT:pass
        elif t==LOWER:mutate(self.memory,c,2);value=OBJECT if c.success else 0
        elif t==VECTOR:
            for i,v in enumerate((0x3F800000,0xBF000000,0x3E800000)):put(self.memory,self.r[7]+i*4,v)
        elif t==PARTICLE:mutate(self.memory,c,4)
        elif t==GEOMETRY:
            for p,v in zip(self.r[5:8],(0x3F800000,0,0)):put(self.memory,p,v)
        elif t==CLASSIFY:value=99
        elif t==LOOKUP:assert self.r[4]==0x123;value=0 if self.null else actor(c)
        else:raise AssertionError(hex(t))
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
        self.f[:20]=[0xA5000000+i for i in range(20)];self.r[2]=value
        if float_value is not None:self.f[0]=float_value
        self.hi,self.lo=0xA5000010,0xA5000011
def check_observations(model,c,caller=False):
    point,packet=packet_reference(c);rows=model.observed;assert len(rows)==3
    timed,burst,event=rows;home=STACK+c.phase-(200 if caller else 0)
    assert timed==(TIMED,(home-12,c.random%201+500,c.channel&255,u32(c.context)),point),timed
    assert burst==(BURST,(home-84,GLOBALS,GLOBALS+4,1,0x42200000,0,c.channel&255,u32(c.context)),packet),burst
    assert event==(EVENT,(actor(c),1,1,1,0,0,c.channel&255,u32(c.context)),None),event
def pair(original,raw,c,helpers=None,caller=None,opcode=0,null=False):
    out=[Oracle(w,c,helpers,caller,opcode,null).run()for w in(original,raw)];a,b=out
    assert(a.memory,a.r,a.f,a.hi,a.lo,a.calls)==(b.memory,b.r,b.f,b.hi,b.lo,b.calls),'Complete returned guest state differs'
    if null:assert not a.observed and a.r[2]==0
    else:
        for model in out:check_observations(model,c,caller is not None)
        if caller is not None:assert a.r[2]==b.r[2]==0
    return out
def main():
    target_packet.prepare()
    original,raw,helpers,caller,opcode,helper_lengths=load();coverage=[set(),set()];direct=connected=caller_pairs=0
    for c in cases():
        for i,model in enumerate(pair(original,raw,c)):coverage[i].update(model.visits)
        direct+=1
    connected_cases=[Case(random=x,channel=255,context=1,phase=phase,mutation=x%8,alias=(x>>1)&1,success=x&1)for x,phase in itertools.product((0,1,200,201,0x80000000,0xFFFFFFFF),(0,8))]
    connected_visits=[set(),set()]
    for c in connected_cases:
        for i,model in enumerate(pair(original,raw,c,helpers)):connected_visits[i].update(model.visits)
        connected+=1
        for i,model in enumerate(pair(original,raw,c,helpers,caller,opcode)):connected_visits[i].update(model.visits)
        caller_pairs+=1
    pair(original,raw,replace(Case(),channel=255,context=1),helpers,caller,opcode,True)
    q=dict(function=r.FN,direct_pairs=direct,connected_chain_pairs=connected,actual_dispatcher_pairs=caller_pairs,null_lookup_pairs=1,executions=(direct+connected+caller_pairs+1)*2,all60_packet_bytes_and12_position_bytes_equal=True,all_call_arguments_and_private_addresses_equal=True,all_returned_memory_GPR_FPR_HILO_and_recorded_calls_equal=True,all201_target_random_remainders_exercised=True,target_words_reached=[len({p for p in v if ENTRY<=p<ENTRY+420})for v in coverage],connected_helper_lengths=helper_lengths,connected_words_reached={n:[len({p for p in v if entry<=p<entry+helper_lengths[n]*4})for v in connected_visits]for n,entry in(('timed',TIMED),('burst',BURST),('event',EVENT),('factory',FACTORY),('copy',COPY))},caller_words_reached=[len({p for p in v if CALLER<=p<CALLER+1536})for v in connected_visits],caller_jump_table_opcode=opcode,unreached_caller_and_event_paths_not_qualified=True,providers=['integer and float RNG','lower allocation','vector generation','particle emission','event geometry','classification 99','actor lookup'],FCSR_and_hardware_not_qualified=True,source_installed=target_packet.installed(),matching_credit=0)
    assert q['target_words_reached']==[105,105]
    (r.O/'replay-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
