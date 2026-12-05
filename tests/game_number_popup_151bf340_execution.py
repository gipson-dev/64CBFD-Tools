"""Complete popup execution against an independent byte-level semantic model.

Negative counters use the retail frame's physical bytes and are guest-only.
Portable native C is qualified separately on valid decimal table indices.
"""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_number_popup_151bf340_match as p
from tools.tests.game_number_popup_151bf340_programs import streams,SYMBOLS
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
ENTRY=p.ENTRY;EVENT=0x151494e0;GET=0x150859ac;ZERO=0x100226f0;SIN=0x15047d60;PARENT=0x15149130;COPY=0x10022ec0;MODEL=0x15157010;GLYPH=0x1515548c;ALLOC=0x15167a68
PARENT_NODE,MODEL_NODE,GLYPH_NODES,MARK=0x30000,0x70000,(0x50000,0x51000),0x60000
assert all(not STACK-4096<=a<STACK+4096 for a in(PARENT_NODE,MODEL_NODE,*GLYPH_NODES,MARK))
VIEW,PHASE,SCALE,VECTOR,LUT=SYMBOLS['D_800D2458'],SYMBOLS['D_800AA910'],SYMBOLS['D_800AA914'],SYMBOLS['D_800A5480'],SYMBOLS['D_800AA8B4']
VALUES=(0,0x80000000,1,0x80000001,0x3e9a1cad,0xbf000000,0x7f800000,0x7fc12345)
MODEL_PAD={5,46,47,57,58,59,66,67,80,81,82,83};GLYPH_PAD={17,66,67,69,70,71}
@dataclass(frozen=True)
class Case:
    value:int=21;view:int=0;selector:int=0x87;owner:int=0x87654321
    parent:int=1;model:int=1;glyphs:int=3;effects:int=0;pattern:int=0
    phase:int=0;seed:int=0;connected:bool=False;fcsr:int=0;poison:int=0

