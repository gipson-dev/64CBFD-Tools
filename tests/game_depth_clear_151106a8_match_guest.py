"""Independent RDP word/cursor model, provider effects and authentic caller window."""
from tools.experiments.game_depth_clear_151106a8_match import *
from dataclasses import dataclass,replace
import re,itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ENTRY=0x151106a8;SCISSOR=0x1501a490;RESTORE=0x1501a680;RECT=0x1501a6cc
WIDTH=0x800be620;HEIGHT=0x800be624;DEPTH=0x800be9c4;VIEW=0x80082fa4;MAXVIEW=0x80082fa0;FORCE=0x800beac2
FB_INDEX=0x800be9c0;FB_TABLE=0x8002aae8;OUTPUT=0x60000;ALTERNATE=0x70000
assert not any(STACK-512<=p<STACK+256 for p in(OUTPUT,ALTERNATE))
WINDOW=0x1510ff6c;WINDOW_END=0x1510ff9c
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
H=lambda v:((v&65535)^32768)-32768
assert sha(R/'conker/conker.us.bin')==json.loads((B/'fingerprints.json').read_text())['inputs']['conker/conker.us.bin']
ROM=(R/'conker/conker.us.bin').read_bytes()
CALLER_WORDS=struct.unpack('>12I',ROM[WINDOW-0x15000000+0x2d4b0:WINDOW_END-0x15000000+0x2d4b0])
assert CALLER_WORDS==(0x00801025,0x3c0ed9ff,0x35cef9ff,0xac4e0000,0xac400004,0x24840008,0x0d4441aa,0,0x3c0fe700,0xac4f0000,0x24440008,0xac400004)
@dataclass(frozen=True)
class Case:
    width:int=320;height:int=240;depth:int=0x80400000;view:int=0;maxview:int=2;force:int=1
    mutation:int=0;redirect:int=0;alias:int=0;null:int=0;caller:int=0;phase:int=0;seed:int=1;providers:int=0
def base(c):return(OUTPUT,WIDTH-16,MAXVIEW-16,(FORCE&~7)-16)[c.alias]
def argument(c):return 0 if c.null else base(c)
def fixture(c):
    home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-512,256)}
    for p in{base(c),OUTPUT,ALTERNATE}:
        for i in range(128):put(m,p+i*4,U(c.seed*0x1000003+i*0x10203))
    for p,v in((WIDTH,c.width),(HEIGHT,c.height),(DEPTH,c.depth),(VIEW,c.view),(MAXVIEW,c.maxview),(FB_TABLE,0x80500000),(FB_TABLE+4,0x80600000)):
        put(m,p,U(v))
    m[FORCE]=c.force;m[FB_INDEX]=c.seed%2;return m
def emit(m,p,a,b):put(m,p,U(a));put(m,p+4,U(b));return U(p+8)
def rectangle(m,p,a,b,c,d):return emit(m,p,0xf6000000|((U(c)&1023)<<14)|((U(d)&1023)<<2),((U(a)&1023)<<14)|((U(b)&1023)<<2))
def effect(m,c,ordinal):
    if c.mutation==1 and ordinal==1:
        for p,v in((WIDTH,319),(HEIGHT,241),(VIEW,99),(MAXVIEW,2)):put(m,p,v)
        m[FORCE]=1
    if c.mutation==2 and ordinal==2:put(m,MAXVIEW,0);m[FORCE]=1
    if c.mutation==3 and ordinal==3:put(m,WIDTH,400);put(m,HEIGHT,300)
    if c.mutation==4 and ordinal==4:put(m,MAXVIEW,1);m[FORCE]=1
    if c.mutation==5 and ordinal==5:m[FORCE]=0
