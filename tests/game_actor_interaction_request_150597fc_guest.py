"""N194 bounded MIPS actor/player interaction contract and actual callers."""
from dataclasses import dataclass,replace
import itertools,struct
from tools.experiments import game_actor_interaction_request_150597fc_compile as q
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
U=q.U;S=q.S;ENTRY=q.ENTRY;HELPER=0x1505959c
SYMS=q.symbols();PLAYERS=SYMS['D_800CC2D0'];COUNT=SYMS['D_8008FD8C'];MASK=SYMS['D_800CC268'];CURRENT=SYMS['D_800C3E78']
ATTACH=0x60000;ACTOR=0x62000
@dataclass(frozen=True)
class Case:
    count:int=1;mask:int=1;eligible:int=0;gate:int=0;actor_mode:int=0;identity:int=0x57;byte128:int=0;tag:int=0;fa:int=0;fp:int=0;mutation:int=0;alias:int=0;seed:int=0;phase:int=0
def signed_count(c):return ((c.count&255)^128)-128
def actor(c):return ACTOR if c.alias==0 else PLAYERS+812*(max(0,c.eligible) if c.alias==1 else 25)
def regions(c):return ((PLAYERS,812*max(26,signed_count(c))),(ATTACH,428),(ACTOR,812),(COUNT,1),(MASK,4),(CURRENT,1))
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-256,512)}
    for base,n in regions(c):m.update({base+j:(j*29+c.seed*11+90)&255 for j in range(-4,n+4)})
    put(m,COUNT,c.count,1);put(m,MASK,c.mask);put(m,CURRENT,c.tag,1)
    for i in range(max(26,signed_count(c))):
        p=PLAYERS+812*i
        for off,v in ((0x13c,0),(0x89,0),(0x104,0),(0x127,0),(0x1ca,1)):m[p+off]=v
        put(m,p,1);put(m,p+0x28,0);put(m,p+0x31c,ATTACH)
        if i!=c.eligible:
            rejection=i%5
            if rejection==0:m[p+0x13c]=1
            elif rejection==1:m[p+0x89]=1
            elif rejection==2:put(m,p,0x10001)
            elif rejection==3:m[p+0x104]=1
            else:m[p+0x127]=255
    p=PLAYERS+812*max(0,c.eligible);a=actor(c)
    put(m,p+0x28,c.fp);m[p+0x128]=c.byte128
    m[ATTACH+0x27]=0;m[ATTACH+0x19b]=0
    m[a+0x13d]=0;m[a+0x104]=1 if c.actor_mode==0 else 0;m[a+4]=c.identity
    put(m,a+0x25c,0x1008 if c.actor_mode==1 else 8);put(m,a+0x28,c.fa)
    if c.gate==1:m[ATTACH+0x27]=1
    elif c.gate==2:m[p+0x1ca]=0
    elif c.gate==3:m[a+0x13d]=1
    elif c.gate==4:m[a+0x104]=0;put(m,a+0x25c,8);m[a+4]=0x10
    elif c.gate==5:put(m,a+0x28,0x3f800000)
    elif c.gate==6:put(m,p+0x28,0xbf800000)
    elif c.gate==7:put(m,a+0x25c,0x1000)
    elif c.gate==8:m[ATTACH+0x19b]=1
    elif c.gate==9:m[a+4]=0xa9;m[p+0x128]=1
    elif c.gate==10:m[a+4]=0xa8;m[p+0x128]=0
    elif c.gate==11:m[p+0x13c]=1
    elif c.gate==12:m[p+0x89]=1
    elif c.gate==13:put(m,p,0x10001)
    elif c.gate==14:m[p+0x104]=1
    elif c.gate==15:m[p+0x127]=255
    return m
def public(m):return {a:b for a,b in m.items() if not STACK-256<=a<STACK+512}
def digest(m,c):
    h=2166136261
    for base,n in regions(c):
        for i in range(-4,n+4):h=U((h^m[base+i])*16777619)
    return h
def observe(m,index):
    p=PLAYERS+812*index
    return (read(m,p+0x3c),m[p+0x13c],read(m,ATTACH+0x18,2),m[ATTACH+0x17],m[ATTACH+0x1a])
def provider(m,c,index):
    if c.mutation:
        m[actor(c)+0x13d]=255;put(m,PLAYERS+812*index+0x3c,0xdeadbeef);m[ATTACH+0x19b]=0x80
def selection(m,c,portable=False):
    count=((m[COUNT]^128)-128);mask=read(m,MASK);index=0
    while index<count:
        if portable and (index>26 or (index==26 and mask&(1<<26))):return None
        p=PLAYERS+812*index
        if mask&(1<<(index&31)) and m[p+0x13c]==0 and m[p+0x89]==0 and read(m,p)==1 and m[p+0x104]==0 and m[p+0x127]!=255:break
        index+=1
    return index,count
