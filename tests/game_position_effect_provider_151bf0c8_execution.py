"""Independent two-packet byte contract, live inputs and escaped-descriptor havoc."""
from dataclasses import dataclass
import itertools,json,struct
from tools.experiments import game_position_effect_provider_151bf0c8_match as p
from tools.tests.game_position_effect_provider_151bf0c8_programs import streams
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=p.ENTRY;FIRST=0x15150f90;SECOND=0x15153634
POSITION,OTHER,MARK=0x30000,0x31000,0x50000
CONSTANT=0x800aa8e8
CONSTANTS=(0x3d80346e,0x3d6dfa44,0x41260419,0xbf8624de,0x3f7eb853,0x3f7141d9,0x3f824502,0xbbe56042,0xbbc49ba6,0x3f70f0fa)
FLOATS=(0,0x80000000,1,0x80000001,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc12345,0xffc23456,0x7f7fffff,0x00800000)
PADDING=({0x3d,0x42,0x43},{5,0x65,0x66,0x67})
U=lambda n:n&0xffffffff
@dataclass(frozen=True)
class Case:
    position:int=POSITION;effects:int=0;seed:int=0;phase:int=0;fcsr:int=0;outcome:int=0
def prepare():
    rom=p.R/'conker/conker.us.bin';assert p.sha(rom)==json.loads((p.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];blob=rom.read_bytes()
    assert struct.unpack_from('>10I',blob,0x24f3a8)==CONSTANTS
    for name,at,n in(('caller',0x151becb8,119),('first-provider',FIRST,155),('second-provider',SECOND,224)):
        off=at-0x15000000+0x2d4b0;data=blob[off:off+4*n];dst=p.O/('original-'+name+'.bin')
        if dst.exists():assert dst.read_bytes()==data
        else:dst.write_bytes(data)
def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.seed*13+165)&255 for i in range(-4096,768)}
    for at,n in((POSITION-16,48),(OTHER-16,48),(MARK,8),(CONSTANT,40)):
        m.update({at+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for j in range(3):put(m,POSITION+4*j,FLOATS[(c.seed+j)%12]);put(m,OTHER+4*j,FLOATS[(c.seed+j+5)%12])
    for j,v in enumerate(CONSTANTS):put(m,CONSTANT+4*j,v)
    return m
def public(m,c):
    h=STACK+c.phase;return{a:v for a,v in m.items()if not h-4096<=a<h+768}
def effect(m,c,ordinal,frame):
    put(m,MARK+4*ordinal,0x13579bdf if ordinal==0 else 0x2468ace0)
    if c.effects&1:
        for base in(POSITION,OTHER):
            for j in range(3):put(m,base+4*j,FLOATS[(c.seed+j+ordinal+4)%12])
        for j in range(10):put(m,CONSTANT+4*j,FLOATS[(c.seed+j+ordinal+3)%12])
    if c.effects&2:put(m,frame+200,OTHER)
    if c.effects&4:
        for i in range(68):m[frame+132+i]^=(0x55+ordinal)&255
    if c.effects&8:
        for i in range(4):put(m,frame+4*i,0xb5000000+i)
        for i in PADDING[1]:m[frame+24+i]^=0x77
def reference(initial,c,home=None):
    h=STACK+c.phase if home is None else home;f=h-200;m=dict(initial);put(m,h,c.position);calls=[];packets=[]
    point=f+132;put(m,point,24);put(m,point+4,10)
    # Sequential load/store copies also cover guest-only overlapping inputs.
    for j in range(3):put(m,point+8+4*j,read(m,c.position+4*j))
    values=[read(m,CONSTANT+4*j)for j in range(6)]
    for off,v in((0x14,values[0]),(0x18,values[1]),(0x24,0x41500000),(0x28,0x41500000),(0x2c,values[2]),(0x30,values[3]),(0x34,values[4]),(0x38,values[5])):put(m,point+off,v)
    for off,v in((0x1c,0),(0x1e,255),(0x20,-50),(0x22,60),(0x3e,65),(0x40,30)):put(m,point+off,v&65535,2)
    m[point+0x3c]=3;a=(point,1,255,1);calls.append((FIRST,a));packets.append(bytes(m[point+i]for i in range(68)));effect(m,c,0,f)
    emit=f+24;source=read(m,h)
    for off,v in((8,0x200005),(0xc,0),(0x14,0),(0x18,0),(0x2c,read(m,CONSTANT+24)),(0x30,0x432f0000),(0x34,0x43200000)):
        put(m,emit+off,v)
    for off,v in((0,20),(2,8),(6,0x5103),(0x10,40),(0x12,40),(0x26,50),(0x28,5),(0x2a,50)):put(m,emit+off,v,2)
    for off,v in((4,108),(0x1c,255),(0x1d,145),(0x1e,6),(0x1f,255),(0x20,255),(0x21,255),(0x22,0),(0x23,20),(0x24,200),(0x25,255)):m[emit+off]=v
    for j in range(3):put(m,emit+0x38+4*j,read(m,source+4*j))
    for off,v in((0x44,0),(0x46,-51),(0x48,255),(0x4a,80)):put(m,emit+off,v&65535,2)
    for off,v in((0x4c,0x40800000),(0x50,0x41500000),(0x54,read(m,CONSTANT+28)),(0x58,read(m,CONSTANT+32)),(0x5c,0x840e07),(0x68,read(m,CONSTANT+36))):put(m,emit+off,v)
    for off,v in((0x60,16),(0x61,255),(0x62,8),(0x63,6),(0x64,1)):m[emit+off]=v
    a=(emit,255,255,1);calls.append((SECOND,a));packets.append(bytes(m[emit+i]for i in range(108)));effect(m,c,1,f)
    return dict(public=public(m,c),calls=calls,packets=packets)
class Oracle(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None):
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,connected=connected,arguments=(c.position,)if arguments is None else arguments)
        self.c=c;self.fcsr=c.fcsr;self.condition=bool(c.fcsr&0x800000);self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:];self.packets=[];self.provider_home=STACK+c.phase
    def record_call(self,t):
        assert t in(FIRST,SECOND),hex(t);a=tuple(self.arguments(4));self.calls.append((t,a));self.events.append(('CALL',t,a));n=68 if t==FIRST else 108
        self.packets.append(bytes(self.memory[a[0]+i]for i in range(n)))
    def hook(self,t):
        c=self.c;ordinal=0 if t==FIRST else 1;effect(self.memory,c,ordinal,self.provider_home-200)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.r[2]=(0,1,0x80000000,0xffffffff)[c.outcome%4];self.f[:20]=[0x3f000000+j+ordinal*64 for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
def check(words,c):
    m=Oracle(words,c).run();want=reference(m.initial,c)
    assert public(m.memory,c)==want['public']and m.calls==want['calls']and m.packets==want['packets'],(c,'contract')
    assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]and m.fcsr==c.fcsr
    return m
