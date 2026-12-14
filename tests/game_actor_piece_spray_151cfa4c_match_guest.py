"""Test the two actor call windows and all effect setup blocks against a field oracle."""
from tools.experiments.game_actor_piece_spray_151cfa4c_match import *
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,Case
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
from itertools import product
U=lambda n:n&0xffffffff
H=lambda n:n&65535
bits=lambda x:struct.unpack('>I',struct.pack('>f',x))[0]
F=lambda x:struct.unpack('>f',struct.pack('>f',x))[0]
chunk=lambda m,p,n:bytes(m[p+i] for i in range(n))
ENTRY=0x151cfa4c
ACT,MATRIX=0x35000,0x49000
MATRIX_INFO,TRANSFORM,RNG,RANDF,VELOCITY,PIECE,SPRAY,SURFACE,GROUND,FINISH=(
    0x1503f404,0x15143134,0x150ada20,0x150ada68,0x15143794,0x15132a4c,
    0x15151a38,0x15150d1c,0x1504715c,0x151a9834)
ORDER=[MATRIX_INFO]+[TRANSFORM,RNG,RNG,RANDF,VELOCITY,RANDF,RANDF,RANDF,RNG,PIECE]*7+[SPRAY,SURFACE,GROUND,RNG,FINISH]
SLOTS={ENTRY:3,MATRIX_INFO:10,TRANSFORM:3,RNG:0,RANDF:0,VELOCITY:4,PIECE:6,SPRAY:3,SURFACE:3,GROUND:2,FINISH:9}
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
POINTS=0x800aaeec
TABLE=data(POINTS,112)
consts=data(0x800ab028,40)
K=struct.unpack('>10f',consts)
ids=struct.unpack_from('>7I',TABLE,84)
assert ids==tuple(range(111,118))
windows={1:(0x1507d860,struct.unpack_from('>13I',ROM,0xaad10)),2:(0x150289a8,struct.unpack_from('>4I',ROM,0x55e58))}
for i,(pc,words)in windows.items():
    size=len(words)*4
    assert (struct.unpack_from('>%dI'%len(words),ELF,elf_slot_offset(ELF,pc,size))==words)==(i==1)
    assert words[-2:]==(0x0d473e93,0x24060001)
def streams():
    retail=struct.unpack_from('>374I',ROM,0x1fcefc)
    return (retail,)+tuple(tuple(bound_blob(*payload(O/('selected-v31-'+kind+'.o'),FN),SYMBOLS))for kind in ('owner','padded'))
def cases():
    for via,p,phase,mode,k in product((0,1,2),(0,MATRIX),(0,8),range(4),range(4)):
        if via==1 and k:continue
        if via==2 and mode>1:continue
        yield via,p,phase,mode,k
def draws(mode,k):
    numbers=(0,0xffffffff,0x80000000,0x7fffffff,24,25,100,101,0x12345678,0x7f,0xfe)
    values=(0.,1.,0.5,0.25,0.125,0.75,0.9999999403953552,0.38,0.05)
    return [numbers[(i+mode+k)%len(numbers)]for i in range(22)],[F(values[(i+2*mode+k)%len(values)])for i in range(28)]
