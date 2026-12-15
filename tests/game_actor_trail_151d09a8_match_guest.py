"""Test the complete actor caller and all effect setup blocks against a field oracle."""
from tools.experiments.game_actor_trail_151d09a8_match import *
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,Case
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
from itertools import product
U=lambda n:n&0xffffffff
H=lambda n:n&65535
bits=lambda x:struct.unpack('>I',struct.pack('>f',x))[0]
F=lambda x:struct.unpack('>f',struct.pack('>f',x))[0]
chunk=lambda m,p,n:bytes(m[p+i] for i in range(n))
ENTRY,CALL=0x151d09a8,0x15071a34
ACT,MATRIX,CURRENT=0x35000,0x49000,0x800d154c
TRANSFORM,GROUND,EMIT,TRAIL,BASIS,RNG,RANDF,VELOCITY,ALLOC,ATTACH=(
    0x15145ea4,0x1504715c,0x1514ff44,0x15153ccc,0x1514f6e8,
    0x150ada20,0x150ada68,0x1514f808,0x15130280,0x151ceaac)
SLOTS={ENTRY:3,TRANSFORM:4,GROUND:2,EMIT:5,TRAIL:5,BASIS:1,RNG:0,RANDF:0,VELOCITY:3,ALLOC:6,ATTACH:5}
ROM=(C/'conker.us.bin').read_bytes()
ELF=(B/'conker/build/conker.us.elf').read_bytes()
PINS=json.loads((B/'fingerprints.json').read_bytes())['inputs']
assert hashlib.sha256(ROM).hexdigest()==PINS['conker/conker.us.bin']
assert hashlib.sha256(ELF).hexdigest()==PINS['conker/build/conker.us.elf']
def data(va,n):
    pos=va-0x80089320+0x22dde0
    a=elf_slot_offset(ELF,va,n)
    assert ELF[a:a+n]==ROM[pos:pos+n]
    return ROM[pos:pos+n]
POINTS,ZERO,POOL=0x800aaf84,0x800a5480,0x800ab06c
TABLE=data(POINTS,24);EMPTY=data(ZERO,12);LITERALS=data(POOL,60)
assert EMPTY==bytes(12) and struct.unpack('>6f',TABLE)==(0,-26,-20,0,29,131)
K=struct.unpack('>15f',LITERALS)
caller=struct.unpack_from('>12I',ROM,0x9eee4)
assert caller==struct.unpack_from('>12I',ELF,elf_slot_offset(ELF,CALL,48))
assert caller[6:8]==(0x0d47426a,0x24060001)
def streams():
    retail=struct.unpack_from('>332I',ROM,0x1fde58)
    return (retail,)+tuple(tuple(bound_blob(*payload(O/('selected-v31-'+kind+'.o'),FN),SYMBOLS))for kind in ('owner','padded'))
def cases():
    # mode 0 rejects the basis. Modes 1,2,3 fail all, alternate or
    # approve every allocation. Successful links may themselves be null.
    for via,phase,mode,k in product((0,1),(0,8),range(4),range(6)):
        if via and k not in (0,3,5):continue
        yield via,MATRIX,phase,mode,k
    for via,phase in product((0,1),(0,8)):yield via,0,phase,0,0
def draws(mode,k):
    a=(0,1,2,3,4,5)[k]+(0xfffffff6 if mode==3 and k<4 else 0)
    b=(0xffffffff,0x80000000,10,11,0,0x7fffffff)[k]
    f=(0.,1.,0.5,0.25,0.125,0.75,0.9999999403953552,0.38,0.05)
    return (a,b),[F(f[(i+2*mode+k)%len(f)])for i in range(20)]
def fixture(row):
    via,p,phase,mode,k=row
    m={STACK+i:(57*i+29*k+43)&255 for i in range(-620,180)}
    for ptr,block in ((POINTS,TABLE),(ZERO,EMPTY),(POOL,LITERALS)):
        copyto(m,ptr,block)
    put(m,ACT+468,p);put(m,CURRENT,ACT)
    for i in range(10):
        copyto(m,0x51000+256*i+164,bytes(range(12)))
    return m
def values(k):
    return (11.75+k,-200+k*43.125,19.125-k,0.25-k,-100+k,71.5)
def outcome(mode,i):
    return 0x51000+256*i if mode==3 or (mode==2 and i%2==1) else 0
def attachment(i):return 0 if i%3==0 else 0x60000+256*i
def copyto(m,addr,buf):m.update({addr+i:x for i,x in enumerate(buf)})
def scaled(f,m,b):return F(F(f*m)+b)
def verify(m,p,expected):
    observed=chunk(m,p,len(expected))
    assert observed==expected,[(hex(i),a,b)for i,(a,b)in enumerate(zip(observed,expected))if a!=b][:12]