def cases():
    for n,(seed,effects,phase,rm)in enumerate(itertools.product(range(12),range(16),(0,8),range(4))):yield Case(seed=seed,effects=effects,phase=phase,fcsr=rm|0x800000,outcome=n%4,position=POSITION if n&1 else OTHER)
    for alias in(-68+8,-68+4,-176+0x38,0,24):
        for effects,phase in itertools.product(range(16),(0,8)):yield Case(position=STACK+phase+alias,effects=effects,phase=phase,seed=effects%12)
    for effects in range(16):yield Case(position=CONSTANT,effects=effects)
def main():
    prepare();programs=streams();count=0;covered=set()
    for c in cases():
        a,b,n=[check(w,c)for w in programs]
        assert a.memory==b.memory==n.memory and a.r==b.r==n.r and a.f==b.f==n.f and a.calls==b.calls==n.calls and a.trace==b.trace==n.trace
        covered|={v for v in a.visits if ENTRY<=v<ENTRY+632};count+=1
    assert len(covered)==158
    row=dict(cases=count,executions=3*count,all158_leaf_words_reached=True,raw_direct_literal_identity=True,descriptor_sizes=[68,108],retained_arbitrary_bytes=[3,4],whole_private_public_memory_registers_calls_and_ordered_accesses_equal=True,position_and_constants_live_after_first_provider=True,incoming_pointer_home_mutation_and_escaped_first_descriptor_havoc=True,guest_private_overlap_aliases=True,opaque_void_provider_results_ignored=True,opaque_providers_not_complete_implementations=True,portable_FP_exception_hardware_timing_or_gameplay_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'execution-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