def provider(m,c,t,a,ordinal):
    p=a[0]
    if c.providers:
        assert not c.mutation and not c.redirect
        if t==SCISSOR:
            assert a[1:]==(255,0,0,0,0);p=emit(m,p,0xe7000000,0);p=emit(m,p,0xed008000,((U((S(read(m,WIDTH))-2)*4)&4095)<<12)|(U(S(read(m,HEIGHT))*4)&4095))
        elif t==RESTORE:p=emit(m,p,0xff100000|((read(m,WIDTH)-1)&4095),read(m,FB_TABLE+4*m[FB_INDEX]))
        else:
            x,y,z,w=map(S,a[1:]);width,height=S(read(m,WIDTH)),S(read(m,HEIGHT));x=2 if x<3 else x;y=0 if y<=0 else y;z=width-2 if z>=width-2 else z;w=height if w>=height else w;p=rectangle(m,p,x,y,z,w)
    elif t==SCISSOR:
        p=emit(m,p,0xa4900000|ordinal,a[1]);p=emit(m,p,0xa4910000|ordinal,a[2]^a[3]^a[4]^a[5])
    elif t==RESTORE:p=emit(m,p,0xa6800000|ordinal,0x56780000|ordinal)
    else:p=emit(m,p,0xa6cc0000|ordinal,a[1]^a[2]^a[3]^a[4])
    effect(m,c,ordinal)
    return ALTERNATE+16*ordinal if c.redirect==ordinal else p
def reference(initial,c):
    m=dict(initial);calls=[];p=argument(c);ordinal=0
    if c.caller:p=emit(m,p,0xd9fff9ff,0);calls.append((ENTRY,(p,)))
    def call(t,a):
        nonlocal ordinal
        ordinal+=1;a=tuple(map(U,a));calls.append((t,a));return provider(m,c,t,a,ordinal)
    if read(m,VIEW)==0:
        p=emit(m,p,0xe7000000,0);p=emit(m,p,0xef302c0f,4);p=emit(m,p,0xfcffffff,0xfffe793c)
        put(m,p,0xff100000|((read(m,WIDTH)-1)&4095));put(m,p+4,read(m,DEPTH));p=U(p+8)
        p=emit(m,p,0xf7000000,0xfffcfffc);p=call(SCISSOR,(p,255,0,0,0,0))
        p=rectangle(m,p,2,0,U(read(m,WIDTH)-2),read(m,HEIGHT));p=emit(m,p,0xe7000000,0);p=call(RESTORE,(p,))
        if read(m,MAXVIEW)!=0:
            p=emit(m,p,0xe7000000,0);p=call(SCISSOR,(p,255,0,0,0,0));p=emit(m,p,0xf7000000,0x00010001)
            half=S(read(m,HEIGHT))>>1;p=call(RECT,(p,0,half-6,read(m,WIDTH),half+6))
            if read(m,MAXVIEW)!=1:
                half=S(read(m,WIDTH))>>1;p=call(RECT,(p,half-1,0,half+1,read(m,HEIGHT)))
            if m[FORCE]:p=call(RECT,(p,0,0,read(m,WIDTH),read(m,HEIGHT)))
    if c.caller:p=emit(m,p,0xe7000000,0)
    return m,calls,p
def external(m,c):
    home=STACK+c.phase;return{p:v for p,v in m.items()if not home-512<=p<home+256}
def streams():
    a=struct.unpack('>135I',(O/'original-target.bin').read_bytes());d,r=payload(O/'flow-v3-nested-owner.o',FN);b=tuple(bound_blob(d,r,SYMBOLS));assert a==b;return a,b
