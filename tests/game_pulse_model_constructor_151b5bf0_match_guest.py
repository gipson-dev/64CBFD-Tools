"""Fourteen O32 argument lanes, original wrapper/copy and independent wire fields."""
from tools.experiments.game_pulse_model_constructor_151b5bf0_match import *
from dataclasses import dataclass
from functools import lru_cache
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating,signed

ENTRY=0x151b5bf0;CREATE=0x15132a4c;CORE=0x1513264c;COPY=0x10022ec0
POSITION=0x30000;ROTATION=0x31000;VELOCITY=0x32000;ANGULAR=0x33000;CHILD=0x50000;K=0x800aa430
U=lambda n:n&0xffffffff
half=lambda n:((n&65535)^32768)-32768
F=lambda v:floating(bits(v))
RETAINED=(89,90,91,105,107,113,118,119,120,121,122,123)
DEFINED=tuple(i for i in range(124)if i not in RETAINED)

@dataclass(frozen=True)
class Case:
    duration:int=-1
    shift:int=0
    velocity:int=1
    angular:int=1
    flag:int=0
    outcome:int=1
    scale:int=0x3f800000
    field04:int=0x3f000000
    field4C:int=0x40000000
    field60:int=37
    slot:int=91
    context:int=0x87654321
    reserved:int=0x89abcdef
    alias:int=0
    phase:int=0
    pattern:int=0
    mutation:int=0
    checksum:int=0

def base_cases():
    for d in(-32768,-1,0,1,300,32767):
        for sh in range(9):
            for vel in(0,1):
                for ang in(0,1):
                    for flag in(0,1,255):
                        for outcome in(0,1):
                            yield Case(d,sh,vel,ang,flag,outcome,field60=255*vel,slot=255*ang,phase=8*(sh&1),pattern=sh&3)
    for index in range(64):
        yield Case(duration=(-1,32767,-32768,0)[index&3],shift=index%9,scale=(0,0x80000000,0xbf800000,0x60ad78ec)[index&3],
            field04=(0,0x80000000,0x7fc12345,0xff800000)[index&3],field4C=(0x80000000,0x7f800000,0x7fcabcde,0x3f800000)[index&3],
            field60=index*7&255,slot=index*11&255,context=U(index*0x9e3779b9),reserved=U(index*0x1234567),alias=index%3,
            phase=8*(index&1),pattern=index&3,mutation=index&1)
    for alias in(3,4):
        for sh in(0,1,8,32,33,40):yield Case(shift=sh,alias=alias,phase=8,pattern=3)


def cases():
    from dataclasses import replace
    for index,c in enumerate(base_cases()):
        yield replace(c,checksum=index%3)
    for outcome in (0,1):
        for velocity in (0,1):
            for angular in (0,1):
                for checksum in (0,1,2):
                    yield Case(outcome=outcome,velocity=velocity,angular=angular,checksum=checksum,pattern=3)

@lru_cache(maxsize=1)
def checksum_bytes():
    blob=(O/'inventory-v7/checksum-retail.bin').read_bytes()
    assert len(blob)==344
    return blob

def checksum_fixture(c):
    blob=bytearray(checksum_bytes())
    if c.checksum==1:blob[-1]^=1
    elif c.checksum==2:
        for i in range(len(blob)):blob[i]=(i*29+71)&255
    return bytes(blob)

def checksum_result(c):
    value=0
    for word in struct.unpack('>86I',checksum_fixture(c)):value=U((value+word)<<1)
    return value

def arguments(c):
    pos=(ROTATION if c.alias==1 else STACK+c.phase+36 if c.alias==4 else POSITION)
    rot=POSITION if c.alias==2 else ROTATION
    vel=0 if not c.velocity else POSITION if c.alias==2 else POSITION+4 if c.alias==3 else VELOCITY
    ang=0 if not c.angular else POSITION if c.alias==2 else ANGULAR
    return(pos,vel,c.scale,rot,ang,c.field4C,U(half(c.duration)),c.field60,c.reserved,c.field04,c.shift,c.flag,c.slot,c.context)