def prepare():
    rom=p.R/'conker/conker.us.bin';assert p.sha(rom)==json.loads((p.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];blob=rom.read_bytes()
    for name,entry,count in(('factory',PARENT,49),('copy',COPY,11),('zero',ZERO,40),('caller-hit',0x151becb8,119),('caller-status',0x15007b3c,426),('getter',GET,68)):
        at=entry-0x10000000 if entry<0x15000000 else entry-0x15000000+0x2d4b0
        data=blob[at:at+4*count];path=p.O/('original-'+name+'.bin')
        if path.exists():assert path.read_bytes()==data
        else:path.write_bytes(data)

@lru_cache(None)
def helper(name,count):return tuple(struct.unpack('>'+str(count)+'I',(p.O/('original-'+name+'.bin')).read_bytes()))
def data(m,a,n):return bytes(m[a+i] for i in range(n))
def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    for base,n in ((PARENT_NODE-16,96),(MODEL_NODE-16,340),(GLYPH_NODES[0]-16,144),(GLYPH_NODES[1]-16,144),(MARK,4),(VIEW,1),(PHASE,8),(VECTOR,12),(LUT-128,256)):
        m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    m[VIEW]=c.view;put(m,PHASE,VALUES[c.pattern%8]);put(m,SCALE,VALUES[(c.pattern+4)%8]);put(m,MARK,0x13579bdf)
    for j in range(3):put(m,VECTOR+4*j,VALUES[(c.pattern+j)%8])
    for j in range(10):put(m,LUT+4*j,0xc4+j+c.pattern*0x123456)
    return m
def public(m,c):
    h=STACK+c.phase;return{a:v for a,v in m.items() if not h-2048<=a<h+512}
def csr_effect(c,v,n):return (v&~3)|((v+n)&3) if c.effects&8 else v
def effects(m,c,target,packet=0,glyph=0):
    put(m,MARK,U(read(m,MARK)^target^(glyph*0x11111111)))
    if c.effects&1 and target in (MODEL,GLYPH):
        m[VIEW]=(m[VIEW]+127)&255;put(m,SCALE,0xbf000001);put(m,PHASE,0x7fc04321)
        for j in range(3):put(m,VECTOR+4*j,0x40000000+j)
        for j in range(10):put(m,LUT+4*j,0xabc0+j+(17 if target==GLYPH else 0))
    if c.effects&2 and packet and target in (MODEL,GLYPH):
        put(m,packet,0xdead0000+glyph);put(m,packet+40,0xbad00000+glyph)
    if c.effects&4 and target in (MODEL,GLYPH):
        for j in range(24):m[PARENT_NODE+40+j]=(j*7+glyph*13+42)&255
def initialize_parent(m):
    put(m,PARENT_NODE+14,300,2)
    for off,v in ((13,0),(16,255),(17,96),(18,255),(19,73)):m[PARENT_NODE+off]=v
    for j in range(16):m[PARENT_NODE+20+j]=0

def model_fields(m,a,view):
    for off,v in ((0,0xc0),(1,255),(2,5),(3,3),(4,0),(44,0),(45,8),(56,0),(64,0),(65,1)):
        m[a+off]=v
    for off,v in ((6,300),(84,1),(86,255)):put(m,a+off,v,2)
    for off,v in ((8,0xa3),(12,8),(16,0x100000),(20,0x200004),(24,0x60601),(28,1),(32,56),(36,128),(40,32),(60,0),(68,0x43960000),(72,0x42000000 if view else 0x429e0000),(76,0)):put(m,a+off,v)
    for j in range(48,56):m[a+j]=255
def glyph_fields(m,a,view):
    for off,v in ((0,0xc3fa0000),(4,0xc1700000 if view else 0xc2780000),(8,0x41800000),(12,0x41800000),(36,0),(40,0x200004),(44,0x9f0601),(48,25),(52,19),(56,128),(60,32),(72,0x3f800000),(76,0x3f800000),(80,0),(84,0)):put(m,a+off,v)
    for off,v in ((18,300),(20,32),(22,1),(24,255)):put(m,a+off,v,2)
    for off,v in ((26,0),(64,0),(65,0),(68,0)):m[a+off]=v
    for j in range(27,36):m[a+j]=255

def reference(initial,c,home=None):
    m=dict(initial);h=STACK+c.phase if home is None else home;frame=h-376;calls=[];obs=[];csr=c.fcsr;glyph=0
    def call(t,args,snapshot=b''):
        nonlocal csr
        calls.append((t,tuple(map(U,args))));obs.append((csr,snapshot))
        if t not in (ZERO,COPY) and not(c.connected and t==PARENT):csr=csr_effect(c,csr,len(calls))
    call(EVENT,(0,87));effects(m,c,EVENT)
    call(GET,(0,3));effects(m,c,GET)
    value=S(c.value);value=S(value-1) if value else 0;value=min(value,99)
    tens=(abs(value)//10)*(-1 if value<0 else 1);digits=(tens,value-tens*10)
    for j,digit in enumerate(digits):put(m,frame+336+4*j,U(digit))
    state=frame+352;put(m,state,0);call(ZERO,(state+4,8))
    for j in range(8):m[state+4+j]=0
    put(m,state+12,0x42dc0000);call(SIN,(read(m,PHASE),));effects(m,c,SIN);put(m,state+16,VALUES[(c.pattern+3)%8]);m[state+20]=0
    args=(300,-1,96,-1,0,73,24,c.selector&255,c.owner);call(PARENT,args)
    if c.connected:call(ALLOC,(35,c.owner,64,1,c.selector&255,1));effects(m,c,ALLOC)
    else:effects(m,c,PARENT)
    if not c.parent:return dict(public=public(m,c),calls=calls,observations=obs,fcsr=csr)
    initialize_parent(m)
    if c.connected:call(ZERO,(PARENT_NODE+20,16))
    packet=data(m,state,24);call(COPY,(PARENT_NODE+40,state,24),packet)
    for j,v in enumerate(packet):m[PARENT_NODE+40+j]=v
    descriptor=frame+244;model_fields(m,descriptor,m[VIEW]);transform=frame+224
    first=read(m,SCALE);vector=data(m,VECTOR,12);second=read(m,SCALE)
    for j,v in enumerate(vector):m[transform+j]=v
    put(m,transform+12,first);put(m,transform+16,second)
    packet=data(m,descriptor,88);call(MODEL,(descriptor,0,0x3f800000,0,0,20,c.selector&255,c.owner),packet)
    child=MODEL_NODE if c.model else 0
    if child:
        for j,v in enumerate(packet):m[child+16+j]=v
    effects(m,c,MODEL,descriptor);put(m,PARENT_NODE+40,child)
    if child:
        packet=data(m,transform,20);call(COPY,(child+288,transform,20),packet)
        for j,v in enumerate(packet):m[child+288+j]=v
    table=frame+92;packet=data(m,LUT,40)
    for j,v in enumerate(packet):m[table+j]=v
    descriptor=frame+132;glyph_fields(m,descriptor,m[VIEW])
    for index,digit in enumerate((digits[1],)if tens==0 else digits):
        # Out-of-range indices are literal guest-frame behavior only.
        m[descriptor+16]=read(m,U(table+4*digit))&255
        packet=data(m,descriptor,88);call(GLYPH,(descriptor,0,0,0,0,c.selector&255,c.owner),packet)
        child=GLYPH_NODES[index] if c.glyphs>>index&1 else 0
        if child:
            for j,v in enumerate(packet):m[child+16+j]=v
        effects(m,c,GLYPH,descriptor,index);put(m,PARENT_NODE+44+index*4,child)
    if tens==0:put(m,PARENT_NODE+48,0)
    return dict(public=public(m,c),calls=calls,observations=obs,fcsr=csr)

class Oracle(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None):
        code={}if connected is None else dict(connected)
        if c.connected:
            for name,at,n in(('factory',PARENT,49),('copy',COPY,11),('zero',ZERO,40)):code.update(zip(range(at,at+4*n,4),helper(name,n)))
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,connected=code,arguments=(U(c.selector|(c.poison<<8)),U(c.owner))if arguments is None else arguments)
        self.c=c;self.fcsr=c.fcsr;self.condition=bool(c.fcsr&0x800000);self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:];self.call_observations=[];self.glyph=0;self.fp=[]
    def record_call(self,t):
        counts={EVENT:2,GET:2,ZERO:2,SIN:1,PARENT:9,COPY:3,MODEL:8,GLYPH:7,ALLOC:6};assert t in counts,hex(t)
        a=tuple(map(U,self.arguments(counts[t])))
        if t==SIN:a=(self.f[12],)
        elif t==MODEL:a=(*a[:2],self.r[6],*a[3:])
        packet=data(self.memory,a[1],a[2]) if t==COPY else data(self.memory,a[0],88) if t in(MODEL,GLYPH) else b''
        self.calls.append((t,a));self.events.append(('CALL',t,a));self.call_observations.append((self.fcsr,packet))
    def hook(self,t):
        a=self.calls[-1][1];c=self.c;answer=0;floating=None
        if t==ZERO:
            for j in range(a[1]):self.memory[a[0]+j]=0
        elif t==COPY:
            for j,v in enumerate(data(self.memory,a[1],a[2])):self.memory[a[0]+j]=v
            answer=a[0]
        else:
            if t==GET:answer=U(c.value)
            elif t==SIN:floating=VALUES[(c.pattern+3)%8]
            elif t in(PARENT,ALLOC):
                answer=PARENT_NODE if c.parent else 0
                if t==PARENT and answer:initialize_parent(self.memory)
            elif t in(MODEL,GLYPH):
                answer=MODEL_NODE if c.model else 0
                if t==GLYPH:answer=GLYPH_NODES[self.glyph] if c.glyphs>>self.glyph&1 else 0
                if answer:
                    for j,v in enumerate(data(self.memory,a[0],88)):self.memory[answer+16+j]=v
            effects(self.memory,c,t,a[0]if t in(MODEL,GLYPH)else 0,self.glyph)
            if t==GLYPH:self.glyph+=1
            self.fcsr=csr_effect(c,self.fcsr,len(self.calls))
        # Every formal argument home is caller-owned and may be overwritten.
        for j in range(len(a)):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j+len(self.calls)*256
        self.r[2]=answer;self.f[:20]=[0x3f000000+j+len(self.calls)*31 for j in range(20)]
        if floating is not None:self.f[0]=floating
        self.hi,self.lo=0xa5000010,0xa5000011;self.condition=bool(self.fcsr&0x800000)

