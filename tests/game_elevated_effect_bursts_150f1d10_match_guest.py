"""Test the original actor call window and all effect setup blocks against a field oracle."""
from tools.experiments.game_elevated_effect_bursts_150f1d10_match import *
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
ENTRY=0x150f1d10
CALL=0x1507d830
END=CALL+16
A1,A2,A3,RNG,SOUND,A4,RANDF,BURST,POINT,MODEL=0x151d5404,0x151d5334,0x151d5514,0x150ada20,0x10010f88,0x151d3ff4,0x150ada68,0x151541b8,0x1515080c,0x15152190
ACT=0x35000
SLOTS={ENTRY:3,A1:8,A2:7,A3:3,RNG:0,SOUND:10,A4:3,RANDF:0,BURST:7,POINT:15,MODEL:8}
seq=[A1,A2,A3,RNG,SOUND,A4,RANDF,RNG,BURST,POINT,MODEL]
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
CONSTS=data(0x800a18c0,0x5c)
window=struct.unpack_from('>4I',ROM,0xaace0)
assert window==(0x02002025,0x240500ff,0x0d43c744,0x24060001)
caller_at=elf_slot_offset(ELF,0x1507d754,1008)
assert ELF[caller_at:caller_at+1008]==ROM[0xaac04:0xaac04+1008]
def streams():
    retail=struct.unpack_from('>248I',ROM,0x11f1c0)
    return (retail,)+tuple(tuple(bound_blob(*payload(O/('selected-v31-'+kind+'.o'),FN),SYMBOLS))for kind in ('owner','padded'))
def cases():
    for args in product((False,True),(0,ACT),(0,8),(0,1,2,3),range(4)):
        via,p,phase,mode,k=args
        if via and k>0:continue
        yield args
def fixture(p,k):
    m={STACK+i:(57*i+29*k+43)&255 for i in range(-490,480)}
    m.update({0x800a18c0+i:v for i,v in enumerate(CONSTS)})
    scales=[(1.,2.),(-3.125,7.5),(0.,-0.),(1.0000001192092896,2.5)][k]
    if p:
        for j,v in enumerate((11.75+k,-13.625-3*k,-0.25-23.75*k)):put(m,p+0x14+4*j,bits(v))
        put(m,p+0x14c,bits(scales[0]));put(m,p+0x150,bits(scales[1]))
    return m,bits(F(F(scales[0]+scales[1])*0.5))
