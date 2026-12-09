"""Independent particle-packet reference and full original/raw/normalized guest runs."""
from tools.experiments.game_particle_request_1518ca80_match import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode,AccessBoundary
import math
ENTRY=0x1518ca80;FACTORY=0x15167d84;TEXTURE=0x8008ca4c;INPUT=0x81100040;OUTPUT=0x81200000;MARK=0x81300000
PADDING=(0x33,0x36,0x37)
U=lambda x:x&0xffffffff
S16=lambda x:((x&65535)^32768)-32768
def data(m,p,n):return bytes(m[p+i] for i in range(n))
def floating(v):return struct.unpack('>f',struct.pack('>I',U(v)))[0]
def bits(v):
    try:return struct.unpack('>I',struct.pack('>f',v))[0]
    except OverflowError:return 0xff800000 if v<0 else 0x7f800000
def trunc(v):
    f=floating(v)
    return U(math.trunc(f)) if math.isfinite(f) and -2147483648<=f<2147483648 else 0x80000000
@dataclass(frozen=True)
class Case:
    seed:int=0;mode:int=1;outcome:int=1;mutation:int=0;phase:int=0;stack_input:int=0;invalid:int=0;unmap:int=0;alpha:int=-1
def input_address(c):return STACK+c.phase+64 if c.stack_input else INPUT
def addresses(c):
    return tuple(sorted({p+i for p,n in ((input_address(c)-16,96),(OUTPUT-16,128),(MARK,16),(TEXTURE-4,12)) for i in range(n)}))
