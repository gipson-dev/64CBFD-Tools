"""Complete original/raw/trial-normalized walker against an independent model.

Callbacks are adversarial void-provider contracts, not emulated gameplay.
"""
from tools.experiments.game_animation_event_walker_1506ad30_match import *
from dataclasses import dataclass,asdict
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode
U=lambda n:n&0xffffffff
ACTOR=0x30000;EA=0x50000;EB=0x52000;SA=0x70000;SB=0x72000
GLOBAL_FIELDS=[('D_800D1580',4),('D_800D1874',4),('D_800D1878',4),('D_800D1880',4),('D_800C35EA',1),('D_800C365E',1)]
TABLE=SYMBOLS['D_800863FC'];FILTER=SYMBOLS['D_80099A30']
TABLE_BYTES=(O/'callback-byte-index-area-v6.bin').read_bytes();FILTER_BYTES=bytes([105,106,157,148,126,127,122,41,0])
SLOTS=json.loads((O/'bindings-v6.json').read_bytes())['slots']
VALID=[r['index']for r in SLOTS[1:165]if int(r['target'],0)]
PATTERNS=(0,0x80000000,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc12345,0x7fa54321,0xffffffff,0x00000001,0x80000001,0x7f7fffff)
@dataclass(frozen=True)
class Case:
    seed:int=0;mode:int=0;cursor:int=0;command:int=105;mutation:int=0;route:int=0;phase:int=0
def ranges():
    return [(ACTOR-16,812+32),(EA-16,3072+32),(EB-16,3072+32),(SA-16,64+32),(SB-16,64+32),
      (TABLE,1024),(FILTER,9)]+[(SYMBOLS[n],k)for n,k in GLOBAL_FIELDS]
PUBLIC=tuple(p+i for p,n in sorted(ranges())for i in range(n));assert len(set(PUBLIC))==len(PUBLIC)
class Memory(dict):
    def __init__(self,m):
        super().__init__(m);self.positions={p:i for i,p in enumerate(PUBLIC)};self.values=bytearray(m[p]for p in PUBLIC)
    def __setitem__(self,p,v):
        assert p in self,('Unmapped write',hex(p));v&=255
        if p in self.positions:self.values[self.positions[p]]=v
        super().__setitem__(p,v)
    def update(self,*args,**kw):
        for p,v in dict(*args,**kw).items():self[p]=v
    def snapshot(self):return hashlib.sha256(self.values).hexdigest()
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-2048,256)}
    for p in PUBLIC:m[p]=(p*29+c.seed*11+90)&255
    m.update({TABLE+i:v for i,v in enumerate(TABLE_BYTES)});m.update({FILTER+i:v for i,v in enumerate(FILTER_BYTES)})
    for base in(EA,EB):
        for j in range(256):
            put(m,base+12*j,bits(1000.));m[base+12*j+7]=c.command;put(m,base+12*j+8,PATTERNS[(c.seed+j)%len(PATTERNS)])
        for j in range(4):put(m,base+12*j,bits(float(j)))
        if c.cursor>=4:put(m,base+12*c.cursor,bits(0.))
    for base,seq in((SA,0x12345678),(SB,0x87654321)):
        put(m,base+8,bits(3.));put(m,base+0x28,seq)
    put(m,ACTOR+0xB4,bits(0. if c.route!=3 else 10.));m[ACTOR+0x138]=c.cursor
    m[ACTOR+5]=4 if c.route==1 else 0;put(m,ACTOR+0x1C4,0 if c.route==2 else EA);put(m,ACTOR+0x2D0,SA)
    m[SYMBOLS['D_800C35EA']]=1 if c.route in(4,5)else 0;m[SYMBOLS['D_800C365E']]=1 if c.route==5 else 0
    if c.route==6:
        for base in(EA,EB):put(m,base+12*c.cursor,bits(10.))
    if c.route==7:
        for base in(EA,EB):m[base+12*c.cursor+7]=0
    if c.route==8:
        for base in(EA,EB):put(m,base+12*c.cursor,0x7fc12345)
    return m
def limit(c):return 0x7fc11111 if c.route==9 else (0x80000000 if c.route==10 else bits(3.))
def effect(m,c,ordinal):
    mut=c.mutation;state=read(m,ACTOR+0x2D0)
    if mut&2:put(m,ACTOR+0x2D0,SB if state==SA else SA)
    if mut&4:put(m,ACTOR+0x1C4,EB if read(m,ACTOR+0x1C4)==EA else EA);m[ACTOR+0x138]=1
    if mut&8:put(m,state+0x28,read(m,state+0x28)^0x80000001)
    if mut&16:
        for j,n in enumerate(('D_800D1580','D_800D1874','D_800D1878')):put(m,SYMBOLS[n],PATTERNS[(c.seed+ordinal+j)%len(PATTERNS)])
    if mut&32:m[SYMBOLS['D_800C35EA']]^=1;m[SYMBOLS['D_800C365E']]^=1
    if mut&64:
        base=read(m,ACTOR+0x1C4);idx=(m[ACTOR+0x138]+1)&255
        put(m,base+idx*12,bits(2.));put(m,base+idx*12+8,PATTERNS[(c.seed+ordinal+5)%len(PATTERNS)])
    if mut&1 or ordinal>=3:put(m,SYMBOLS['D_800D1880'],0)
