"""Independent descriptor, callback sequencing and complete machine contract."""
from dataclasses import dataclass,replace
import itertools,json,re,struct
from tools.experiments import game_random_effect_constructor_1514ad9c_match as p
from tools.tests.game_random_effect_constructor_1514ad9c_programs import streams
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import game_actor_corner_quad_1506e2cc_fp32 as fp
ENTRY=p.ENTRY;RNG,FRNG,FACTORY=0x150ada20,0x150ada68,0x15149550
POSITION,OUTPUT,MARK=0x30000,0x50000,0x70000;SEED,SCALE=0x800885b0,0x8009f740
COEFS=tuple(range(0x800a57cc,0x800a5808,4));DEFINED=tuple(range(0x35))+tuple(range(0x38,0x48))
U=lambda n:n&0xffffffff;bits=fp.bits;DEFAULTS=None
FINITE=tuple(bits(v)for v in(0.,-0.,.125,.375,.75,1.,-.25,1.25))
EXCEPTIONAL=(0x7f800000,0xff800000,0x7fc12345,0xffc23456,0x7f812345,0x7f7fffff,1,0x80000001)
@dataclass(frozen=True)
class Case:
    position:int=POSITION;opacity:int=0xff;group:int=0;outcome:int=OUTPUT;effects:int=0;rm:int=0;phase:int=0;seed:int=0;fcsr:int=0;floats:tuple=FINITE;integers:tuple=(0,0xffffffff);exceptional:int=-1