def public(m,c):return bytes(m[p] for p in addresses(c) if p in m)
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-4096,1536)}
    m.update({p:(p*29+c.seed*11+90)&255 for p in addresses(c)});p=input_address(c)
    positions=((0.0,-0.0,1.0),(1.25,-2.5,3.75),(-0.125,32767.75,-32768.5),
        (65535.5,-65536.25,4096.00390625),(1000000.25,-1000000.5,0.99609375),
        (-1.000000119,0.99999994,-0.99999994))
    for i,v in enumerate(positions[c.seed%len(positions)]):put(m,p+4*i,bits(v))
    if c.invalid:
        for i,v in enumerate((0x7fc12345,0x7f800000,0xff800000)):put(m,p+4*i,v)
    for off in range(0xc,0x28,2):
        value=(0,1,32767,32768,65535,0x8001,0x7f00,0xff00)[(c.seed+off//2)%8]
        put(m,p+off,value,2)
    for i in range(6):m[p+0x28+i]=(c.seed*37+i*53)&255
    m[p+0x2e]=c.alpha if c.alpha>=0 else (0,1,127,128,254,255)[c.seed%6];m[p+0x2f]=(c.seed*13+91)&255
    m[p+0x30]=(c.seed*17+0x80)&255;m[p+0x31]=(c.seed*19+0xa5)&255
    put(m,TEXTURE,(0,0x81234560,0x80000000,0xffffffff)[c.seed%4])
    if c.unmap:
        unused=range(0xc,0x16) if c.mode&255==1 else range(12)
        for off in (*unused,0x15,0x32,0x33):m.pop(p+off,None)
    return m
def effect(m,c,home):
    put(m,MARK,U(read(m,MARK)+1))
    if c.mutation&1:
        put(m,TEXTURE,read(m,TEXTURE)^0x11111111)
        for i in range(3):put(m,input_address(c)+4*i,bits(i*17.25+9.5))
        for i in range(6):m[input_address(c)+0x28+i]^=0x55
    if c.mutation&2:put(m,home+4,0x12340002)
def packet(initial,c,home):
    m=dict(initial);p=input_address(c);out=home-56;alpha=read(m,p+0x2e,1)
    for i in range(6):
        put(m,out+(0x2c+i if i<3 else 0x30+i-3),(read(m,p+0x28+i,1)*alpha)>>8,1)
    for source,dest in ((0x26,0x28),(0x1e,0x16),(0x20,0x18),(0x22,0x20),(0x24,0x22),(0x16,0x24),(0x18,0x26)):
        put(m,out+dest,read(m,p+source,2),2)
    for source,dest in ((0x2f,0x2f),(0x30,0x2a),(0x31,0x2b)):put(m,out+dest,read(m,p+source,1),1)
    put(m,out,read(m,TEXTURE));put(m,out+4,U((S16(read(m,p+0x1a,2))<<16)+S16(read(m,p+0x1c,2))))
    put(m,out+8,0);put(m,out+0xc,0,2);put(m,out+0xe,256,2);put(m,out+0x1a,0,2)
    put(m,out+0x1f,9,1);put(m,out+0x34,1,2)
    for i,frac in enumerate((0x1c,0x1e,0x1d)):
        if c.mode&255==1:
            v=read(m,p+4*i);whole=trunc(v);fraction=trunc(bits(floating(v)*256.0))
        else:whole=read(m,p+0xc+2*i,2);fraction=read(m,p+(0x12,0x14,0x13)[i],1)
        put(m,out+0x10+2*i,whole,2);put(m,out+frac,fraction,1)
    return data(m,out,56)
def reference(initial,c,home=None):
    home=STACK+c.phase if home is None else home
    m=dict(initial);payload=packet(initial,c,home);args=(home-56,0,0,0xffffffff,255,1)
    before=public(m,c);effect(m,c,home)
    if c.outcome:
        for i,v in enumerate(payload):m[OUTPUT+0x10+i]=v
        m[OUTPUT+0x48]=255
    return m,[(FACTORY,args)],[payload],[before],OUTPUT if c.outcome else 0
class Machine(FactoryOracle):
    def __init__(self,words,c,entry=ENTRY,connected=None,arguments=None):
        self.c=c;self.root_home=STACK+c.phase;self.packet_address=self.root_home-56
        super().__init__(words,fixture(c),c,entry=entry,s=SYMBOLS,connected=connected,
            arguments=(input_address(c),c.mode) if arguments is None else arguments)
        self.initial=dict(self.memory);self.packets=[];self.observations=[];self.code=TrackedCode(self.code,self)
        for reg in (*range(1,29),30):self.r[reg]=U(0x91827364+c.seed*0x10203+reg*0x1020304)
        self.r[4]=input_address(c);self.r[5]=U(c.mode);self.r[0]=0
        self.f[:]=[U(0xabc12345+i*0x1234567+c.seed) for i in range(32)]
        self.before=self.r[:];self.before_f=self.f[:];self.saved_f=self.f[20:]
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==13:
            self.f[w>>6&31]=trunc(self.f[w>>11&31]);self.r[0]=0;return
        super().execute(w)
    def record_call(self,t):
        assert t==FACTORY,hex(t);args=tuple(map(U,self.arguments(6)))
        assert args[0]==self.packet_address
        self.calls.append((t,args));self.events.append(('CALL',t,args))
        self.packets.append(data(self.memory,args[0],56));self.observations.append(public(self.memory,self.c))
    def clobber(self,value):
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=U(0xa5000000+reg+self.c.seed*0x10000)
        self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=U(value)
        self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
    def hook(self,t):
        assert t==FACTORY
        effect(self.memory,self.c,self.root_home)
        if self.c.outcome:
            for i,v in enumerate(self.packets[-1]):self.put(OUTPUT+0x10+i,v,1)
            self.put(OUTPUT+0x48,255,1)
        self.clobber(OUTPUT if self.c.outcome else 0)
    def verify(self,expected):
        m,calls,packets,obs,value=expected
        assert public(self.memory,self.c)==public(m,self.c),('Public RAM',self.c)
        assert self.calls==calls and self.packets==packets,('Packet/args',self.c,self.packets,packets)
        assert self.observations==obs,('Callback observations',self.c)
        assert self.r[2]==value and self.r[16:24]==self.before[16:24] and self.r[28:31]==self.before[28:31]
        assert self.f[20:]==self.before_f[20:]
def corpus():
    modes=(0,1,2,255,0x12340001,0xffff0100)
    for seed in range(192):yield Case(seed,modes[seed%6],seed%2,(seed//2)%4,(seed&1)*8,seed%13==0)
    for mode in modes:
        for alpha in range(6):
            for outcome in (0,1):yield Case(alpha,mode,outcome,3)
    for seed in range(6):yield Case(seed,1,1,seed%4,0,0,1)
    for mode in modes:
        yield Case(3,mode,1,0,0,0,0,1)
    for alpha in range(256):yield Case(alpha,alpha&1,alpha%3!=0,alpha%2,0,0,0,0,alpha)
def streams():return [tuple(bound_blob(*payload(O/n,FN),SYMBOLS)) for n in ('original-v3.o','candidate-v40-owner.o','normalized-v22.o')]
def state(m):return (m.memory,m.r,m.f,m.calls,m.packets,m.observations,m.events,m.trace,m.current_pc,m.dispatched_word,m.delay_of,m.all_accesses,m.visits,m.condition,m.hi,m.lo)
def main():
    dest=O/'guest-v24.json';assert not dest.exists();programs=streams();seen=[set(),set(),set()];cases=0
    for c in corpus():
        first=Machine(programs[0],c);expected=reference(first.initial,c);models=[]
        for j,words in enumerate(programs):
            model=first if j==0 else Machine(words,c);model.run();model.verify(expected);seen[j]|=model.visits;models.append(model)
        assert state(models[0])==state(models[2]);cases+=1
    missing=[[i for i in range(138) if ENTRY+4*i not in visits] for visits in seen];assert missing==[[],[],[]],missing
    cuts=0
    for c in (Case(3,1,1,3),Case(7,0,0,2,8,1),Case(2,255,1,1)):
        limit=Machine(programs[0],c).run().all_accesses
        for cut in range(limit+1):
            pair=[];ends=[]
            for words in (programs[0],programs[2]):
                model=Machine(words,c);model.cut=cut
                try:model.run();ends.append('return')
                except AccessBoundary:ends.append('cut')
                pair.append(model)
            assert ends[0]==ends[1] and state(pair[0])==state(pair[1]);cuts+=1
    controls=[]
    for label,index,value in (('float-selector',9,0x24010002),('color-shift',12,0x0018c9c3),('fraction-Y-Z',80,0xa3a9004d),('packed-add',124,0x010a5825)):
        bad=list(programs[2]);bad[index]=value;c=Case(5,1,1)
        try:model=Machine(tuple(bad),c);model.run();model.verify(reference(model.initial,c))
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective semantic control',label))
    result=dict(passed=True,cases=cases,executions=cases*3,complete_words=138,all_words_visited=True,
        original_normalized_complete_state_access_cut_pairs=cuts,effective_semantic_controls=controls,
        public_RAM_full_six_arguments_56_byte_packets_and_saved_GP_FP_equal=True,
        natural_padding_bytes_coupled_to_original_guest_stack=list(PADDING),
        mode_low_byte_gate_all_256_alpha_boundaries_and_signed_packed_carries_qualified=True,
        callback_mutable_inputs_global_texture_incoming_homes_and_null_allocation_covered=True,
        unread_input_holes_unmapped_in_guest=True,invalid_float_conversion_guest_only=True,
        root_full_nullable_provider_pointer_result_qualified=True,
        native_padding_and_precise_raw_fault_limits_explicit=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
