"""Test the original actor call window and all effect setup blocks against a field oracle."""
from tools.experiments.game_actor_sound_spray_151d22b0_match import *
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
ENTRY=0x151d22b0
CALL=0x1507db0c
END=CALL+16
PLAY,STOP,POS,GROUND,POINT,MODEL,SPRAY=0x10010154,0x10010a3c,0x1515c244,0x1504715c,0x1515080c,0x15152190,0x15151a38
ACT=0x35000
SLOTS={ENTRY:3,PLAY:5,STOP:1,POS:4,GROUND:2,POINT:15,MODEL:8,SPRAY:3}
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
CONSTS=data(0x800ab0b0,0x90)
window=struct.unpack_from('>4I',ELF,elf_slot_offset(ELF,CALL,16))
assert window==struct.unpack_from('>4I',ROM,0xaafbc)
assert window==(0x02002025,0x240500ff,0x0d4748ac,0x24060001)
def streams():
    retail=struct.unpack_from('>259I',ROM,0x1ff760)
    return (retail,)+tuple(tuple(bound_blob(*payload(O/('selected-v31-'+kind+'.o'),FN),SYMBOLS))for kind in ('owner','padded'))
def cases():
    for args in product((False,True),(0,ACT),(0,8),(0,1,2,3),range(4)):
        via,p,phase,mode,k=args
        if via and k>0:continue
        yield args
def fixture(p,k):
    m={STACK+i:(57*i+29*k+43)&255 for i in range(-490,480)}
    m.update({0x800ab0b0+i:v for i,v in enumerate(CONSTS)})
    scales=[(1.,2.),(-3.125,-7.5),(0.,-0.),(1.0000001192092896,2.5)][k]
    if p:
        put(m,p+0x14c,bits(scales[0]));put(m,p+0x150,bits(scales[1]))
    return m,bits(F(F(scales[0]+scales[1])*0.5))
