"""Full direct updater, binary32 contract and connected original fade gates."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_number_popup_update_151bf81c_match as p
from tools.tests.game_number_popup_update_151bf81c_programs import streams,reachable_indices
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests import game_actor_corner_quad_1506e2cc_fp32 as fp32
ENTRY=p.ENTRY;CHECK,PRIOR,SIN=0x15181cc8,0x1517ef00,0x15047d60
OWNER,MODELS,GLYPHS,MARK=0x30000,(0x70000,0x71000),(0x50000,0x51000,0x52000),0x60000
BUSY,CANCEL,STAGE,BARRIER,VIEW=0x800beac0,0x800beac1,0x800c35ea,0x800be9b4,0x800d2458
CONSTANT=0x800aa918;DELTA=0x800be9a4
FADE,PROGRESS,LIMIT,TICKS,INVERT=0x800dddc8,0x800dddc0,0x800dde28,0x800dddb0,0x800dddac
CONSTANTS=(0x41a48f5d,0x3d471ffb,0x3ff3d70b,0x42b2dc28,0x3d471ffb,0x3ff3d70b)
bits=fp32.bits;U=lambda n:n&0xffffffff
FLOATS=(0,0x80000000,1,0x80000001,bits(-1.),bits(1.),0x41a48f5c,0x41a48f5d,0x41a48f5e,bits(30.),0x42b2dc27,0x42b2dc28,0x42b2dc29,bits(100.),bits(110.),bits(111.),0x7f800000,0xff800000,0x7fc12345,0xffc23456,0x7f7fffff,0x00800000)
@dataclass(frozen=True)
class Case:
    height:int=bits(100.);wave:int=bits(.75);delta:int=bits(.5)
    mask:int=7;view:int=0;started:int=1;busy:int=0;cancel:int=0
    stage:int=0;barrier:int=0;check:int=1;prior:int=0;effects:int=0
    fcsr:int=0;phase:int=0;seed:int=0;pattern:int=0;connected:bool=False;alias:int=0
def prepare():
    source=p.TOOLROOT/'tests/fixtures/game_actor_corner_quad_1506e2cc_f32_sse.c';assert p.sha(source)==json.loads((p.TOOLROOT/'experiments/game_number_popup_update_151bf81c_manifest.json').read_bytes())['fixture_files'][source.relative_to(p.TOOLROOT).as_posix()]
    if fp32._library is None:
        fp32.O=p.O/'fp-backend';fp32.O.mkdir(exist_ok=True);dst=fp32.O/'f32_sse.c'
        if dst.exists():assert dst.read_bytes()==source.read_bytes()
        else:dst.write_bytes(source.read_bytes())
        receipt,library=fp32.O/'native64/backend.json',fp32.O/'native64/fp32.so'
        if receipt.exists():
            row=json.loads(receipt.read_bytes());assert row['source_sha256']==p.sha(dst)and row['library_sha256']==p.sha(library);fp32._library=fp32.ctypes.CDLL(str(library));fp32._library.f32_operation.argtypes=[fp32.ctypes.c_uint32]*4;fp32._library.f32_operation.restype=fp32.ctypes.c_uint64
        else:fp32.prepare()
    rom=p.R/'conker/conker.us.bin';assert p.sha(rom)==json.loads((p.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];blob=rom.read_bytes()
    for name,entry,count in(('check',CHECK,14),('prior',PRIOR,43),('caller',0x15149264,45)):
        at=entry-0x15000000+0x2d4b0;data=blob[at:at+4*count];dst=p.O/('original-'+name+'.bin')
        if dst.exists():assert dst.read_bytes()==data
        else:dst.write_bytes(data)
@lru_cache(None)
def helper(name,count):return tuple(struct.unpack('>'+str(count)+'I',(p.O/('original-'+name+'.bin')).read_bytes()))
def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    for at,n in((OWNER-16,96),*[(a-16,160)for a in MODELS],*[(a-16,96)for a in GLYPHS],(MARK,4),(BUSY,2),(STAGE,1),(BARRIER,1),(VIEW-4,16),(CONSTANT,24),(DELTA,4),(FADE,4),(PROGRESS,4),(LIMIT,4),(TICKS,4),(INVERT,1)):
        m.update({at+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for at,v in((OWNER+40,MODELS[0]if c.mask&1 else 0),(OWNER+44,GLYPHS[0]if c.mask&2 else 0),(OWNER+48,GLYPHS[1]if c.mask&4 else 0),(OWNER+52,c.height),(OWNER+56,c.wave),(MARK,0x13579bdf),(DELTA,c.delta),(FADE,0 if c.check else bits(1.)),(PROGRESS,c.prior),(LIMIT,0),(TICKS,0)):put(m,at,v)
    put(m,OWNER+14,300,2);m[OWNER+13]=(c.seed*35)&254;m[OWNER+60]=c.started;m[BUSY]=c.busy;m[CANCEL]=c.cancel;m[STAGE]=c.stage;m[BARRIER]=c.barrier;m[VIEW]=c.view;m[INVERT]=0;m[PROGRESS]=c.prior&255
    for j,value in enumerate(CONSTANTS):put(m,CONSTANT+4*j,value)
    if c.alias==1 and c.mask&4:put(m,OWNER+48,GLYPHS[0])
    elif c.alias==2:put(m,OWNER+40,VIEW-84)
    elif c.alias==3:put(m,OWNER+44,OWNER+24)
    return m
def public(m,c):
    h=STACK+c.phase;return{a:v for a,v in m.items()if not h-2048<=a<h+512}
def calc(fn,a,b,csr):
    value,flags=fp32.operation(a,b,fn,csr&3);csr=fp32.update_fcsr(csr,flags,condition=bool(value)if fn==60 else None);return value,csr
def csr_effect(c,v,n):return (v&~3)|((v+n)&3)if c.effects&8 else v
def effects(m,c,t):
    put(m,MARK,read(m,MARK)^t)
    if c.effects&1:
        m[VIEW]=(m[VIEW]+127)&255;m[STAGE]=1;m[BARRIER]=int(t==CHECK)
    if c.effects&2:
        for off,value in((40,MODELS[1]if c.mask&1 else 0),(44,GLYPHS[2]if c.mask&2 else 0),(48,GLYPHS[2]if c.mask&4 else 0),(52,FLOATS[(c.pattern+(3 if t==SIN else 5))%len(FLOATS)]),(56,FLOATS[(c.pattern+5)%len(FLOATS)])):put(m,OWNER+off,value)
        m[OWNER+13]^=0x40;put(m,OWNER+14,0x8123,2);m[OWNER+60]^=0x80
    if c.effects&4:
        put(m,DELTA,FLOATS[(c.pattern+4)%len(FLOATS)])
        for j in range(6):put(m,CONSTANT+4*j,FLOATS[(c.pattern+j)%len(FLOATS)])
def progress(m):
    busy=m[PROGRESS]
    if busy:return busy
    # Connected fixtures use zero duration: the original division path is
    # separately qualified by its pinned prior suite, not claimed fresh here.
    assert read(m,LIMIT)==0
    return 0 if m[INVERT]==0 else 255
def reference(initial,c,home=None,call_offset=0):
    m=dict(initial);calls=[];observations=[];csr=c.fcsr;ops=[]
    def operation(fn,a,b=0):
        nonlocal csr
        value,csr=calc(fn,a,b,csr);ops.append((fn,a,b));return value
    def call(t,arg):
        nonlocal csr
        calls.append((t,(U(arg),)));observations.append(csr)
        if c.connected and t==CHECK:
            equal=fp32.floating(read(m,FADE))==0.;csr=fp32.update_fcsr(csr,0,condition=equal);return int(equal)
        if c.connected and t==PRIOR:return progress(m)
        effects(m,c,t);csr=csr_effect(c,csr,len(calls)+call_offset)
        return c.check if t==CHECK else c.prior if t==PRIOR else c.wave
    def expire():put(m,OWNER+14,65535,2);m[OWNER+13]|=1
    if m[CANCEL]or m[BUSY]:expire()
    else:
        if not m[OWNER+60]&1:
            if m[STAGE]==1:return dict(public=public(m,c),calls=calls,observations=observations,fcsr=csr,fp=ops)
            if not call(CHECK,0):return dict(public=public(m,c),calls=calls,observations=observations,fcsr=csr,fp=ops)
            if call(PRIOR,0):return dict(public=public(m,c),calls=calls,observations=observations,fcsr=csr,fp=ops)
            if m[BARRIER]:return dict(public=public(m,c),calls=calls,observations=observations,fcsr=csr,fp=ops)
            m[OWNER+60]|=1
        height=read(m,OWNER+52)
        if operation(60,height,read(m,CONSTANT)):
            arg=operation(2,operation(2,height,read(m,CONSTANT+4)),read(m,CONSTANT+8));wave=call(SIN,arg)
        elif operation(60,read(m,CONSTANT+12),height):
            arg=operation(2,operation(2,operation(1,bits(110.),height),read(m,CONSTANT+16)),read(m,CONSTANT+20));wave=call(SIN,arg)
        else:wave=read(m,OWNER+56)
        child=read(m,OWNER+40)
        if child:
            value=operation(0,operation(2,wave,bits(-85.)),bits(150.));put(m,child+84,value);put(m,read(m,OWNER+40)+88,bits(32.)if m[VIEW]else bits(79.))
        for index in range(2):
            child=read(m,OWNER+44+index*4)
            if child:
                value=operation(0,operation(2,wave,bits(-85.)),bits(150.));value=operation(2,value,bits(1.));value=operation(0,value,bits(48.));value=operation(1 if index==0 else 0,value,bits(12.));put(m,child+16,value)
                put(m,read(m,OWNER+44+index*4)+20,bits(-15.)if m[VIEW]else bits(-62.))
        put(m,OWNER+52,operation(1,read(m,OWNER+52),read(m,DELTA)))
        if operation(60,read(m,OWNER+52),0):expire()
    return dict(public=public(m,c),calls=calls,observations=observations,fcsr=csr,fp=ops)
class Oracle(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None):
        code={}if connected is None else dict(connected)
        if c.connected:
            for name,at,n in(('check',CHECK,14),('prior',PRIOR,43)):code.update(zip(range(at,at+4*n,4),helper(name,n)))
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,connected=code,arguments=(OWNER,)if arguments is None else arguments)
        self.c=c;self.fcsr=c.fcsr;self.condition=bool(c.fcsr&0x800000);self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:];self.call_observations=[];self.fp=[]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(0,1,2,50,60):
            a,b=self.f[fs],self.f[ft]
            if fn==50:
                assert a in(0,bits(1.))and b in(0,bits(1.))and(a==0 or b==0);value=int(fp32.floating(a)==fp32.floating(b));self.fcsr=fp32.update_fcsr(self.fcsr,0,condition=bool(value))
            else:value,self.fcsr=calc(fn,a,b,self.fcsr)
            if fn in(50,60):self.condition=bool(value)
            else:self.f[fd]=value
            if fn!=50:self.fp.append((fn,a,b))
            self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        assert t in(CHECK,PRIOR,SIN),hex(t);a=(self.f[12],)if t==SIN else tuple(self.arguments(1));self.calls.append((t,a));self.events.append(('CALL',t,a));self.call_observations.append(self.fcsr)
    def hook(self,t):
        effects(self.memory,self.c,t);self.fcsr=csr_effect(self.c,self.fcsr,len(self.calls))
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.r[2]=U(self.c.check if t==CHECK else self.c.prior if t==PRIOR else 0xdeadbeef);self.f[:20]=[0x3f000000+j for j in range(20)]
        if t==SIN:self.f[0]=self.c.wave
        self.hi,self.lo=0xa5000010,0xa5000011;self.condition=bool(self.fcsr&0x800000)
def ABI_state(m):return(tuple(m.r[i]for i in(*range(16,24),26,27,28,29,30,31)),m.f[20:],m.fcsr,m.calls,m.call_observations,m.fp)
def check(words,c):
    m=Oracle(words,c).run();want=reference(m.initial,c)
    assert public(m.memory,c)==want['public'],(c,'public',[(hex(a),v,want['public'].get(a))for a,v in public(m.memory,c).items()if v!=want['public'].get(a)][:8])
    assert m.calls==want['calls']and m.call_observations==want['observations']and m.fcsr==want['fcsr']and m.fp==want['fp'],(c,'calls/FP',m.calls,want['calls'],hex(m.fcsr),hex(want['fcsr']),m.fp,want['fp'])
    assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:];return m
def cases():
    n=0
    for height,mask,view,rm,effect in itertools.product(FLOATS,range(8),(0,255),range(4),(0,14)):
        yield Case(height=height,wave=FLOATS[(n+3)%len(FLOATS)],delta=FLOATS[(n+4)%len(FLOATS)],mask=mask,view=view,effects=effect,fcsr=rm,pattern=n%len(FLOATS),seed=n%7,phase=8*(n&1),alias=n%2);n+=1
    for stage,good,bad,barrier,effect in itertools.product((0,1,255),(0,1,0x80000000),(0,1,0xffffffff),(0,1,255),(0,15)):
        yield Case(started=0,stage=stage,check=good,prior=bad,barrier=barrier,effects=effect,pattern=n%len(FLOATS),fcsr=n%4,phase=8*(n&1),seed=n%7);n+=1
    for connected,good,bad,rm,effect in itertools.product((True,),(0,1),(0,1,255),range(4),(0,7,15)):
        yield Case(connected=connected,started=0,check=good,prior=bad,fcsr=rm,effects=effect,height=FLOATS[n%16],pattern=n%len(FLOATS),phase=8*(n&1));n+=1
    for value in range(256):
        yield Case(busy=value,pattern=value%len(FLOATS));yield Case(cancel=value,started=value);yield Case(view=value,started=value,stage=value,barrier=value,check=1,prior=0)
    for alias,rm,effect in itertools.product((2,3),range(4),(0,8)):yield Case(height=bits(55.),alias=alias,fcsr=rm,effects=effect)
def main():
    prepare();programs=streams();count=0;seen=set();helper_seen=set()
    for c in cases():
        a,b,n=[check(w,c)for w in programs]
        assert a.memory==b.memory==n.memory and ABI_state(a)==ABI_state(b)==ABI_state(n)and a.r==b.r==n.r and a.f==b.f==n.f and a.trace==b.trace==n.trace
        seen|={v for v in a.visits if ENTRY<=v<ENTRY+784};helper_seen|=a.visits-set(range(ENTRY,ENTRY+784,4));count+=1
    reachable={ENTRY+4*i for i in reachable_indices(programs[0])};assert len(reachable)==191 and seen==reachable,('coverage',sorted(reachable-seen))
    report=dict(cases=count,executions=3*count,words=196,reachable_words=len(seen),unreachable_compiler_delay_clones=[hex(at)for at in sorted(set(range(ENTRY,ENTRY+784,4))-reachable)],raw_direct_literal_identity=True,whole_private_public_memory_ordered_calls_saved_roles_FP_equal=True,all256_gate_and_viewport_bytes=True,rounding_modes=4,quiet_NaN_infinity_subnormal_signed_zero_and_threshold_neighbors=True,callback_live_owner_pointers_height_flags_delta_coefficients_and_globals=True,guest_aliases_include_viewport_and_owner_fields=True,original_check_words=14,original_progress_words=43,connected_progress_zero_duration_and_busy_domains_only=True,FP_backend='masked SSE binary32 correspondence, not hardware',source_installed=False,matching_credit=0)
    (p.O/'execution-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