def prepare():
    global DEFAULTS
    rom=p.R/'conker/conker.us.bin';assert p.sha(rom)==json.loads((p.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];data=rom.read_bytes();elf=(p.B/'conker/build/conker.us.elf').read_bytes()
    DEFAULTS=tuple(struct.unpack_from('>I',elf,elf_slot_offset(elf,a,4))[0]for a in COEFS)
    for name,at,n,offset in(('rng-int',RNG,18,0xdaed0),('rng-float',FRNG,25,0xdaf18),('caller',0x1505528c,488,0x8273c),('factory',FACTORY,186,0x176a00)):
        blob=data[offset:offset+4*n]
        if name.startswith('rng-'):assert elf[elf_slot_offset(elf,at,4*n):elf_slot_offset(elf,at,4*n)+4*n]==blob,(name,'original image differs')
        else:
            path=p.B/('conker/asm/nonmatchings/game_77AD0/func_1505528C.s'if name=='caller'else'conker/asm/176A00.s');text=path.read_text();fn='func_'+f'{at:08X}';a=text.index('glabel '+fn+'\n');b=text.index('endlabel '+fn,a);rows=re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+([0-9A-F]{8})\s+\*/',text[a:b]);assert len(rows)==n
            for i,(off,va,word)in enumerate(rows):assert(int(off,16),int(va,16),int(word,16))==(offset+4*i,at+4*i,struct.unpack_from('>I',blob,4*i)[0])
        dst=p.O/('original-'+name+'.bin')
        if dst.exists():assert dst.read_bytes()==blob
        else:dst.write_bytes(blob)
    where=p.O/'fp-reference';where.mkdir(exist_ok=True);fp.O=where;fp.target_packet.TOOLROOT=p.TOOLROOT;fp.prepare()
    (p.O/'constant-words.json').write_text(json.dumps(dict(coefficients=DEFAULTS,rng_scale=struct.unpack_from('>I',elf,elf_slot_offset(elf,SCALE,4))[0]),indent=2)+'\n')

def fixture(c):
    assert DEFAULTS is not None;h=STACK+c.phase;m={h+i:(i*17+c.seed*13+165)&255 for i in range(-2048,1024)}
    for base,n in((POSITION-32,128),(OUTPUT-32,128),(MARK,16),(SEED,8),(SCALE,4),*[(a,4)for a in COEFS]):m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for j,v in enumerate((1.25,-2.5,3.75)):put(m,c.position+4*j,bits(v))
    for a,v in zip(COEFS,DEFAULTS):put(m,a,v)
    put(m,SEED,0x123456789abcdef0,8);put(m,SCALE,0x37800080)
    if c.exceptional>=0:put(m,COEFS[c.exceptional%len(COEFS)],EXCEPTIONAL[c.exceptional%8])
    return m

def public(m,c):
    h=STACK+c.phase;return{a:v for a,v in m.items()if not h-2048<=a<h+1024}
def effect(m,c,t,ordinal,home):
    put(m,MARK,ordinal);put(m,MARK+4,t)
    if c.effects&1:
        for j in range(3):put(m,c.position+4*j,bits((j-2)*.75+ordinal*.125))
    if c.effects&2:
        for j,a in enumerate(COEFS):put(m,a,bits((j%5-2)*.25+ordinal*.125))
    if c.effects&4:
        put(m,home+4,0x12340080+ordinal);put(m,home+8,0x89ab0000+ordinal)
def provider_fcsr(c,ordinal,old):return(old&~0x3f003)|0x1004|(ordinal&3)if c.effects&8 else old
def packet(memory,address):return tuple(memory[address+i]for i in DEFINED)

def reference(initial,c,home=None,connected=False):
    m=dict(initial);h=STACK+c.phase if home is None else home;calls=[];ops=[];fcsr=c.fcsr|c.rm;counts={RNG:0,FRNG:0};seed=read(m,SEED,8);d={i:0 for i in range(72)}
    put(m,h+4,c.opacity);put(m,h+8,c.group)
    def operation(a,b,fn):
        nonlocal fcsr
        value,flags=fp.operation(a,b,fn,fcsr&3);ops.append((fn,a,b,fcsr,value,flags));fcsr=fp.update_fcsr(fcsr,flags);return value
    def draw(t):
        nonlocal seed,fcsr
        counts[t]+=1;calls.append((t,()));ordinal=len(calls)
        if connected:
            mixed=((seed&1)<<32)|((seed>>1)&0xffffffff);mixed^=(seed&0xfffff)<<12;seed=mixed^((mixed>>20)&0xfff);put(m,SEED,seed,8)
            if t==RNG:return U(seed)
            return operation(operation(seed&65535,0,32),read(m,SCALE),2)
        effect(m,c,t,ordinal,h);fcsr=provider_fcsr(c,ordinal,fcsr)
        return c.floats[(counts[t]-1)%len(c.floats)]if t==FRNG else U(c.integers[(counts[t]-1)%len(c.integers)])
    for i in range(12):d[i]=m[c.position+i]
    for off,value,n in((0x20,0x6231,2),(0x22,0x1a4d,2),(0x29,255,1),(0x2a,1,2),(0x2d,255,1),(0x2f,1,1),(0x34,28,1),(0x40,read(m,COEFS[0]),4),(0x44,read(m,COEFS[1]),4)):put(d,off,value,n)
    sample=draw(FRNG);first=operation(operation(operation(sample,read(m,COEFS[2]),2),read(m,COEFS[3]),0),read(m,COEFS[4]),2)
    sample=draw(FRNG)
    put(d,0xc,operation(read(m,COEFS[5]),first,2));put(d,0x14,operation(read(m,COEFS[6]),first,2))
    second=operation(operation(operation(sample,read(m,COEFS[7]),2),read(m,COEFS[8]),0),read(m,COEFS[9]),2)
    for off,i in((0x10,10),(0x18,11),(0x1c,12)):put(d,off,operation(read(m,COEFS[i]),second,2))
    put(d,0x24,draw(RNG)%17+16,2)
    sample=draw(FRNG);put(d,0x38,operation(operation(operation(sample,read(m,COEFS[13]),2),bits(50.),0),read(m,COEFS[14]),2))
    put(d,0x2c,draw(RNG)%156+100,1)
    args=(h-72,10,0,0,m[h+7],read(m,h+8));calls.append((FACTORY,args));captured=tuple(d[i]for i in DEFINED)
    effect(m,c,FACTORY,len(calls),h);fcsr=provider_fcsr(c,len(calls),fcsr)
    return dict(public=public(m,c),calls=calls,packet=captured,fp_events=ops,fcsr=fcsr,result=U(c.outcome),seed=seed)

class Oracle(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,arguments=(c.position,c.opacity,c.group)if arguments is None else arguments,connected=connected)
        self.c=c;self.fcsr=c.fcsr|c.rm;self.condition=bool(self.fcsr&0x800000);self.fp_events=[];self.counts={RNG:0,FRNG:0,FACTORY:0};self.packets=[];self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def execute(self,w):
        op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and(rs==16 and fn in(0,1,2,13,60)or rs==20 and fn==32):
            a,b=self.f[fs],self.f[rt]if fn in(0,1,2,60)else 0;value,flags=fp.operation(a,b,fn,self.fcsr&3);self.fp_events.append((fn,a,b,self.fcsr,value,flags));self.fcsr=fp.update_fcsr(self.fcsr,flags,condition=bool(value)if fn==60 else None)
            if fn==60:self.condition=bool(value)
            else:self.f[fd]=value
        else:super().execute(w)
    def record_call(self,t):
        assert t in self.counts,hex(t);args=tuple(map(U,self.arguments(6)))if t==FACTORY else();self.calls.append((t,args));self.events.append(('CALL',t,args));self.counts[t]+=1
        if t==FACTORY:self.packets.append(packet(self.memory,args[0]))
    def hook(self,t):
        c=self.c;ordinal=sum(self.counts.values());effect(self.memory,c,t,ordinal,self.target_home);self.fcsr=provider_fcsr(c,ordinal,self.fcsr);self.condition=bool(self.fcsr&0x800000)
        value=c.outcome if t==FACTORY else c.floats[(self.counts[t]-1)%len(c.floats)]if t==FRNG else U(c.integers[(self.counts[t]-1)%len(c.integers)])
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
        if t==FRNG:self.f[0]=value

def observable(m):return(public(m.memory,m.c),m.calls,m.packets,m.fp_events,m.fcsr,m.r[2])
def wanted(q):return(q['public'],q['calls'],[q['packet']],q['fp_events'],q['fcsr'],q['result'])
def check(words,c):
    m=Oracle(words,c).run();want=reference(m.initial,c);assert observable(m)==wanted(want),(c,'contract',m.calls,want['calls'],m.fp_events,want['fp_events'])
    assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:];return m