class Probe(FactoryOracle):
    def record_call(self,t):
        args=tuple(map(U,self.arguments(SLOTS[t])))if SLOTS[t]else ()
        self.calls.append((t,args))
        if t==ENTRY:return
        h=self.base;v=self.memory;c=self.channel;ctx=self.ctx
        assert self.r[29]==h
        pos=h+228
        if t in (A1,A2,A3,A4,BURST):assert chunk(v,pos,12)==self.origin
        if t==A1:assert args==(pos,bits(506),bits(1013),0x3a8163d3,15,20,c,ctx),args
        if t==A2:assert args==(pos,bits(506),bits(1013),0x3a8163d3,5,c,ctx),args
        if t in (A3,A4):assert args==(pos,c,ctx),args
        if t==SOUND:
            xyz=tuple(U(int(x))for x in struct.unpack('>fff',self.origin))
            assert args==((self.first&8)+0x2b6,32767,0,0,0,*xyz,4000,6000),args
        if t==BURST:
            assert args==(pos,bits(F(F(self.rf*4)+12)),0x3fd20c49,bits(self.second%56+200),0,c,ctx),args
        if t==POINT:
            assert args==(h+156,0x800a18c0,0x800a18cc,3,0,0,0,1,0xffffffff,0,0,0,0,c,ctx),args
            avg=struct.unpack('>f',struct.pack('>I',self.avg))[0]
            expected=struct.pack('>II',3,0)+self.origin+struct.pack('>4h2f',0,255,-64,44,30,20)+CONSTS[60:68]+struct.pack('>hhII',60,20,self.avg,bits(0.0*avg))+CONSTS[68:72]+struct.pack('>fB',0.,12)
            assert len(expected)==65 and chunk(v,h+156,65)==expected,(chunk(v,h+156,65).hex(),expected.hex())
            self.payloads.append(expected)
        if t==MODEL:
            assert args==(h+96,0x800a18d8,0x800a18e0,2,0,0,c,ctx),args
            expected=struct.pack('>II',5,3)+self.origin+struct.pack('>4h2f',0,255,-64,30,25,15)+CONSTS[72:80]+struct.pack('>2h',70,20)+CONSTS[80:92]
            assert len(expected)==60 and chunk(v,h+96,60)==expected
            self.payloads.append(expected)
    def hook(self,t):
        h=self.base;v=self.memory
        if self.mode&1 and t in (A1,A2,A3,A4,BURST):
            self.origin=struct.pack('>fff',-15.25+len(self.calls),-52.875,618.5)
            v.update({h+228+i:x for i,x in enumerate(self.origin)})
        if self.mode&2 and t==A1:
            put(v,ACT+0x14c,bits(-5.));put(v,ACT+0x150,bits(57.))
        for i in range(4):self.put(h+4*i,0xba500000+i,4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xaf500000+i
        self.f[:20]=[0xa5500000+i for i in range(20)]

        if t==RNG:self.r[2]=self.first if sum(target==RNG for target,_ in self.calls)==1 else self.second
        if t==RANDF:self.f[0]=bits(self.rf)
def run(program,row,cut=None):
    via,p,phase,mode,k=row
    word=(0xff,0x3f800001,0x8000ffc8,0xffffff00)[k];ctx=(1,0x1234,0,0x80000000)[k]
    m,avg=fixture(p,k)
    linked=dict(zip(range(ENTRY,ENTRY+992,4),program))if via else {}
    if via:linked[END]=0
    a=Probe(window if via else program,m,c=Case(phase=phase),entry=CALL if via else ENTRY,arguments=(p,word,ctx),connected=linked)
    a.base=STACK+phase-240;a.mode=mode;a.channel=word&255;a.ctx=ctx;a.avg=avg;a.payloads=[];a.cut=cut
    a.initial=dict(m)
    a.origin=struct.pack('>fff',11.75+k,6.375-3*k,-0.25-23.75*k)
    a.first=(0,8,0xffffffff,123)[mode];a.second=(0,55,56,0xffffffff)[mode];a.rf=(0.25,-3.75,1.5,0.0)[mode]
    a.code=WindowCode(a.code,a);a.code.ends=(END,)
    if via:a.r[16]=p
    saved=a.r[16:24]
    try:a.run()
    except WindowBoundary:assert via
    except AccessBoundary:
        assert cut is not None
        return a
    else:assert not via
    assert cut is None and a.r[16:24]==saved and a.r[29]==STACK+phase
    if via:assert a.calls[0]==(ENTRY,(p,255,1))
    assert [t for t,_ in a.calls]==([ENTRY] if via else [])+(seq if p else [])
    return a
def view(m,raw):
    trace=list(m.trace);mem=dict(m.memory)
    if raw:
        a=m.base+88;b=a+4
        events=[(i,op,p,n,v)for i,(op,p,n,v) in enumerate(trace)if a<=p<b+4]
        assert len(events)<=2
        for (idx,op,p,n,v),kind in zip(events,('W','R')):
            assert p==b and n==4 and op==kind and v==bits(m.rf)
            trace[idx]=(op,a,n,v)
        if events:
            for i in range(4):mem[a+i],mem[b+i]=mem[b+i],m.initial[b+i]
    return (trace,mem,m.calls,m.payloads)
def main():
    tests=list(cases());ps=streams();cuts=0
    assert ps[0]==ps[2] and [i for i,(a,b)in enumerate(zip(ps[0],ps[1]))if a!=b]==[89,90]
    for row in tests:
        a,b,c=[run(p,row)for p in ps]
        assert view(a,False)==view(c,False)==view(b,True)
    for row in [(True,ACT,0,3,0),(False,ACT,8,1,2),(False,0,0,0,1)]:
        a=run(ps[0],row)
        for k in range(a.all_accesses):
            g=[run(p,row,k)for p in ps]
            assert len(g[0].trace)==k and g[0].trace==a.trace[:k]
            assert view(g[0],False)==view(g[2],False)==view(g[1],True)
            cuts+=len(g)
    controls=[]
    for idx,x in [(5,1),(12,4),(13,1),(28,4),(74,1),(89,4),(90,4),(93,1),(96,1),(120,1),(132,1),(186,1),(187,1)]:
        p=list(ps[0]);p[idx]^=x
        for row in tests:
            try:run(p,row)
            except (KeyError,AssertionError):controls.append(idx);break
        else:raise AssertionError(idx)
    out=dict(passed=True,profiles=len(tests),streams=3,executions=len(tests)*3,interrupted_prefix_runs=cuts,caller_window_profiles=sum(r[0]for r in tests),mutations=controls,controlled_services=10,raw_private_spill_address_normalization_only=True,source_installed=False,new_matching_credit=0)
    with (O/'guest-v15.json').open('x')as f:json.dump(out,f,indent=2)
    print(out)
if __name__=='__main__':main()
