"""Test the original actor call window and all effect setup blocks against a field oracle."""
from tools.experiments.game_actor_effect_bursts_150be494_match import *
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
ENTRY=0x150be494
CALL=0x1507d89c
END=CALL+16
POS,GROUND,POINT,MODEL,TRAIL=0x1515c244,0x1504715c,0x1515080c,0x15152190,0x15153f18
ACT=0x35000
SLOTS={ENTRY:3,POS:4,GROUND:2,POINT:15,MODEL:8,TRAIL:5}
ROM=(C/'conker.us.bin').read_bytes()
ELF=(symbol_root/'conker/build/conker.us.elf').read_bytes()
if not INSTALLED:
    PINS=json.loads((B/'fingerprints.json').read_bytes())['inputs']
    assert hashlib.sha256(ROM).hexdigest()==PINS['conker/conker.us.bin']
    assert hashlib.sha256(ELF).hexdigest()==PINS['conker/build/conker.us.elf']
def data(va,n):
    pos=va-0x80089320+0x22dde0
    a=elf_slot_offset(ELF,va,n)
    assert ELF[a:a+n]==ROM[pos:pos+n]
    return ROM[pos:pos+n]
CONSTS=data(0x800a0010,0x94)
window=struct.unpack_from('>4I',ROM,0xaad4c) if INSTALLED else struct.unpack_from('>4I',(O/'original-func_1507D754.bin').read_bytes(),CALL-0x1507d754)
assert window==struct.unpack_from('>4I',ROM,0xaad4c)
assert window==(0x02002025,0x240500ff,0x0d42f925,0x24060001)
def streams():
    retail=struct.unpack_from('>238I',ROM,0xeb944)
    return (retail,)+tuple(tuple(bound_blob(*payload(O/('selected-v31-'+kind+'.o'),FN),SYMBOLS))for kind in ('owner','padded'))
def cases():
    for args in product((False,True),(0,ACT),(0,8),(0,1,2,3),range(4)):
        via,p,phase,mode,k=args
        if via and k>0:continue
        yield args
def fixture(p,k):
    m={STACK+i:(57*i+29*k+43)&255 for i in range(-490,480)}
    m.update({0x800a0010+i:v for i,v in enumerate(CONSTS)})
    scales=[(1.,2.),(-3.125,7.5),(0.,-0.),(1.0000001192092896,2.5)][k]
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
        if t==POS:assert args==(ACT,h+340,h+336,h+332)
        if t==GROUND:assert args==(h+292,ACT)
        if t==POINT:
            assert args==(h+224,0x800a0010,0x800a0038,10,0,0,0,1,0xffffffff,h+292,bits(55),0,0,c,ctx),args
            expected=struct.pack('>II',10,0)+self.origin+struct.pack('>4h2f',0,255,-64,50,13,9)+CONSTS[92:100]+struct.pack('>hhII',75,40,self.avg,0)+CONSTS[100:104]+struct.pack('>fB',1.,11)
            assert len(expected)==65 and chunk(v,h+224,65)==expected
            self.payloads.append(expected)
        if t==MODEL:
            assert args==(h+164,0x800a0060,0x800a0064,1,bits(10),0,c,ctx),args
            expected=struct.pack('>II',17,9)+self.origin+struct.pack('>4h2f',0,255,-63,75,14,11)+CONSTS[104:112]+struct.pack('>2h',40,20)+CONSTS[112:124]
            assert len(expected)==60 and chunk(v,h+164,60)==expected
            self.payloads.append(expected)
        if t==TRAIL:
            assert args==(h+88,h+96,h+292,c,ctx),args
            i=len(self.payloads)-2
            angle=struct.pack('>4h',0,255,-43,26)
            left=self.origin+CONSTS[124:148]+struct.pack('>8hB',4,3,3,3,30,20,155,100,(0,2,10)[i])
            tail=struct.pack('>fhhI',.5,16,15,0)
            if i and self.mode&2:
                angle=bytes([0x21+i])+angle[1:]
                left=bytes([0xb1+i])+left[1:]
                tail=tail[:-1]+bytes([10+i])
            assert chunk(v,h+88,8)==angle and chunk(v,h+96,53)==left and chunk(v,h+152,12)==tail
            self.payloads.append(angle+left+tail)
        if t in (POINT,TRAIL):assert chunk(v,h+292,36)==self.ground
    def hook(self,t):
        h=self.base;v=self.memory
        if t==POS:
            self.origin=struct.pack('>3f',32.75,-120.25,46.5)
            v.update({h+340+i:x for i,x in enumerate(self.origin)})
            put(v,h+336,bits(4));put(v,h+332,bits(3))
            if self.mode&1:put(v,ACT+0x14c,bits(123));put(v,ACT+0x150,bits(-91))
        if t==GROUND:
            self.ground=bytes((i*41+13)&255 for i in range(36))
            v.update({h+292+i:x for i,x in enumerate(self.ground)})
        if t in (POINT,MODEL) and self.mode&1:
            self.origin=struct.pack('>3f',-11+len(self.payloads),15.75,19.25)
            v.update({h+340+i:x for i,x in enumerate(self.origin)})
        if t==TRAIL and self.mode&2:
            j=len(self.payloads)-2
            v[h+88]=0x21+j;v[h+96]=0xb1+j;v[h+163]=10+j
        for i in range(4):self.put(h+4*i,0xba500000+i,4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xaf500000+i
        self.f[:20]=[0xa5500000+i for i in range(20)]

def run(program,row,cut=None):
    via,p,phase,mode,k=row
    word=(0xff,0x3f800001,0x8000ffc8,0xffffff00)[k];ctx=(1,0x1234,0,0x80000000)[k]
    m,avg=fixture(p,k)
    linked=dict(zip(range(ENTRY,ENTRY+952,4),program))if via else {}
    if via:linked[END]=0
    a=Probe(window if via else program,m,c=Case(phase=phase),entry=CALL if via else ENTRY,arguments=(p,word,ctx),connected=linked)
    a.base=STACK+phase-352;a.mode=mode;a.channel=word&255;a.ctx=ctx;a.avg=avg;a.payloads=[];a.cut=cut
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
    assert [t for t,_ in a.calls]==([ENTRY] if via else [])+([POS,GROUND,POINT,MODEL,TRAIL,TRAIL,TRAIL]if p else [])
    return a
def main():
    tests=list(cases());ps=streams();cuts=0;assert ps[0]==ps[2] and sum(a!=b for a,b in zip(ps[0],ps[1]))==31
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
    for idx,x in [(5,1),(11,4),(17,4),(26,1),(44,16),(93,1),(96,1),(105,1),(140,4),(184,1),(187,4),(200,2),(216,1),(224,1)]:
        p=list(ps[0]);p[idx]^=x
        for row in tests:
            try:run(p,row)
            except (KeyError,AssertionError):controls.append(idx);break
        else:raise AssertionError(idx)
    r=dict(passed=True,profiles=len(tests),streams=3,executions=len(tests)*3,interrupted_prefix_runs=cuts,caller_window_profiles=sum(r[0]for r in tests),mutations=controls,controlled_services=5,source_installed=False,new_matching_credit=0)
    with (O/'guest-v25.json').open('x')as f:json.dump(r,f,indent=2)
    print(r)
if __name__=='__main__':main()