def reference(initial,c):
    m=dict(initial);index,count=selection(m,c);calls=[];observations=[]
    if index==count:return m,calls,observations
    p=PLAYERS+812*index;a=actor(c)
    if m[p+0x13c]:return m,calls,observations
    assert read(m,p+0x31c)==ATTACH
    if m[ATTACH+0x27] or not m[p+0x1ca] or m[a+0x13d]:return m,calls,observations
    flags=read(m,a+0x25c);identity=m[a+4]
    if not (m[a+0x104] or flags&0x1000 or identity==0x57):return m,calls,observations
    # IEEE equality against zero accepts either signed zero and rejects NaNs.
    if read(m,a+0x28)&0x7fffffff or read(m,p+0x28)&0x7fffffff or not flags&8 or m[ATTACH+0x19b]:return m,calls,observations
    if identity==0xa9 and m[p+0x128]:return m,calls,observations
    if identity==0xa8 and not m[p+0x128]:return m,calls,observations
    put(m,p+0x3c,0);m[p+0x13c]=(m[CURRENT]+100)&255;put(m,ATTACH+0x18,0,2)
    calls.append((HELPER,(a,index)));observations.append(observe(m,index));provider(m,c,index)
    return m,calls,observations
class Oracle(FactoryOracle):
    def __init__(self,words,m,c,entry=ENTRY,connected=None):
        super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=(actor(c),0x81234567,0xaabbccdd,0xdeadbeef))
        self.c=c;self.observations=[];self.visits=set()
    def execute(self,w):
        self.visits.add(self.current_pc);super().execute(w)
    def record_call(self,t):
        assert t in (ENTRY,HELPER),hex(t)
        args=tuple(map(U,self.arguments(2 if t==HELPER else 1)))
        self.calls.append((t,args));self.events.append(('CALL',t,args))
        if t==HELPER:self.observations.append(observe(self.memory,args[1]))
    def hook(self,t):
        assert t==HELPER;provider(self.memory,self.c,self.calls[-1][1][1])
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
def streams():
    out=[('original',struct.unpack('>115I',(q.O/'original-func_150597FC.bin').read_bytes()))]
    for name in ('selected','selected-generic','selected-generated'):
        blob,refs=q.payload(q.O/(name+'-owner.o'),q.FN);out.append((name,tuple(q.bound_blob(blob,refs,SYMS))))
    assert out[0][1]==out[2][1]==out[3][1];return out
def corpus():
    for value in range(256):
        count=((value^128)-128);index=max(0,count-1) if value%4==0 else 0
        yield Case(count=value,mask=(U(1<<(index&31)),0,0xffffffff,0x80000001)[value%4],eligible=index,tag=value,mutation=value&1,seed=value%8,phase=(value&1)*8)
    for index,gate in itertools.product(range(26),range(16)):
        yield Case(26,U(1<<index),index,gate,tag=(index*11)&255,mutation=index&1,seed=gate%8)
    for mode,identity,b,alias,mutation in itertools.product(range(3),(0x10,0x57,0xa8,0xa9),(0,1,128,255),range(3),range(2)):
        yield Case(actor_mode=mode,identity=identity,byte128=b,alias=alias,mutation=mutation,tag=255,seed=alias,phase=alias%2*8)
    values=(0,0x80000000,1,0x80000001,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc12345,0x7f812345)
    for fa,fp in itertools.product(values,values):yield Case(fa=fa,fp=fp,tag=156)
    for index in (26,31,32,63,64,95,96,126):yield Case(127,U(1<<(index&31)),index,tag=155)
    yield Case(27,0,-1)
    # Negative counts bypass scan eligibility but still probe player zero.
    # In particular this reaches the post-scan unk13C rejection delay.
    for gate in range(16):yield Case(count=255,gate=gate,tag=255,mutation=gate&1)