def reference(initial,c):
    m=Memory(initial);calls=[];snapshots=[];frame=floating(limit(c))
    if m[ACTOR+5]==4:return m,calls,snapshots,0
    put(m,SYMBOLS['D_800D1878'],0)
    if frame<floating(read(m,ACTOR+0xB4)):m[ACTOR+0x138]=0
    put(m,SYMBOLS['D_800D1880'],1)
    base=read(m,ACTOR+0x1C4)
    for _ in range(1024):
        if not base:break
        event=base+12*m[ACTOR+0x138];f=floating(read(m,event))
        if not f<=frame or not read(m,SYMBOLS['D_800D1880']):break
        if f<900.:
            word=read(m,event+8);put(m,SYMBOLS['D_800D1580'],word);put(m,SYMBOLS['D_800D1874'],word)
            state=read(m,ACTOR+0x2D0);seq=read(m,state+0x28)
            if m[SYMBOLS['D_800C35EA']]==0 or m[SYMBOLS['D_800C365E']]!=0:
                command=m[read(m,ACTOR+0x1C4)+12*m[ACTOR+0x138]+7]
                if c.mode&255 and command not in FILTER_BYTES[:-1]:command=0
                if command:
                    target=read(m,TABLE+4*command);assert target
                    calls.append(target);snapshots.append(m.snapshot());effect(m,c,len(calls));state=read(m,ACTOR+0x2D0)
            if seq!=read(m,state+0x28):frame=floating(read(m,state+8))
            else:m[ACTOR+0x138]=(m[ACTOR+0x138]+1)&255
            base=read(m,ACTOR+0x1C4)
    else:raise AssertionError('Reference requires a non-returning-prefix case')
    return m,calls,snapshots,read(m,SYMBOLS['D_800D1878'])
class Machine(FactoryOracle):
    def __init__(self,words,c):
        super().__init__(words,fixture(c),c,entry=0x1506AD30,s=SYMBOLS,arguments=(ACTOR,limit(c),U(c.mode)))
        self.c=c;self.memory=Memory(self.memory);self.initial=dict(self.memory);self.code=TrackedCode(self.code,self)
    def record_call(self,t):
        assert t in {int(r['target'],0)for r in SLOTS[:165]if int(r['target'],0)},hex(t)
        self.calls.append(t);self.observations.append(self.memory.snapshot());self.events.append(('CALL',t,()))
    def hook(self,t):
        effect(self.memory,self.c,len(self.calls))
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xA5000010,0xA5000011,True
    def verify(self):
        expected,calls,obs,result=reference(self.initial,self.c)
        assert bytes(self.memory[p]for p in PUBLIC)==self.memory.values,'Guest cache drift'
        assert bytes(expected[p]for p in PUBLIC)==expected.values,'Reference cache drift'
        assert self.memory.values==expected.values,('Public bytes',self.c)
        assert self.calls==calls and self.observations==obs,('Callback snapshots',self.c,self.calls,calls)
        assert self.f[0]==result,('Float result bits',self.c,hex(self.f[0]),hex(result))
def corpus():
    for i in range(512):yield Case(i,0xABCD0000|(i&255),(0,1,2,3,255)[i%5],VALID[i%len(VALID)],(i//3)&127,i%11,(i&1)*8)
    for i,command in enumerate(VALID):yield Case(1000+i,0,0,command,1,0,0)
    for i in range(256):yield Case(2000+i,0,i,105,1,0,(i&1)*8)
def streams():
    return [tuple(bound_blob(*payload(O/n,FN),SYMBOLS))for n in('original-v33.o','candidate-v32-owner.o','trial-normalized-v34.o')]
def main(*, require_direct=False):
    dest=O/'guest-v37.json';assert not dest.exists()
    programs=streams()
    assert programs[0] == programs[2]
    if require_direct:
        assert programs[0] == programs[1]
    else:
        # The original fixture intentionally exercises a guarded candidate.
        assert programs[0] != programs[1]
    coverage=[set(),set(),set()];calls=set();modes=set();cursors=set();cases=[]
    for ordinal,c in enumerate(corpus()):
        outcomes=[]
        for j,ws in enumerate(programs):
            m=Machine(ws,c).run();m.verify();coverage[j]|=m.visits;calls.update(m.calls);outcomes.append((bytes(m.memory.values),m.calls,m.observations,m.f[0]))
        assert outcomes[0]==outcomes[1]==outcomes[2]
        modes.add(c.mode&255);cursors.add(c.cursor);cases.append(asdict(c))
        if ordinal%64==0:print(json.dumps(dict(completed_cases=ordinal+1)),flush=True)
    assert modes==cursors==set(range(256))
    result=dict(passed=True,cases=len(cases),executions=3*len(cases),all_256_mode_bytes_and_cursor_bytes=True,
      registered_provider_targets_observed=len(calls),registered_distinct_targets=len({int(SLOTS[i]['target'],0)for i in VALID}),
      visited_root_words=[len({(p-0x1506AD30)//4 for p in s if 0x1506AD30<=p<0x1506AF74})for s in coverage],
      missing_original_words=[i for i in range(145)if 0x1506AD30+4*i not in coverage[0]],
      complete_public_bytes_and_pre_callback_snapshot_and_float_result_equal=True,saved_GP_FP_restored=True,
      finite_and_NaN_comparisons_copied_payload_bits_and_provider_mutations=True,
      callbacks_are_adversarial_void_contracts_not_gameplay=True,nonreturning_900_barrier_and_access_fault_prefixes_pending=True,
      SDK_and_narrow_formal_source_adoption_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    (O/'guest-corpus-v37.json').write_text(json.dumps(cases,indent=2)+'\n');dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
