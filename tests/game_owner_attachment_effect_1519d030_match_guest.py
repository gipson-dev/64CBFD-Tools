"""Original/direct/padded constructor, actual transform/factory/copy and caller ABI."""
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import *
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary,TrackedCode
from tools.tests import test_game_owner_bound_effect_submit_match as oldcb

ENTRY=0x1519d030;CALLBACK=0x1519e464;INTERPOLATE=0x1519e304;TRANSFORM=0x15143134;FACTORY=0x15147a80;COPY=0x10022ec0;ALLOC=0x15167a68;ZERO=0x100226f0;GROUP=0x1519e3bc;RESET=0x1519e688;RECORD_FACTORY=0x151491f4
OWNER=0x30000;EFFECT=0x50000;MATRICES=0x60000;COMMAND=0x70000;MARK=0x80000;TABLE=0x800a8b80
U=lambda n:n&0xffffffff
@dataclass(frozen=True)
class Case:
    owner:int=OWNER
    index:int=3
    duration:int=300
    persistent:int=0
    channel:int=255
    context:int=0x12345678
    present:bool=True
    allocated:bool=True
    mutation:int=0
    phase:int=0
    seed:int=0
    count:int=5
    command:int=0

@lru_cache(maxsize=None)
def code(name):return struct.unpack('>'+str(len((O/'inventory-v35'/(name+'.bin')).read_bytes())//4)+'I',(O/'inventory-v35'/(name+'.bin')).read_bytes())
def data(m,p,n):return bytes(m[p+i]for i in range(n))
def public(m):return{p:b for p,b in m.items()if not STACK-4096<=p<STACK+4096}
def values(c):return tuple(bits(v+c.seed%4)for v in(11.,-12.,13.))
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
    for base,size in((OWNER-32,0x500),(EFFECT-32,0x8000),(MATRICES,0x4000),(COMMAND,32),(MARK,16),(TABLE-64,10*64)):
        m.update({base+i:(i*13+c.seed*19+90)&255 for i in range(size)})
    put(m,OWNER,1);m[OWNER+59]=(c.seed*29+107)&255;put(m,OWNER+0x1d4,MATRICES if c.present else 0)
    for i,v in enumerate((1.25,-2.5,3.75)):put(m,OWNER+20+i*4,bits(v+c.seed%4))
    p=TABLE+(c.index if c.owner else c.index&7)*64
    for at,v in((0,bits(1.5)),(4,bits(-2.25)),(12,c.count),(20,bits(.25)),(24,bits(-.5)),(28,bits(1.0)),(40,bits(2.5)),(44,bits(-3.5)),(48,bits(4.5)),(52,bits(-5.5))):put(m,p+at,v)
    for at,v in((32,-32768),(34,32767),(36,-1),(56,0x1234),(58,0x8001)):put(m,p+at,v&65535,2)
    m[p+8]=(c.seed+55)&255;m[p+16]=(c.seed*7)&7
    for i in range(4):m[p+60+i]=(c.seed*13+i*31)&255
    m[COMMAND+4]=c.command&255;put(m,MARK,0);return m
def expected_payload(initial,c,home):
    p=TABLE+c.index*64;out=bytearray(data(initial,home-124,96))
    def store(at,v,n=4):out[at:at+n]=int(v&((1<<(n*8))-1)).to_bytes(n,'big')
    store(0,c.owner);store(4,initial[c.owner+59],1);store(5,initial[p+16],1);store(6,2,1);store(7,0,1)
    for at in(8,12,16):store(at,read(initial,p+12+at))
    if c.present:
        # Actual interpolation evaluates (transformed-0)*1+0 at single precision.
        for i,v in enumerate(values(c)):store(20+4*i,bits(floating(bits(floating(bits(floating(v)-0.0))*1.0))+0.0))
        if c.mutation&1:store(8,bits(99.))
    for at in(32,44):store(at,0)
    for at,src,n in((36,0,4),(40,4,4),(64,8,1),(66,32,2),(68,34,2),(70,36,2),(56,40,4),(52,44,4),(48,48,4),(60,52,4),(72,56,2),(74,58,2)):
        store(at,read(initial,p+src,n),n)
    store(76,c.index,1)
    for i in range(3):store(80+4*i,read(initial,c.owner+20+4*i))
    for i in range(4):store(92+i,initial[p+60+i],1)
    return bytes(out)

class Machine(FactoryOracle):
    def __init__(self,words,c,entry=ENTRY,window=False):
        linked={}
        for address,name in((INTERPOLATE,'func_1519E304'),(FACTORY,'func_15147A80'),(COPY,'memcpy')):
            linked.update(zip(range(address,address+len(code(name))*4,4),code(name)))
        if entry!=ENTRY:linked.update(zip(range(ENTRY,ENTRY+528,4),words));words=code('func_1519E3BC')if entry==GROUP else self.window_code()
        initial=fixture(c);args=(c.owner,c.index,U(c.duration),U(c.persistent),U(c.channel),U(c.context))if entry==ENTRY else(c.owner,U(c.duration),c.channel&255,U(c.context))
        super().__init__(words,initial,c,entry=entry,s=SYMBOLS,connected=linked,arguments=args)
        self.c=c;self.initial=dict(self.memory);self.requests=[];self.payloads=[];self.transforms=[];self.allocations=[];self.constructor_home=STACK+c.phase;self.root_accesses=0;self.root_cut=None;self.root_entry=entry;self.root_end=entry+len(words)*4;self.all_accesses=0;self.ordinal=0
        if window:
            put(self.memory,STACK+c.phase+0x16c,c.owner);put(self.memory,STACK+c.phase+0x178,c.channel);self.r[18]=COMMAND;self.initial=dict(self.memory);self.code=WindowCode(self.code,self)
    @staticmethod
    def window_code():
        rom=(R/'conker/conker.us.bin').read_bytes();return struct.unpack_from('>12I',rom,0x52b1c)
    def access(self):
        if self.own_instruction:
            if self.root_entry<=self.current_pc<self.root_end:
                if self.root_accesses==self.root_cut:raise AccessBoundary
                self.root_accesses+=1
            self.all_accesses+=1
    def record_call(self,t):
        counts={ENTRY:6,INTERPOLATE:6,TRANSFORM:3,FACTORY:11,ALLOC:6,COPY:3,ZERO:2,RESET:0,RECORD_FACTORY:8};assert t in counts,hex(t)
        a=tuple(U(v)for v in self.arguments(counts[t]));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==ENTRY:self.constructor_home=self.r[29]
        if t==FACTORY:self.requests.append((a,data(self.memory,a[0],28)))
        if t==TRANSFORM:self.transforms.append((a,tuple(read(self.memory,a[0]+4*i)for i in range(3))))
        if t==COPY:
            snapshot=data(self.memory,a[1],a[2]);self.copy_observations.append((snapshot,a[0],a[2]))
            if a[2]==96:self.payloads.append(snapshot)
    def hook(self,t):
        c=self.c;a=self.calls[-1][1];value=0
        if t==TRANSFORM:
            for i,v in enumerate(values(c)):put(self.memory,a[1]+4*i,v)
            assert a[2]==MATRICES+self.initial[TABLE+c.index*64+16]*64 or self.root_entry==GROUP
            if c.mutation&1:
                put(self.memory,a[0],bits(99.));put(self.memory,OWNER+20,bits(777.));self.memory[OWNER+59]^=0x80;put(self.memory,TABLE+c.index*64,bits(999.))
            if c.mutation&2:
                put(self.memory,self.constructor_home+16,0xdead00e1);put(self.memory,self.constructor_home+20,0x87654321)
        elif t==ALLOC:
            assert a[0]==34 and a[3]==a[5]==1
            count=self.requests[-1][1][21];assert a[2]==256+count*36
            value=EFFECT+self.ordinal*0x4000 if c.allocated else 0;self.ordinal+=1;self.allocations.append((a,value))
            if c.mutation&4:put(self.memory,OWNER+24,bits(555.));put(self.memory,TABLE+c.index*64+4,bits(888.))
        elif t==ZERO:
            assert a[1]==16
            for i in range(16):self.memory[a[0]+i]=0
        elif t==RESET:put(self.memory,MARK,0x12345678)
        elif t==RECORD_FACTORY:pass
        else:raise AssertionError(hex(t))
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
    def verify_constructor(self):
        c=self.c
        if not c.owner:assert not self.calls and self.r[2]==0;return self
        assert len(self.requests)==len(self.allocations)==1
        args,request=self.requests[0];channel=0xe1 if c.present and c.mutation&2 else c.channel&255;context=0x87654321 if c.present and c.mutation&2 else U(c.context)
        assert args[1:]==(96,36,3,3,3,0,0,0,channel,context)
        assert int.from_bytes(request[12:14],'big')==c.duration&65535
        assert int.from_bytes(request[14:16],'big')==(2+(1 if c.persistent&255 else 0)+(4 if c.present else 0))and int.from_bytes(request[16:20],'big')==4 and request[21]==c.count&255
        assert self.allocations[0][0][1]==context and self.allocations[0][0][4]==channel
        if c.present:
            expected=expected_payload(self.initial,c,STACK+c.phase)
            if c.allocated:assert self.payloads==[expected],(c,'Payload differs from independent field map')
        elif c.allocated:assert self.payloads==[expected_payload(self.initial,c,STACK+c.phase)]
        if c.allocated:
            assert self.r[2]==EFFECT and read(self.memory,EFFECT+0x98)==EFFECT+0xa0
            assert data(self.memory,EFFECT+0xa0,96)==self.payloads[0]
            assert data(self.memory,EFFECT+0x10,28)==request
        else:assert not self.payloads and self.r[2]==0
        return self

class WindowEnd(Exception):pass
class WindowCode(TrackedCode):
    def __getitem__(self,pc):
        if pc in(0x150265b4,0x1502569c):self.owner.stopped=pc;raise WindowEnd
        return super().__getitem__(pc)
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.trace,m.requests,m.payloads,m.allocations
def corpus():
    for present,allocated,persistent,duration,mutation,phase in itertools.product((False,True),(False,True),(0,1,0xff,0x12340000),(-32768,300,32767),(0,1,2,4),(0,8)):
        yield Case(duration=duration,persistent=persistent,present=present,allocated=allocated,mutation=mutation,phase=phase,seed=(duration+mutation)&7,count=0x12340000|((duration+mutation)&255))
    for byte in range(256):yield Case(index=byte&7,channel=0x12340000|byte,count=0x87650000|byte,seed=byte)
    for seed in(0,1,255):yield Case(owner=0,index=0x7fffffff,seed=seed)

class CallbackMachine(oldcb.OwnerBoundEffectOracle):
    def __init__(self,words,c):super().__init__(words,oldcb.fixture(c),c);self.trace=[]
    def get(self,p,n):
        v=super().get(p,n)
        if self.own_instruction:self.trace.append(('R',p,n,v))
        return v
    def put(self,p,v,n):
        super().put(p,v,n)
        if self.recording and self.own_instruction:self.trace.append(('W',p,n,U(v)&((1<<(n*8))-1)))
    def record_call(self,t):
        counts={ENTRY:6,oldcb.ATTACH_EFFECT:3,oldcb.LINK_EFFECT:3};a=tuple(self.arguments(counts[t]));self.calls.append((t,a));self.events.append(('CALL',t,a))
def main():
    dest=O/'guest-v38.json';assert not dest.exists()and json.loads((O/'inventory-v35.json').read_bytes())['passed']
    original=code(FN);raw=tuple(bound_blob(*payload(O/'candidate-v44-owner.o',FN),SYMBOLS));padded=tuple(bound_blob(*payload(O/'selected-v34-generic.o',FN),SYMBOLS));assert original==raw==padded
    count=0;seen=set();providers=set();channels=set();counts=set()
    for c in corpus():
        ms=[Machine(ws,c).run().verify_constructor()for ws in(original,raw,padded)];assert state(ms[0])==state(ms[1])==state(ms[2]);seen.update(ms[0].visits);providers.update(ms[0].visits)
        if c.owner:channels.add(ms[0].allocations[0][0][4]);counts.add(ms[0].requests[0][1][21])
        count+=1
    assert channels==counts==set(range(256))
    callbacks=0;cbraw=tuple(bound_blob(*payload(O/'candidate-v44-owner.o',CB),SYMBOLS));cbpad=tuple(bound_blob(*payload(O/'selected-v34-generic.o',CB),SYMBOLS));cborig=code(CB);assert cbpad==cborig
    cbseen=set()
    cbcases=[oldcb.Case(live=a,same_identity=b,matrices=d,effect=e,attach=f,phase=p,duration=-32768 if p else 32767,flags=0xff,slot=255,context=128)for a,b,d,e,f,p in itertools.product((False,True),(False,True),(False,True),(False,True),(False,True),(0,8))]
    cbcases +=[oldcb.Case(seed=i,flags=i,slot=255-i,context=i,duration=i-128)for i in range(256)]
    for c in cbcases:
        ms=[CallbackMachine(ws,c).run()for ws in(cborig,cbraw,cbpad)];expected,calls=oldcb.reference(oldcb.fixture(c),c);calls=[(t,a[:3]if t==oldcb.LINK_EFFECT else a)for t,a in calls]
        for m in ms:assert oldcb.public(m.memory)==oldcb.public(expected)and m.calls==calls
        assert (ms[0].memory,ms[0].r,ms[0].f,ms[0].trace)==(ms[2].memory,ms[2].r,ms[2].f,ms[2].trace)
        cbseen.update(ms[0].visits);callbacks+=1
    parents=0;group_seen=set()
    for present,allocated,owner,phase,channel in itertools.product((False,True),(False,True),(0,OWNER),(0,8),(0,255)):
        c=Case(owner=owner,present=present,allocated=allocated,phase=phase,channel=channel)
        ms=[Machine(ws,c,entry=GROUP).run()for ws in(original,raw,padded)];assert state(ms[0])==state(ms[1])==state(ms[2]);calls=[a for t,a in ms[0].calls if t==ENTRY];assert calls==[(owner,3,300,0,channel,U(c.context)),(owner,4,300,0,channel,U(c.context))]
        assert[t for t,_ in ms[0].calls].count(RESET)==1 and[t for t,_ in ms[0].calls].count(RECORD_FACTORY)==1;group_seen.update(ms[0].visits);parents+=1
    windows=0
    for command,owner,allocated,channel,phase in itertools.product((0,1,255),(0,OWNER),(False,True),(0,0x123400ff),(0,8)):
        c=Case(owner=owner,index=0,duration=300,persistent=0,channel=channel,context=0,command=command,phase=phase,allocated=allocated)
        ms=[]
        for ws in(original,raw,padded):
            m=Machine(ws,c,entry=0x1502566c,window=True)
            try:m.run()
            except WindowEnd:pass
            else:raise AssertionError('Caller window did not stop at an observed exit')
            ms.append(m)
        assert state(ms[0])==state(ms[1])==state(ms[2]);calls=[a for t,a in ms[0].calls if t==ENTRY]
        assert calls==([]if command else[(owner,0,300,0,U(channel),0)])
        if not command:assert ms[0].r[2]==1
        windows+=1
    faults=0
    for c in(Case(),Case(present=False),Case(allocated=False),Case(mutation=2,phase=8)):
        full=Machine(original,c).run()
        for cut in range(full.root_accesses):
            ms=[]
            for ws in(original,padded):
                m=Machine(ws,c);m.root_cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Access cut did not fire')
                assert m.root_accesses==cut;ms.append(m)
            assert state(ms[0])==state(ms[1]);faults+=1
    result=dict(passed=True,constructor_cases=count,constructor_executions=count*3,root_words_visited=len(seen&set(range(ENTRY,ENTRY+528,4))),all256_actual_outgoing_channels_observed=True,all256_actual_factory_count_bytes_observed=True,actual_interpolation_words=46,actual_factory_words=115,actual_copy_words=11,provider_words_visited={n:len(providers&set(range(a,a+4*len(code(n)),4)))for a,n in((INTERPOLATE,'func_1519E304'),(FACTORY,'func_15147A80'),(COPY,'memcpy'))},callback_cases=callbacks,callback_executions=callbacks*3,callback_words_visited=len(cbseen&set(range(CALLBACK,CALLBACK+268,4))),callback_raw_private_frame_projection_only=True,callback_original_and_padded_full_states_identical=True,callback_link_observation_uses_actual_three_argument_API=True,actual_group_caller_words=42,group_caller_cases=parents,group_caller_words_visited=len(group_seen&set(range(GROUP,GROUP+168,4))),external_original_caller_window_cases=windows,external_caller_return_discard_and_success_flag_verified=True,original_padded_access_cut_pairs=faults,independent_constructor_field_map_including_indeterminate_source_bytes_for_same_frame=True,guest_incoming_home_mutations_not_portable_C_claim=True,full_hardware_FCSR_and_gameplay_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