def canonical_trace(m,raw=False):
    trace=list(m.trace)
    if raw:
        first,second=trace[3:5];assert first[:3]==('W',m.target_home-40,2)and second[:3]==('W',m.target_home-38,2);trace[3:5]=second,first
    return trace
def cases():
    for n,(seed,effects,rm,phase,outcome)in enumerate(itertools.product(range(8),(0,1,2,3,4,7,8,15),range(4),(0,8),(0,OUTPUT))):
        yield Case(seed=seed,effects=effects,rm=rm,phase=phase,outcome=outcome,opacity=(0,1,127,128,254,255,0xabcd00e1,0xffffffff)[seed],group=(0,1,0x7fffffff,0x80000000,0xffffffff,0x76543210,0x12340000,0xff000001)[seed],floats=FINITE[seed:]+FINITE[:seed],integers=((0,16,17,155,156,0x7fffffff,0x80000000,0xffffffff)[seed],(0xffffffff,156,155,17,16,1,0,0x80000000)[seed]))
def main():
    prepare();ws=streams();count=0;seen=set()
    for c in cases():
        a,b,z=[check(w,c)for w in ws];assert a.memory==b.memory==z.memory and a.r==b.r==z.r and a.f==b.f==z.f and a.fp_events==b.fp_events==z.fp_events and canonical_trace(a)==canonical_trace(b,True)==canonical_trace(z);seen|={v for v in a.visits if ENTRY<=v<ENTRY+472};count+=1
    exceptional=0
    for index,rm in itertools.product(range(15),range(4)):
        c=Case(exceptional=index,rm=rm,floats=(EXCEPTIONAL[index%8],FINITE[index%8]));a,b,z=[check(w,c)for w in ws];assert a.memory==b.memory==z.memory and a.r==b.r==z.r and a.f==b.f==z.f and canonical_trace(a)==canonical_trace(b,True)==canonical_trace(z);exceptional+=1
    assert len(seen)==118
    row=dict(cases=count,executions=3*count,exceptional_cases=exceptional,exceptional_executions=3*exceptional,all118_words_reached=True,all_four_rounding_modes=True,all69_initialized_descriptor_bytes_compared=True,three_padding_bytes_unspecified=True,three_float_two_integer_draws_in_order=True,live_coefficients_and_position_snapshot_qualified=True,complete_memory_registers_FP_FCSR_calls_and_results_equal=True,two_private_store_events_canonicalized_only_in_raw_trace=True,hardware_FP_traps_timing_or_gameplay_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'execution-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