def fixture(c):
    m={STACK+c.phase+i:(i*17+c.pattern*31+165)&255 for i in range(-1024,256)}
    for p,n in((POSITION,32),(ROTATION,32),(VELOCITY,32),(ANGULAR,32),(CHILD,512)):
        assert p+n<=STACK-2048 or p>=STACK+1024
        m.update({p+i:(i*29+c.pattern*13+90)&255 for i in range(n)})
    patterns=((0x3f800000,0xc0200000,0x40500000),(0x80000000,0x00000001,0x7f800000),
              (0x7fc12345,0xff800000,0x7f7fffff),(0x12345678,0x87654321,0x00100000))
    for j,p in enumerate((POSITION,ROTATION,VELOCITY,ANGULAR)):
        for i,v in enumerate(patterns[(c.pattern+j)%4]):put(m,p+4*i,v)
    put(m,K,0x41c5999a)
    m.update({0x15002fb4+i:v for i,v in enumerate(checksum_fixture(c))})
    put(m,0x8008fda8,0x5a,1)
    for i,v in enumerate(arguments(c)[4:]):put(m,STACK+c.phase+16+4*i,v)
    return m

def effect(m,c):
    if c.mutation:
        for p in(POSITION,ROTATION,VELOCITY,ANGULAR):put(m,p,read(m,p)^0x80000000)

def public(m,c):
    ignored={CHILD+16+i for i in RETAINED}if c.outcome else set()
    return{p:b for p,b in m.items()if not STACK-2048<=p<STACK+1024 and p not in ignored}