class Probe(FactoryOracle):
    def record_call(self,t):
        args=tuple(map(U,self.arguments(SLOTS[t]))) if SLOTS[t] else ()
        self.calls.append((t,args))
        if t==ENTRY:return
        h=self.base;v=self.memory;c=self.channel;ctx=self.ctx;i=self.count
        assert self.r[29]==h
        if t==TRANSFORM:
            assert args==(h+376,h+368,MATRIX+128,2)
            verify(v,h+376,struct.pack('>II',POINTS,POINTS+12))
            verify(v,h+368,struct.pack('>II',h+476,h+464))
        if t==GROUND:
            assert args==(h+428,ACT)
            verify(v,h+464,self.direction);verify(v,h+476,self.origin)
        if t in (EMIT,TRAIL,BASIS,VELOCITY):
            if t==EMIT:self.axes[0]=0;self.axes[4:40]=self.direction+EMPTY+EMPTY
            self.axes[40:44]=struct.pack('>f',750 if t in (EMIT,TRAIL) else 1000 if t==VELOCITY else 317)
            verify(v,h+384,self.axes)
        if t==EMIT:
            assert args==(h+384,h+304,h+428,c,ctx),args
            verify(v,h+428,self.ground)
            block=self.emitter
            block[:38]=self.origin+struct.pack('>2h2f2h2f2B',6,8,K[1],K[2],30,30,K[3],K[4],155,100)
            block[40:50]=struct.pack('>2f2B',K[5],K[6],1,2)
            block[52:57]=struct.pack('>fB',0,1);block[60:64]=bytes(4)
            verify(v,h+304,block);self.payloads.append(block)
        if t==TRAIL:
            assert args==(h+384,h+236,h+428,c,ctx),args
            verify(v,h+428,self.ground)
            block=self.trail
            block[:53]=self.origin+struct.pack('>6f8hB',10,25,K[7],K[8],K[9],K[10],15,8,3,2,30,25,155,100,2)
            block[56:68]=struct.pack('>f2hI',0,16,15,0)
            verify(v,h+236,block);self.payloads.append(block)
        if t==BASIS:assert args==(h+384,)
        if t==RNG:verify(v,h+424,struct.pack('>f',1000))
        if t==VELOCITY:
            assert args==(h+384,bits(scaled(self.floats[2*i],K[1],K[14])),h+192),args
        if t==ALLOC:
            assert args==(h+120,1,0,4,c,ctx),args
            part=bytearray(self.particle)
            part[:20]=struct.pack('>IIhhII',0x200005,0,0x2203,self.rands[1]%11+40,0,0)
            part[20:30]=bytes([0,0,0,255,0,0,0,0,255,62])
            part[30:48]=struct.pack('>3h3f',1,255,1,1,0,0)
            part[48:72]=self.origin+self.zero
            part[72:103]=struct.pack('>4fII7B',i+0.25,-i-0.5,10+i,scaled(self.floats[2*i+1],K[13],K[12]),0xc007,0,6,8,255,255,255,11,255)
            part[104:106]=bytes(2);part[108:112]=struct.pack('>f',10000)
            assert len(part)==112
            verify(v,h+120,part)
            self.payloads.append(part);self.count+=1
        if t==ATTACH:
            out=outcome(self.mode,i-1)
            assert out and args==(0,out,0,c,ctx)
            verify(v,out+164,bytes(range(12)))
    def hook(self,t):
        h=self.base;v=self.memory;i=self.count
        for j in range(4):self.put(h+4*j,0xba500000+j,4)
        for j in (1,2,3,*range(4,16),24,25):self.r[j]=0xaf500000+j
        self.f[:20]=[0xa5500000+j for j in range(20)]
        self.hi,self.lo=0xa5000010,0xa5000011
        if t==TRANSFORM:
            copyto(v,h+476,self.origin);copyto(v,h+464,self.endpoint)
        if t==GROUND:copyto(v,h+428,self.ground)
        if t in (EMIT,TRAIL,BASIS):
            self.axes[0]+=1
            self.axes[16:28]=struct.pack('>3f',self.axes[0],-7,91)
            self.axes[40:44]=struct.pack('>f',317 if t==TRAIL else -23)
            copyto(v,h+384,self.axes)
            if t==EMIT:
                self.zero=struct.pack('>3f',7,-2,0.5)
                copyto(v,ZERO,self.zero)
                self.ground[0]^=255;copyto(v,h+428,self.ground)
            if t==BASIS:self.r[2]=int(bool(self.mode))
        if t==RNG:self.r[2]=next(self.rs)
        if t==RANDF:self.f[0]=bits(next(self.fs))
        if t==VELOCITY:copyto(v,h+192,struct.pack('>3f',i+0.25,-i-0.5,10+i))
        if t==ALLOC:self.r[2]=outcome(self.mode,i-1)
        if t==ATTACH:self.r[2]=attachment(i-1)