def fixture(row):
    via,p,phase,mode,k=row
    m={STACK+i:(57*i+29*k+43)&255 for i in range(-650,500)}
    m.update({POINTS+i:v for i,v in enumerate(TABLE)})
    m.update({0x800ab028+i:v for i,v in enumerate(consts)})
    scales=[(1.,2.),(-3.125,-7.5),(0.,-0.),(1.0000001192092896,2.5)][k]
    x,y,z=(11.75+k,-200+mode*43.125,19.125-k)
    for off,val in zip((20,24,28,332,336),(x,y,z,*scales)):put(m,ACT+off,bits(val))
    put(m,ACT+468,p);m[ACT+59]=255-k
    put(m,ACT+748,int(mode==0));put(m,0x800be9f0,(0,6,59,7)[mode])
    put(m,STACK+phase+0x764,ACT);m[STACK+phase+0x773]=(255,1,200,0)[k]
    return m,struct.pack('>3f',x,F(y+200),z),F(F(scales[0]+scales[1])*0.5)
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
        assert ORDER[self.step]==t,(self.step,t)
        self.step+=1
        h=self.base;v=self.memory;c=self.channel;ctx=self.ctx;i=self.count
        assert self.r[29]==h
        if t==MATRIX_INFO:
            assert args==(MATRIX,*(h+d for d in (548,552,556,572,576,580,536,540,544))),args
        if t==TRANSFORM:
            assert args==(POINTS+i*12,h+452,MATRIX+(16*i if self.mode&1 else 0)),args
        if t==VELOCITY:
            assert args==(self.rands[3*i]&255,U(self.rands[3*i+1]%25-64),
                          bits(scaled(self.floats[4*i],K[4],K[3])),h+464),args
        if t==PIECE:
            assert args==(h+412,3,255,0,c,ctx)
            part=bytearray(self.piece)
            rates=[scaled(self.floats[4*i+j],K[6],K[5]) for j in (1,2)]
            last=scaled(self.floats[4*i+3],K[2],K[1])
            part[:88]=struct.pack('>20fIHH',1,K[0],self.avg,self.avg,4.25,-5.5,6.75,1,0,1,
                        i+0.25,-i-0.5,10+i,17+i,0.25-i,0.125,rates[0],0,rates[1],last,0x39e9,self.rands[3*i+2]%101+100,ids[i])
            part[88]=0;part[92:105]=bytes(4)+bytes([255,13,0,7,0,0,0,0,2])
            part[106]=1;part[108:113]=struct.pack('>IB',ACT,self.uid);part[114:118]=struct.pack('>hh',12,21)
            assert len(part)==124
            verify(v,h+412,part)
            self.payloads.append(part);self.count+=1
        if t==SPRAY:
            assert args==(h+244,c,ctx)
            full=bytearray(self.spray)
            full[:59]=self.origin+struct.pack('>6f10h3B',8,13,K[7],K[8],23,7,13,6,0,255,-64,50,3,2,40,25,9,1,72)
            full[60:87]=struct.pack('>6I3B',1,0,0,0,0,0,0,150,105)
            full[88:126]=struct.pack('>9I2B',3,255,0,0x220005,0x1d0600,3,59,128,32,0,7)
            full[128:132]=struct.pack('>2h',10,25)
            verify(v,h+244,full)
            self.payloads.append(full[:59]+full[60:87]+full[88:126]+full[128:132])
        if t==SURFACE:
            assert args==(h+196,c,ctx)
            full=struct.pack('>II',15,6)+self.origin+struct.pack('>4h3f2hB',0,255,-29,40,375,20,40,120,120,2)
            verify(v,h+196,full+self.surface[45:])
            self.payloads.append(full)
        if t==GROUND:assert args==(h+160,ACT)
        if t==FINISH:
            height=bits(F(struct.unpack_from('>f',self.origin,4)[0]-2000))
            assert args==(h+560,height,bits(200),h+160,7+(self.rands[-1]&3),0,h+159,c,ctx),args
            verify(v,h+560,self.origin);verify(v,h+160,self.ground);assert v[h+159]==2
            self.payloads.append(self.origin+struct.pack('>II',height,args[4]))
    def hook(self,t):
        h=self.base;v=self.memory;i=self.count
        for j in range(4):self.put(h+4*j,0xba500000+j,4)
        for j in (1,2,3,*range(4,16),24,25):self.r[j]=0xaf500000+j
        self.f[:20]=[0xa5500000+j for j in range(20)]
        self.hi,self.lo=0xa5000010,0xa5000011
        if t==MATRIX_INFO:
            for k,off in enumerate((548,552,556,572,576,580,536,540,544)):
                put(v,h+off,bits((1.,2.,3.,4.25,-5.5,6.75,7.,8.,9.)[k]))
            if self.mode&2:
                self.avg=-1.5;self.uid=61
                put(v,ACT+332,bits(-8));put(v,ACT+336,bits(5));v[ACT+59]=61
                put(v,ACT+24,bits(800))
        if t==TRANSFORM:
            copyto(v,h+452,struct.pack('>3f',i+0.25,-i-0.5,10+i))
            if self.mode&1:put(v,ACT+468,MATRIX+16*(i+1))
        if t==VELOCITY:copyto(v,h+464,struct.pack('>3f',17+i,0.25-i,0.125))
        if t==RNG:self.r[2]=next(self.rs)
        if t==RANDF:self.f[0]=bits(next(self.fs))
        if t==GROUND:
            self.ground=bytes((j*41+13)&255 for j in range(36))
            copyto(v,h+160,self.ground)