def ABI_state(m):return(tuple(m.r[i]for i in(*range(16,24),26,27,28,29,30,31)),m.f[20:],m.fcsr,m.calls,m.call_observations)
def check(words,c):
    m=Oracle(words,c).run();want=reference(m.initial,c)
    assert public(m.memory,c)==want['public'],(c,'public',[(hex(a),v,want['public'].get(a))for a,v in public(m.memory,c).items()if v!=want['public'].get(a)][:10])
    assert m.calls==want['calls'],(c,'calls',m.calls,want['calls'])
    assert m.call_observations==want['observations'],(c,'observations',[(i,a,b)for i,(a,b)in enumerate(zip(m.call_observations,want['observations']))if a!=b][:2])
    assert m.fcsr==want['fcsr'];assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
    return m
def cases():
    values=(0,1,2,9,10,11,20,99,100,101,127,255,0x7fffffff,0x80000000)
    for n,(connected,value,parent,model,glyphs,effect)in enumerate(itertools.product((False,True),values,(0,1),(0,1),(0,1,2,3),(0,15))):
        yield Case(connected=connected,value=value,parent=parent,model=model,glyphs=glyphs,effects=effect,view=(0,1,127,255)[n%4],pattern=n%8,selector=(n*73)&255,owner=U(0x80000001+n*919),fcsr=n%4,phase=8*(n&1),seed=n%7,poison=n*123)
    for view in range(256):yield Case(value=21,view=view,effects=15,pattern=view%8,selector=view,owner=U(-view),fcsr=view%4,phase=8*(view&1))
    for value in(-1,-2,-9,-10,-99,-128):yield Case(value=value,parent=0,poison=0x1234,effects=15)