class Machine(FactoryOracle):
    def __init__(self,words,c,connect_helpers=False):
        self.c=c;self.ordinal=0;self.connect_helpers=connect_helpers;entry=ENTRY;body=words;connected={}
        if c.caller:entry=WINDOW;body=CALLER_WORDS;connected.update(zip(range(ENTRY,ENTRY+len(words)*4,4),words));connected[WINDOW_END]=0
        if connect_helpers:
            assert c.providers
            manifest=json.loads((O/'provider-inputs-v4.json').read_text())
            for n in('func_1501A680','func_1501A6CC'):
                row=manifest['providers'][n];blob=(O/row['file']).read_bytes();assert hashlib.sha256(blob).hexdigest()==row['body_SHA256'];w=struct.unpack('>%dI'%row['body_words'],blob);connected.update(zip(range(row['address'],row['address']+len(blob),4),w))
        super().__init__(body,fixture(c),c,entry=entry,s={},connected=connected,arguments=(argument(c),))
        self.saved_f=self.f[20:].copy();self.window_fired=False
        if c.caller:self.code=WindowCode(self.code,self);self.code.ends={WINDOW_END}
    def record_call(self,t):
        assert t in(ENTRY,SCISSOR,RESTORE,RECT),hex(t);n=1 if t in(ENTRY,RESTORE)else 6 if t==SCISSOR else 5;a=tuple(map(U,self.arguments(n)));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t!=ENTRY:self.ordinal+=1
    def hook(self,t):
        assert not(self.connect_helpers and t in(RESTORE,RECT));t,a=self.calls[-1];value=provider(self.memory,self.c,t,a,self.ordinal)
        for i in range(6):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for register in(1,2,3,*range(4,16),24,25):self.r[register]=0xa5000000+register
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
    def run(self):
        if not self.c.caller:return super().run()
        try:super().run()
        except WindowBoundary:self.window_fired=True;return self
        raise AssertionError('Caller boundary did not fire')
    def verify(self):
        wanted,calls,result=reference(fixture(self.c),self.c)
        assert external(self.memory,self.c)==external(wanted,self.c),('memory',self.c,[(hex(p),v,wanted.get(p))for p,v in external(self.memory,self.c).items()if v!=wanted.get(p)][:8])
        assert self.calls==calls,('calls',self.c,self.calls,calls)
        assert self.r[4 if self.c.caller else 2]==result,('cursor',self.c,hex(result),hex(self.r[4 if self.c.caller else 2]))
        assert self.r[16:24]==self.before[16:24]and self.r[26:31]==self.before[26:31]and self.f[20:]==self.saved_f
        if self.c.caller:assert self.window_fired and self.r[31]==0x1510ff8c and self.r[2]==U(result-8)
        else:assert self.r[31]==self.before[31]
        return self
def corpus():
    n=0
    for (width,height),view,maxview,force in itertools.product(((320,240),(292,216),(1,1),(1023,1024),(0,0),(-1,-3),(0x80000000,0x7fffffff)),(0,1,-1),(0,1,2,3,-1),(0,1,128,255)):
        n+=1;yield Case(width,height,U(0x80400000+n*8),view,maxview,force,phase=8*(n%2),seed=n)
    for mutation,maxview,force in itertools.product(range(1,6),(0,1,2),(0,1)):
        n+=1;yield Case(maxview=maxview,force=force,mutation=mutation,seed=n)
    for redirect in range(1,7):
        n+=1;yield Case(redirect=redirect,seed=n)
    for alias,force in itertools.product((1,2,3),(0,1)):
        n+=1;yield Case(alias=alias,force=force,seed=n)
    for caller in(0,1):
        for view,maxview,force in itertools.product((0,1,-1),(0,1,2),(0,1)):
            n+=1;yield Case(view=view,maxview=maxview,force=force,caller=caller,phase=8*(n%2),seed=n)
    yield Case(view=1,null=1,seed=n+1)
def main():
    assert not(O/'guest-v5.json').exists();a,b=streams();n=0;coverage=set();windows=0
    for c in corpus():
        x,y=[Machine(w,c).run().verify()for w in(a,b)];assert(x.memory,x.r,x.f,x.hi,x.lo,x.condition,x.calls)==(y.memory,y.r,y.f,y.hi,y.lo,y.condition,y.calls);coverage|=x.visits;n+=1;windows+=c.caller
    reached=len(set(range(ENTRY,ENTRY+540,4))&coverage);assert reached==135
    connected=0;helper_coverage=set()
    for width,height,maxview,force,caller in itertools.product((6,8,292,320),(8,216,240),(0,1,2),(0,1),(0,1)):
        c=Case(width,height,maxview=maxview,force=force,caller=caller,providers=1,seed=1+connected)
        for words in(a,b):m=Machine(words,c,True).run().verify();helper_coverage|=m.visits;connected+=1
    manifest=json.loads((O/'provider-inputs-v4.json').read_text());covered={n:len(set(range(row['address'],row['address']+4*row['body_words'],4))&helper_coverage)for n,row in manifest['providers'].items()if n!='func_1501A490'}
    assert all(covered[n]==manifest['providers'][n]['body_words']for n in covered),covered
    result=dict(passed=True,cases=n,executions=n*2,target_words=reached,authentic_caller_window_words=12,caller_window_cases=windows,full_parent_implementation_claimed=False,original_integer_provider_executions=connected,original_integer_provider_words=covered,scissor_provider_remains_opaque=True,all_original_raw_returned_RAM_GPR_FPR_HILO_condition_and_calls_equal=True,opaque_provider_clobbers_mutations_and_cursor_redirects=True,source_installed=False,matching_credit=0)
    (O/'guest-v5.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