def run(program,row,cut=None):
    via,p,phase,mode,k=row
    word=(0xff,0x3f800001,0x8000ffc8,0xffffff00)[k];ctx=(1,0x1234,0,0x80000000)[k] if not via else 1
    m,origin,avg=fixture(row)
    pc,window=windows.get(via,(ENTRY,program))
    end=pc+len(window)*4
    linked=dict(zip(range(ENTRY,ENTRY+1496,4),program))if via else {}
    if via:linked[end]=0
    a=Probe(window,m,c=Case(phase=phase),entry=pc,arguments=(ACT,word,ctx),connected=linked)
    a.base=STACK+phase-584;a.mode=mode;a.channel=word&255;a.ctx=ctx;a.avg=avg;a.payloads=[];a.cut=cut
    a.piece=chunk(m,a.base+412,124);a.spray=chunk(m,a.base+244,136);a.surface=chunk(m,a.base+196,48)
    a.origin=origin;a.uid=m[ACT+59];a.count=0;a.step=0
    a.rands,a.floats=draws(mode,k);a.rs=iter(a.rands);a.fs=iter(a.floats)
    a.code=WindowCode(a.code,a);a.code.ends=(end,)if via else ()
    if via==1:a.r[16]=ACT
    saved=a.r[16:24],a.r[30],a.f[20:]
    try:a.run()
    except WindowBoundary:assert via
    except AccessBoundary:
        assert cut is not None
        return a
    else:assert not via
    assert cut is None and (a.r[16:24],a.r[30],a.f[20:])==saved and a.r[29]==STACK+phase
    called=not(via==1 and mode==3)
    if via and called:assert a.calls[0]==(ENTRY,(ACT,word&255,1))
    assert [t for t,_ in a.calls]==([ENTRY] if via and called else [])+(ORDER if p and called else [])
    return a
def main():
    tests=list(cases());ps=streams();cuts=0;assert ps[0]==ps[2] and [canonical(i,w) for i,w in enumerate(ps[1])]==list(ps[0])
    for row in tests:
        machines=[run(p,row)for p in ps]
        a=machines[0]
        for b in machines[1:]:
            assert (b.memory,b.trace,b.calls,b.payloads)==(a.memory,a.trace,a.calls,a.payloads)
    for row in [(1,MATRIX,0,1,0),(2,MATRIX,8,1,2),(0,0,0,0,1),(1,MATRIX,8,3,0)]:
        a=run(ps[0],row)
        for k in range(a.all_accesses):
            group=[run(p,row,k)for p in ps]
            for b in group:
                assert b.trace==a.trace[:k] and len(b.trace)==k
                assert (b.trace,b.memory,b.calls)==(group[0].trace,group[0].memory,group[0].calls)
            cuts+=len(group)
    controls=[]
    for idx,x in [(20,4),(21,1),(36,4),(72,1),(79,1),(80,1),(87,4),(127,1),(155,2),(157,1),(183,1),(188,1),(191,1),(192,1),(199,1),(334,1),(337,1),(343,1),(344,1),(350,1)]:
        p=list(ps[0]);p[idx]^=x
        for row in tests:
            try:run(p,row)
            except (KeyError,AssertionError):controls.append(idx);break
        else:raise AssertionError(idx)
    r=dict(passed=True,profiles=len(tests),streams=3,executions=len(tests)*3,interrupted_prefix_runs=cuts,caller_window_profiles=sum(bool(r[0])for r in tests),mutations=controls,controlled_services=10,calls_per_active_target=76,spray_canaries_checked=True,source_installed=False,new_matching_credit=0)
    with (O/'guest-v15.json').open('x')as f:json.dump(r,f,indent=2)
    print(r)
if __name__=='__main__':main()