def reference(initial,c):
    m=dict(initial);a=arguments(c);home=STACK+c.phase;desc=home-128;payload=home-136;d={};p={}
    put(p,0,0);put(p,4,c.scale)
    for off,v in((0,bits(F(floating(read(m,K))*floating(c.scale)))),(4,c.field04),(8,c.scale),(12,c.scale)):put(d,off,v)
    for i in range(12):d[16+i]=m[a[3]+i];d[40+i]=m[a[0]+i]
    for off in(28,32,36):put(d,off,0x3f800000)
    flags=0xb908;step=256>>(c.shift&31);assert step>0
    if half(c.duration)==-1:duration=300
    else:duration=half(c.duration)+step;flags=0xb988
    for src,off,flag in((a[1],52,0x20),(a[4],64,0x40)):
        if src:
            for i in range(12):d[off+i]=m[src+i]
            flags|=flag
        else:
            for i in range(12):d[off+i]=0
    if checksum_result(c)!=0x80d2d760:put(m,0x8008fda8,255,1)
    if c.flag:flags|=1
    for off,v,n in((76,c.field4C,4),(80,flags,4),(84,duration,2),(86,2,2),(88,0,1),(92,0,4),
        (96,c.field60,1),(97,5,1),(98,0,1),(99,6,1),(100,0,1),(101,0,1),(102,2,1),(103,0,1),
        (104,2,1),(106,0,1),(108,0,4),(112,0,1),(114,step,2),(116,255//step,2)):
        put(d,off,v,n)
    assert set(d)==set(DEFINED)and len(d)==112
    calls=[(CREATE,(desc,3,255,8,c.slot,U(c.context))),(CORE,(desc,3,255,0,8,c.slot,U(c.context)))]
    # CORE remains a bounded service. Its actual C source consumes all124
    # descriptor bytes; no claim of executing its resource/allocator subtree.
    if c.outcome:
        for i,b in d.items():m[CHILD+16+i]=b
    effect(m,c)
    if c.outcome:
        calls.append((COPY,(CHILD+0x170,payload,8)))
        for i,b in p.items():m[CHILD+0x170+i]=b
    return dict(memory=public(m,c),descriptor=d,payload=p,calls=calls,result=CHILD if c.outcome else 0)

@lru_cache(maxsize=1)
def providers():
    code={}
    for n,t,words in(('func_15132A4C',CREATE,15),('memcpy',COPY,11)):
        blob=(O/'inventory-v7'/(n+'.bin')).read_bytes();assert len(blob)==4*words
        code.update({t+4*i:w for i,w in enumerate(struct.unpack('>'+str(words)+'I',blob))})
    return code

class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.descriptors=[];self.payloads=[]
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=arguments(c),connected=providers())
        self.initial=dict(self.memory);self.before_f=self.f[:]
    def execute(self,w):
        fn=w&63
        if w>>26==0 and fn in(7,32):
            prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
            try:
                if fn==7:self.r[w>>11&31]=U(signed(self.r[w>>16&31])>>(self.r[w>>21&31]&31))
                else:
                    a,b=signed(self.r[w>>21&31]),signed(self.r[w>>16&31]);assert -(1<<31)<=a+b<(1<<31)
                    self.r[w>>11&31]=U(a+b)
                self.r[0]=0
            finally:self.own_instruction=prior
        else:super().execute(w)
    def record_call(self,t):
        assert t in(CREATE,CORE,COPY),hex(t)
        a=tuple(map(U,self.arguments({CREATE:6,CORE:7,COPY:3}[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==CREATE:self.descriptors.append({i:self.memory[a[0]+i]for i in DEFINED})
        if t==COPY:self.payloads.append(bytes(self.memory[a[1]+i]for i in range(8)))
    def hook(self,t):
        assert t==CORE,('unbounded provider',hex(t));a=self.calls[-1][1]
        assert a[1:5]==(3,255,0,8)
        if self.c.outcome:
            packet=bytes(self.memory[a[0]+i]for i in range(124))
            for i,b in enumerate(packet):self.memory[CHILD+16+i]=b
        effect(self.memory,self.c)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        self.r[2]=CHILD if self.c.outcome else 0
    def verify(self):
        v=reference(self.initial,self.c)
        assert self.calls==v['calls'],(self.c,'calls',self.calls,v['calls'])
        assert public(self.memory,self.c)==v['memory'],(self.c,'memory')
        assert self.descriptors==[v['descriptor']],(self.c,'descriptor')
        expected=bytes(v['payload'][i]for i in range(8))
        assert self.payloads==([expected]if self.c.outcome else[]),(self.c,'payload')
        assert self.r[2]==v['result'],(self.c,'return')
        assert all(self.r[r]==self.before[r]for r in(*range(16,24),28,29,30))and self.f[20:]==self.before_f[20:]
        return self

@lru_cache(maxsize=1)
def streams():
    truth=struct.unpack('>169I',(O/'original-target.bin').read_bytes())
    raw=tuple(bound_blob(*payload(O/'candidate-v17-owner.o',FN),SYMBOLS))
    final=tuple(bound_blob(*payload(O/'selected-v12-generated.o',FN),SYMBOLS))
    assert truth==final and len(raw)==167
    return truth,raw,final

def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.descriptors,m.payloads,m.trace)

def main():
    dest=O/'guest-v9.json';assert not dest.exists();count=0;coverage=set();guest_only=0
    for c in cases():
        models=[Machine(w,c).run().verify()for w in streams()]
        assert state(models[0])==state(models[2]),(c,'complete original/normalized state')
        assert public(models[0].memory,c)==public(models[1].memory,c),(c,'raw public memory')
        assert models[0].calls==models[1].calls and models[0].descriptors==models[1].descriptors and models[0].payloads==models[1].payloads,(c,'raw values')
        assert models[0].trace==models[1].trace,(c,'raw ordered accesses')
        assert models[0].memory==models[1].memory and models[0].r==models[1].r and models[0].f==models[1].f and models[0].hi==models[1].hi and models[0].lo==models[1].lo,(c,'raw complete exit state')
        coverage.update(models[0].visits);count+=1;guest_only+=bool(c.shift>8 or c.alias>2)
    root=sum(ENTRY+4*i in coverage for i in range(169));wrapper=sum(CREATE+4*i in coverage for i in range(15));copy=sum(COPY+4*i in coverage for i in range(11))
    assert wrapper==15 and copy==11
    result=dict(passed=True,cases=count,executions=count*3,root_words_visited=root,root_words_total=169,
        public_divisor_positive_domain=True,unused_signed_overflow_trap_path_not_claimed=True,
        actual_wrapper_words_visited=15,actual_copy_words_visited=11,only_CORE_resource_factory_bounded=True,
        all14_argument_lanes_and_return_pointer_checked=True,descriptor_assigned_bytes=112,descriptor_retained_bytes=12,payload_assigned_bytes=8,
        original_raw_normalized_complete_states_and_memory_access_traces_equal=True,
        checksum_words_per_run=86,checksum_success_and_failure_flag_behavior_checked=True,
        unreachable_tail_words_not_executed=True,
        guest_only_shift_mask_or_nonportable_input_alias_cases=guest_only,
        native_caller_ABI_integer_symbolic_guards_and_image_gates_still_required=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