def main():
    prepare();programs=streams();seen=set();count=0;helpers=set()
    for c in cases():
        a,b,n=[check(w,c)for w in programs]
        assert a.memory==b.memory==n.memory and ABI_state(a)==ABI_state(b)==ABI_state(n),(c,'final memory/C ABI')
        assert a.r==n.r and a.f==n.f and a.hi==n.hi and a.lo==n.lo and a.trace==n.trace,(c,'literal normalized')
        seen|={v for v in a.visits if ENTRY<=v<ENTRY+1244};helpers|=a.visits-set(range(ENTRY,ENTRY+1244,4));count+=1
    unreachable={ENTRY+4*i for i in(32,36,37,38)}
    assert seen==set(range(ENTRY,ENTRY+1244,4))-unreachable,('coverage',sorted(set(range(ENTRY,ENTRY+1244,4))-seen))
    negative=0
    for value,phase in itertools.product((-1,-2,-9,-10,-99,-128),(0,8)):
        c=Case(value=value,phase=phase,effects=7)
        a,b,n=[Oracle(w,c).run()for w in programs]
        assert a.memory==b.memory==n.memory and ABI_state(a)==ABI_state(b)==ABI_state(n)
        assert a.r==n.r and a.f==n.f and a.hi==n.hi and a.lo==n.lo and a.trace==n.trace
        negative+=1
    report=dict(cases=count,executions=3*(count+negative),independent_semantic_cases=count,guest_negative_physical_frame_cases=negative,words=311,reachable_words=len(seen),unreachable_divide_traps=2,unreachable_divide_overflow_check_words=2,connected_original_factory_words=49,connected_original_copy_words=11,connected_original_bzero_words=40,all256_viewport_values=True,allocation_null_combinations_and_callback_live_mutations=True,all_formal_argument_homes_overwritten=True,whole_private_public_memory_calls_saved_roles_FP_context_equal=True,literal_normalized_full_registers_and_access_traces_equal=True,native_out_of_range_table_index_or_hardware_traps_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'execution-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