def run(program,row,cut=None):
    via,p,phase,mode,k=row
    word=(0xff,0x3f800001,0x8000ffc8,0xffffff00,0xffffffff,0x12345678)[k];ctx=(1,0x1234,0,0x80000000,0x7fffffff,7)[k]
    if via:word,ctx=255,1
    m=fixture(row)
    linked=dict(zip(range(ENTRY,ENTRY+1328,4),program))if via else {}
    a=Probe(caller if via else program,m,c=Case(phase=phase),entry=CALL if via else ENTRY,arguments=(0x23560001,) if via else (ACT,word,ctx),connected=linked)
    a.base=STACK+phase-488-24*via;a.mode=mode;a.channel=word&255;a.ctx=ctx;a.payloads=[];a.cut=cut
    for attr,off,n in [('axes',384,44),('emitter',304,64),('trail',236,68),('particle',120,112)]:
        setattr(a,attr,bytearray(chunk(m,a.base+off,n)))
    vals=values(k)
    a.origin=struct.pack('>3f',*vals[:3]);a.endpoint=struct.pack('>3f',*vals[3:])
    a.direction=struct.pack('>3f',*(F(vals[j+3]-vals[j])for j in range(3)))
    a.ground=bytearray((i*41+13)&255 for i in range(36));a.count=0
    a.rands,a.floats=draws(mode,k);a.rs=iter(a.rands);a.fs=iter(a.floats)
    saved=a.r[16:24],a.r[30],a.f[20:]
    try:a.run()
    except AccessBoundary:
        assert cut is not None
        return a
    assert cut is None and (a.r[16:24],a.r[30],a.f[20:])==saved and a.r[29]==STACK+phase
    if via:assert a.calls[0]==(ENTRY,(ACT,255,1))
    expected=([ENTRY]if via else [])+([TRANSFORM,GROUND,EMIT,TRAIL,BASIS]if p else [])
    count=0
    if p and mode:
        expected.extend((RNG,RNG));count=a.rands[0]%6+5
        for i in range(count):
            expected.extend((RANDF,VELOCITY,RANDF,ALLOC))
            if outcome(mode,i):expected.append(ATTACH)
    for i in range(10):
        buf=bytearray(range(12))
        if i<count and outcome(mode,i):buf[4:8]=struct.pack('>I',attachment(i))
        verify(a.memory,0x51000+i*256+164,buf)
    assert [t for t,_ in a.calls]==expected and a.count==count
    return a
def aligned(a):
    # Only the disjoint emitter setup stores at words 119..130 trade order.
    rows=list(a.trace)
    positions=[i for i,item in enumerate(rows)if item[:2]==('W',a.base+328)]
    if positions:
        i=positions[0];assert all(v[0]=='W' for v in rows[i:i+12])
        rows[i:i+12]=[rows[i+ORDER[j]-119]for j in range(119,131)]
    return rows
def main():
    tests=list(cases());ps=streams();cuts=0
    assert ps[0]==ps[2] and [ps[1][i]for i in ORDER]==list(ps[0])
    for row in tests:
        a,b,c=[run(p,row)for p in ps]
        assert (a.memory,a.calls,a.payloads)==(b.memory,b.calls,b.payloads)==(c.memory,c.calls,c.payloads)
        assert a.trace==c.trace==aligned(b)
    for row in [(1,MATRIX,0,3,5),(0,MATRIX,8,2,2),(0,0,0,0,1),(1,MATRIX,8,0,0)]:
        machines=[run(p,row)for p in ps]
        for k in range(machines[0].all_accesses):
            group=[run(p,row,k)for p in ps]
            for b,full in zip(group,machines):assert b.trace==full.trace[:k] and len(b.trace)==k
            assert group[0].memory==group[2].memory and group[0].calls==group[1].calls==group[2].calls
            if group[0].trace==group[1].trace:assert group[0].memory==group[1].memory
            cuts+=len(group)
    controls=[]
    for idx,x in [(5,2),(17,4),(32,1),(34,4),(44,4),(78,1),(79,1),(82,1),(101,1),(140,1),(164,1),(167,1),(195,1),(199,2),(202,1),(232,1),(246,1),(251,1),(264,1),(298,1),(300,1),(314,4)]:
        p=list(ps[0]);p[idx]^=x
        for row in tests:
            try:run(p,row)
            except (KeyError,AssertionError,IndexError,StopIteration):controls.append(idx);break
        else:raise AssertionError(idx)
    r=dict(passed=True,profiles=len(tests),streams=3,executions=len(tests)*3,interrupted_prefix_runs=cuts,caller_window_profiles=sum(bool(r[0])for r in tests),mutations=controls,controlled_services=10,particle_canaries_checked=True,source_installed=False,new_matching_credit=0)
    with (O/'guest-v15.json').open('x')as f:json.dump(r,f,indent=2)
    print(r)
if __name__=='__main__':main()