class Probe(FactoryOracle):
    def record_call(self,t):
        args=tuple(map(U,self.arguments(SLOTS[t])))
        self.calls.append((t,args))
        if t==ENTRY:return
        h=self.base;v=self.memory;c=self.channel;ctx=self.ctx
        assert self.r[29]==h
        if t==PLAY:assert args==(170,ACT,32767,1000,3000)
        if t==STOP:assert args==(ACT,)
        if t==POS:assert args==(ACT,h+396,h+392,h+388)
        if t==GROUND:assert args==(h+348,ACT)
        if t==POINT:
            assert args==(h+280,0x800ab0b0,0x800ab0e0,12,0,0,0,1,0xffffffff,h+348,bits(20),0,0,c,ctx),args
            expected=struct.pack('>II',5,5)+self.origin+struct.pack('>4h2f',0,255,-60,52,15,20)+CONSTS[104:112]+struct.pack('>hhII',80,30,self.avg,self.avg&0x80000000)+CONSTS[112:116]+struct.pack('>fB',1.,11)
            assert len(expected)==65 and chunk(v,h+280,65)==expected
            assert chunk(v,h+348,36)==self.ground
            self.payloads.append(expected)
        if t==MODEL:
            assert args==(h+220,0x800ab110,0x800ab114,1,0,0,c,ctx),args
            expected=struct.pack('>II',15,7)+self.origin+struct.pack('>4h2f',0,255,-29,20,30,10)+CONSTS[116:124]+struct.pack('>2h',32,18)+CONSTS[124:136]
            assert len(expected)==60 and chunk(v,h+220,60)==expected
            self.payloads.append(expected)
        if t==SPRAY:
            assert args==(h+84,c,ctx),args
            left=self.origin+struct.pack('>2f',5,10)+CONSTS[136:144]+struct.pack('>2f10h3B',20,25,10,7,0,255,-50,30,3,3,35,15,0,1,72)
            mid=struct.pack('>6I3B',1,0,0,0,0,0,0,200,55)
            right=struct.pack('>9I2B',3,255,0,0x220005,0x1d0600,3,59,128,32,0,7)
            full=bytearray(self.original_spray)
            full[:59]=left;full[60:87]=mid;full[88:126]=right;full[128:132]=struct.pack('>2h',12,21)
            assert len(full)==136 and chunk(v,h+84,136)==full
            self.payloads.append(left+mid+right+full[128:132])
    def hook(self,t):
        h=self.base;v=self.memory
        if t in (PLAY,STOP) and self.mode&2:
            val=50 if t==PLAY else -16
            put(v,ACT+0x14c,bits(val));put(v,ACT+0x150,bits(2))
            self.avg=bits((val+2)*0.5)
        if t==POS:
            self.origin=struct.pack('>3f',32.75,-120.25,46.5)
            v.update({h+396+i:x for i,x in enumerate(self.origin)})
            put(v,h+392,bits(4));put(v,h+388,bits(3))
            if self.mode&1:put(v,ACT+0x14c,bits(123));put(v,ACT+0x150,bits(-91))
        if t==GROUND:
            self.ground=bytes((i*41+13)&255 for i in range(36))
            v.update({h+348+i:x for i,x in enumerate(self.ground)})
        if t in (POINT,MODEL) and self.mode&1:
            self.origin=struct.pack('>3f',-11+len(self.payloads),15.75,19.25)
            v.update({h+396+i:x for i,x in enumerate(self.origin)})
        for i in range(4):self.put(h+4*i,0xba500000+i,4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xaf500000+i
        self.f[:20]=[0xa5500000+i for i in range(20)]

def run(program,row,cut=None):
    via,p,phase,mode,k=row
    word=(0xff,0x3f800001,0x8000ffc8,0xffffff00)[k];ctx=(1,0x1234,0,0x80000000)[k]
    m,avg=fixture(p,k)
    linked=dict(zip(range(ENTRY,ENTRY+1036,4),program))if via else {}
    if via:linked[END]=0
    a=Probe(window if via else program,m,c=Case(phase=phase),entry=CALL if via else ENTRY,arguments=(p,word,ctx),connected=linked)
    a.base=STACK+phase-408;a.mode=mode;a.channel=word&255;a.ctx=ctx;a.avg=avg;a.payloads=[];a.cut=cut
    a.original_spray=chunk(m,a.base+84,136)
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
    assert [t for t,_ in a.calls]==([ENTRY] if via else [])+([PLAY,STOP,POS,GROUND,POINT,MODEL,SPRAY]if p else [])
    return a
def main():
    tests=list(cases());ps=streams();cuts=0;assert ps[0]==ps[1]==ps[2]
    for row in tests:
        machines=[run(p,row)for p in ps]
        a=machines[0]
        for b in machines[1:]:
            assert (b.memory,b.trace,b.calls,b.payloads)==(a.memory,a.trace,a.calls,a.payloads)
    for row in [(True,ACT,0,3,0),(False,ACT,8,1,2),(False,0,0,0,1)]:
        a=run(ps[0],row)
        for k in range(a.all_accesses):
            group=[run(p,row,k)for p in ps]
            for b in group:
                assert b.trace==a.trace[:k] and len(b.trace)==k
                assert (b.trace,b.memory,b.calls)==(group[0].trace,group[0].memory,group[0].calls)
            cuts+=len(group)
    controls=[]
    for idx,x in [(7,1),(8,1),(11,4),(17,4),(22,4),(28,4),(34,1),(45,1),(71,1),(99,1),(105,1),(116,1),(163,4),(166,1),(172,4),(202,1),(217,1),(244,14)]:
        p=list(ps[0]);p[idx]^=x
        for row in tests:
            try:run(p,row)
            except (KeyError,AssertionError):controls.append(idx);break
        else:raise AssertionError(idx)
    r=dict(passed=True,profiles=len(tests),streams=3,executions=len(tests)*3,interrupted_prefix_runs=cuts,caller_window_profiles=sum(r[0]for r in tests),mutations=controls,controlled_services=7,spray_canaries_checked=True,source_installed=False,new_matching_credit=0)
    with (O/'guest-v15.json').open('x')as f:json.dump(r,f,indent=2)
    print(r)
if __name__=='__main__':main()