def full(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.current_pc,m.delay_of,m.all_accesses
def visible(m):return public(m.memory),tuple(m.r[i] for i in (*range(16,24),28,29,30,31)),m.f[20:],m.calls,m.observations
def caller(words,c,which):
    rom=(q.R/'conker/conker.us.bin').read_bytes();start=0x150526e4 if which==0 else 0x150b1b54
    # Observe the next opaque call after its actual delay-slot update, or
    # stop at the first caller's no-call branch continuation.
    stop=0x1505270c if which==0 else 0x150b1b78
    offset=start-0x15000000+0x2d4b0;window=struct.unpack_from('>'+str((stop-start)//4+(2 if which else 0))+'I',rom,offset)
    connected=dict(zip(range(ENTRY,ENTRY+len(words)*4,4),words))
    if which==0:connected[stop]=0
    other=0x150526f8
    class CallerOracle(Oracle):
        def record_call(self,t):
            if t in (ENTRY,HELPER):return super().record_call(t)
            assert t==(0x150562fc if which==0 else 0x1505e650)
            args=tuple(map(U,self.arguments(1 if which==0 else 7)))
            self.calls.append((t,args));self.events.append(('CALL',t,args))
        def hook(self,t):
            if t==HELPER:return super().hook(t)
            assert t in (0x150562fc,0x1505e650);raise WindowBoundary
    m=CallerOracle(window,fixture(c),c,entry=start,connected=connected);m.r[16]=actor(c)
    # Other caller inputs feed only the following call; supply real mapped slots.
    m.r[17]=PLAYERS;m.r[18]=0x12345678;m.r[19]=0xabcdef01
    m.code=WindowCode(m.code,m);m.code.ends=(stop,) if which==0 else ()
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Caller did not reach its next-call boundary')
    expected,calls,obs=reference(fixture(c),c)
    next_calls=[]
    if which:next_calls=[(0x1505e650,(actor(c),0,0x3f800000,0,0,0,0))]
    elif expected[actor(c)+0x13d]:next_calls=[(0x150562fc,(actor(c),))]
    assert public(m.memory)==public(expected) and m.calls==[(ENTRY,(actor(c),))]+calls+next_calls and m.observations==obs
    assert m.r[29]==STACK+c.phase
    return m
def main():
    ss=streams();coverage=[set() for _ in ss];count=0;portable=0
    for c in corpus():
        initial=fixture(c);expected,calls,obs=reference(initial,c);portable+=selection(initial,c,True)!=None;models=[]
        for i,(label,words) in enumerate(ss):
            m=Oracle(words,initial,c);saved=m.r[:];sf=m.f[:];m.run()
            assert public(m.memory)==public(expected) and m.calls==calls and m.observations==obs,(count,c,label,m.calls,calls)
            assert all(m.r[j]==saved[j] for j in (*range(16,24),28,29,30,31)) and m.f[20:]==sf[20:]
            coverage[i]|={pc for pc in m.visits if ENTRY<=pc<ENTRY+len(words)*4};models.append(m)
        assert all(visible(m)==visible(models[0]) for m in models[1:]);assert full(models[0])==full(models[2])==full(models[3]);count+=1
        if count%128==0:print('Guest cases',count,flush=True)
    connected=0
    for c in (Case(),Case(gate=1),Case(count=255),Case(mutation=1),Case(identity=0xa8,byte128=1),Case(alias=1,actor_mode=1)):
        for which in (0,1):
            models=[caller(words,c,which) for _,words in ss];connected+=4
            assert all(visible(m)==visible(models[0]) for m in models[1:]);assert full(models[0])==full(models[2])==full(models[3])
    cuts=0
    for c in (Case(count=0),Case(count=255),Case(),Case(count=26,mask=1<<25,eligible=25),Case(fa=0x7fc12345)):
        initial=fixture(c);base=Oracle(ss[0][1],initial,c);base.run()
        for cut in range(base.all_accesses+1):
            models=[]
            for i in (0,2,3):
                m=Oracle(ss[i][1],initial,c);m.cut=cut
                try:m.run()
                except AccessBoundary:assert m.all_accesses==cut
                else:assert cut==base.all_accesses
                models.append(m);cuts+=1
            assert full(models[0])==full(models[1])==full(models[2])
    return q.report('guest-screen',dict(function=q.FN,cases=count,executions=count*4,portable_object_cases=portable,coverage_words=[len(v) for v in coverage],unvisited_word_indices=[[i for i in range(len(words)) if ENTRY+i*4 not in coverage[j]] for j,(_,words) in enumerate(ss)],caller_window_executions=connected,actual_next_call_argument_words_observed=True,fault_prefix_executions=cuts,all_public_bytes_arguments_observations_and_saved_state_equal=True,all256_signed_count_byte_patterns=True,all26_declared_players=True,guest_diagnostic_mod32_extended_indices=True,helper_observes_all_three_prior_clears=True,helper_two_arguments_and_four_outgoing_homes_clobbered=True,volatile_GPR_FPR_and_HILO_clobbers=True,original_and_both_normalized_full_machine_states_equal=True,float_domain='IEEE signed zero, finite, subnormal, infinity and NaN comparisons; no FCSR equivalence claim',source_installed=False,matching_credit=0))
if __name__=='__main__':main()
