"""Independent descriptor/ABI contract with original factory/matrix wrappers."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_actor_hit_provider_151beee0_match as p
from tools.tests.game_actor_hit_provider_151beee0_programs import streams
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read

ENTRY=p.ENTRY;FACTORY=0x15132a4c;ALLOC=0x1513264c;MATRIX=0x15133760;BUILD=0x15142838
POSITION,OUTPUT,MARK=0x30000,0x50000,0x70000
KINDS,SHAPE,SCENE=0x8008fbc0,0x800aa8e4,0x800be9f0
U=lambda v:v&0xffffffff
PADDING=set(range(0x59,0x5c))|{0x69,0x6b,0x71}|set(range(0x76,0x7c))
FLOATS=(0,0x80000000,1,0x80000001,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc12345,0xffc23456,0x7f7fffff,0x00800000)

@dataclass(frozen=True)
class Case:
    value:int=0x3f123456;position:int=POSITION;resource:int=0x80000001;priority:int=0xabcd00e1
    mode:int=0;flag:int=0;field60:int=0xdeadbeef;slot:int=0xabcd00f3;context:int=0x81234567
    scene:int=7;outcome:int=1;effects:int=0;connected:bool=False;phase:int=0;seed:int=0;fcsr:int=0

def args(c):return tuple(map(U,(0xabcdef01,c.position,c.resource,c.priority,c.mode,c.flag,c.field60,c.slot,c.context)))

def prepare():
    rom=p.R/'conker/conker.us.bin';assert p.sha(rom)==json.loads((p.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];data=rom.read_bytes()
    for name,at,n in(('factory-wrapper',FACTORY,15),('matrix-wrapper',MATRIX,24),('caller-scan',0x151becb8,119),('caller-direct',0x151be850,180)):
        at=at-0x15000000+0x2d4b0;blob=data[at:at+4*n];dst=p.O/('original-'+name+'.bin')
        if dst.exists():assert dst.read_bytes()==blob
        else:dst.write_bytes(blob)
    assert data[0x234680:0x234683]==bytes((4,2,3))and data[0x24f3a4:0x24f3a8]==bytes.fromhex('3f6c49bb')

@lru_cache(None)
def helper(name,n):return tuple(struct.unpack('>'+str(n)+'I',(p.O/('original-'+name+'.bin')).read_bytes()))

def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.seed*13+165)&255 for i in range(-4096,768)}
    for at,n in((POSITION-16,48),(OUTPUT-16,0x1c0),(MARK,4),(KINDS,4),(SHAPE,4),(SCENE,4)):
        m.update({at+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for j in range(3):put(m,POSITION+4*j,FLOATS[(c.seed+j)%len(FLOATS)])
    m[KINDS],m[KINDS+1],m[KINDS+2],m[KINDS+3]=4,2,3,0xa7
    put(m,SHAPE,0x3f6c49bb);put(m,SCENE,U(c.scene))
    return m

def public(m,c):
    h=STACK+c.phase;return{a:v for a,v in m.items()if not h-4096<=a<h+768}

def packet(initial,c,home=None):
    h=STACK+c.phase if home is None else home;base=h-200+68
    out={i:initial[base+i]for i in range(124)}
    for at,v in((0,0x3f800000),(4,0x3f800000),(8,read(initial,SHAPE)),(12,read(initial,SHAPE)),(16,0),(20,c.value),(24,0),(28,0x3f800000),(32,0x3f800000),(36,0x3f800000),*[(40+4*j,read(initial,c.position+4*j))for j in range(3)],*[(off,0)for off in range(0x34,0x50,4)],(0x50,0xc1d00|(0x4000 if c.flag&255 else 0)),(0x5c,c.field60),(0x6c,0)):
        put(out,at,U(v))
    for at,v in((0x54,300),(0x56,38),(0x72,1),(0x74,255)):put(out,at,v,2)
    for at,v in((0x58,initial[KINDS+(c.mode&255)]),(0x60,255),(0x61,24 if U(c.scene)==7 else 0),*[(i,0)for i in range(0x62,0x68)],(0x68,2),(0x6a,0),(0x70,0)):out[at]=v
    return bytes(out[i]for i in range(124))

def factory_effect(m,c,blob):
    put(m,MARK,0x13579bdf)
    if c.outcome:
        for i,b in enumerate(blob):m[OUTPUT+16+i]=b
    if c.effects&1:
        for j in range(3):put(m,POSITION+4*j,FLOATS[(c.seed+j+4)%len(FLOATS)])
        m[KINDS]^=0x91;put(m,SHAPE,0x7fcabcdef&0xffffffff);put(m,SCENE,9)

def matrix_values(m):return tuple(read(m,OUTPUT+off)for off in(0x18,0x1c,0x20,0x24,0x28,0x38,0x3c,0x40))

def matrix_effect(m,c,matrix,ordinal):
    for i in range(64):m[matrix+i]=(i*13+ordinal*37+c.seed)&255
    if c.effects&2:
        for j,off in enumerate((0x18,0x1c,0x20,0x24,0x28,0x38,0x3c,0x40)):put(m,OUTPUT+off,FLOATS[(j+ordinal+c.seed)%len(FLOATS)])

def reference(initial,c,home=None):
    m=dict(initial);h=STACK+c.phase if home is None else home;calls=[];packets=[]
    if c.mode&255>=3:return dict(public=public(m,c),calls=calls,packets=packets,result=0)
    blob=packet(initial,c,h);desc=h-200+68
    a=(desc,U(c.resource),c.priority&255,0,c.slot&255,U(c.context));calls.append((FACTORY,a));packets.append(blob)
    if c.connected:calls.append((ALLOC,(desc,U(c.resource),c.priority&255,0,0,c.slot&255,U(c.context))))
    factory_effect(m,c,blob)
    if c.outcome:
        for j in range(2):
            matrix=OUTPUT+0x90+j*64;calls.append((MATRIX,(matrix,OUTPUT)))
            if c.connected:calls.append((BUILD,(matrix,*matrix_values(m))))
            matrix_effect(m,c,matrix,j)
    return dict(public=public(m,c),calls=calls,packets=packets,result=OUTPUT if c.outcome else 0)

class Oracle(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None):
        code={}if connected is None else dict(connected)
        if c.connected:
            for name,at,n in(('factory-wrapper',FACTORY,15),('matrix-wrapper',MATRIX,24)):code.update(zip(range(at,at+4*n,4),helper(name,n)))
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,connected=code,arguments=args(c)if arguments is None else arguments)
        self.c=c;self.fcsr=c.fcsr;self.condition=bool(c.fcsr&0x800000);self.f[12]=c.value
        self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:];self.packets=[];self.matrix_ordinal=0
    def execute(self,w):
        op=w>>26
        if op not in(34,38,42,46):return super().execute(w)
        prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
        try:
            rs,rt=w>>21&31,w>>16&31;off=((w&65535)^32768)-32768;at=U(self.r[rs]+off);base=at&~3;lane=at&3
            if op==34:
                n=4-lane;v=self.get(at,n);self.r[rt]=U(v<<(8*lane))|(self.r[rt]&((1<<(8*lane))-1))
            elif op==38:
                n=lane+1;v=self.get(base,n);self.r[rt]=(self.r[rt]&U(~((1<<(8*n))-1)))|v
            elif op==42:self.put(at,self.r[rt]>>(8*lane),4-lane)
            else:self.put(base,self.r[rt]&((1<<(8*(lane+1)))-1),lane+1)
            self.r[0]=0
        finally:self.own_instruction=prior
    def record_call(self,t):
        assert t in(FACTORY,ALLOC,MATRIX,BUILD),hex(t);a=tuple(map(U,self.arguments({FACTORY:6,ALLOC:7,MATRIX:2,BUILD:9}[t])))
        self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==FACTORY:self.packets.append(bytes(self.memory[a[0]+i]for i in range(124)))
    def hook(self,t):
        c=self.c;a=self.calls[-1][1]
        if t in(FACTORY,ALLOC):
            blob=bytes(self.memory[a[0]+i]for i in range(124));factory_effect(self.memory,c,blob);value=OUTPUT if c.outcome else 0
        else:
            matrix_effect(self.memory,c,a[0],self.matrix_ordinal);self.matrix_ordinal+=1;value=0 if self.matrix_ordinal==1 else 0xdeadbeef
        if c.effects&4:
            for i in range(9):put(self.memory,self.target_home+4*i,0xcdcd0000+i)
            # The escaped descriptor remains a live allocation. Havoc its
            # otherwise-unused retained bytes, including its final four.
            for off in PADDING:self.memory[self.target_home-200+68+off]^=0xa5
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.r[2]=U(value);self.f[:20]=[0x3f000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011

def check(words,c):
    m=Oracle(words,c).run();want=reference(m.initial,c)
    assert public(m.memory,c)==want['public'],(c,'public')
    assert m.calls==want['calls']and m.packets==want['packets']and m.r[2]==want['result'],(c,'ABI/packet/result',m.calls,want['calls'])
    assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]and m.fcsr==c.fcsr
    return m

def cases():
    for n,(mode,flag,scene,outcome,connected,effects)in enumerate(itertools.product(range(3),(0,1,255),(0,7,-1),(0,1),(False,True),(0,7))):
        yield Case(mode=mode|0xabcd0000,flag=flag|0xabcd0000,scene=scene,outcome=outcome,connected=connected,effects=effects,value=FLOATS[n%12],seed=n%12,phase=8*(n&1),fcsr=(n%4)|0x800000,context=U(0x80000000+n),resource=U(0x80000000-n),priority=0xaabb0000|(n&255),slot=0xaabb0000|((n*17)&255))
    for byte in range(256):
        yield Case(mode=byte,position=0 if byte>=3 else POSITION,seed=byte%12)
        yield Case(flag=byte,priority=byte,slot=byte,mode=byte%3,seed=byte%12,connected=bool(byte&1),effects=3)

def main():
    prepare();programs=streams();count=0;covered=set();helpers={FACTORY:set(),MATRIX:set()}
    for c in cases():
        a,b,n=[check(w,c)for w in programs]
        assert a.memory==b.memory==n.memory and a.r==b.r==n.r and a.f==b.f==n.f
        assert a.trace==n.trace and a.calls==b.calls==n.calls
        covered|={v for v in a.visits if ENTRY<=v<ENTRY+488}
        for at,size in((FACTORY,60),(MATRIX,96)):helpers[at]|={v for v in a.visits if at<=v<at+size}
        count+=1
    assert len(covered)==122 and len(helpers[FACTORY])==15 and len(helpers[MATRIX])==24
    report=dict(cases=count,executions=3*count,all122_leaf_words_reached=True,connected_original_wrapper_words=[15,24],nine_mixed_F12_pointer_word_byte_argument_lanes=True,all256_mode_flag_priority_slot_bytes=True,invalid_modes_allow_NULL_position_after_three_byte_snapshot=True,descriptor_bytes=124,retained_arbitrary_descriptor_bytes=len(PADDING),complete_raw_final_physical_memory_registers_calls_return_equal=True,normalized_literal_access_parity=True,live_second_matrix_inputs=True,volatile_result_and_incoming_homes_havoc=True,opaque_allocator_and_matrix_builder_contract_stubs=True,portable_FP_exception_or_hardware_acceptance_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'execution-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)

if __name__=='__main__':main()
