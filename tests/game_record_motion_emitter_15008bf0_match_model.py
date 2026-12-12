"""Independent descriptor contract and original/raw/padded direct guest execution."""
from tools.experiments.game_record_motion_emitter_15008bf0_match import *
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,math,random
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY,PARENT,OFFSET,PROVIDER=0x15008BF0,0x1501396C,0x15143874,0x15189900
OWNER,OUTPUT,MARK,COEFFICIENT=0x120000,0x130000,0x140000,0x80095B40
REGIONS=((OWNER-16,92),(OUTPUT-16,112),(MARK,32),(COEFFICIENT-8,40))
SAVED=(*range(16,24),28,29,30,31)
U=lambda n:n&0xFFFFFFFF
S16=lambda n:((n&65535)^32768)-32768
F=lambda n:floating(n)
FOP=lambda op,a,b:bits(op(F(a),F(b)))
OFFSETS=tuple((bits(a),bits(b)) for a,b in ((0.,0.),(-0.,-0.),(7.25,-3.5),(-500.,1000.),(1e6,-1e6),(-32768.,32767.)))+((1,0x80000001),(0x80000000,1))
ANGLES=tuple(bits(v) for v in (0.,-0.,1.,-1.,89.99999,90.,360.,-360.,46080.,-46080.,3e9,-3e9))
CONSTANTS=struct.unpack('>6I',(O/'original-constants.bin').read_bytes())

@dataclass(frozen=True)
class Case:
    seed:int=0
    x:int=-32768
    y:int=32767
    z:int=-1
    radius:int=1
    first:int=0
    second:int=0
    flags:int=0
    enabled:int=1
    offsetX:int=0
    offsetZ:int=0
    mode:int=0
    phase:int=0

def cases():
    for index,(angle,radius,mode,phase) in enumerate(itertools.product(ANGLES,(-32768,-1,0,1,255,32767),range(4),(0,8))):
        ox,oz=OFFSETS[index%len(OFFSETS)]
        yield Case(seed=index,x=(-32768,-1,0,1,32767)[index%5],y=(32767,1,0,-1,-32768)[index%5],z=S16(index*197),radius=radius,first=angle,second=ANGLES[(index+5)%len(ANGLES)],flags=index&255,enabled=(index*37)&255,offsetX=ox,offsetZ=oz,mode=mode,phase=phase)
    rng=random.Random(0x15008BF0)
    for seed in range(256):
        x,y,z,radius=[rng.randrange(-32768,32768) for _ in range(4)]
        first,second=[bits(rng.uniform(-3e6,3e6)) for _ in range(2)];ox,oz=OFFSETS[seed%len(OFFSETS)]
        for mode,phase in itertools.product(range(4),(0,8)):
            yield Case(seed=seed+1000,x=x,y=y,z=z,radius=radius,first=first,second=second,flags=seed,enabled=(seed*37)&255,offsetX=ox,offsetZ=oz,mode=mode,phase=phase)

def fixture(c,selector=22):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-768,512)}
    for p,n in REGIONS:m.update({p+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for offset,value in ((0,c.x),(2,c.y),(4,c.z),(6,c.radius)):put(m,OWNER+offset,value&65535,2)
    put(m,OWNER+0x0C,c.first);put(m,OWNER+0x10,c.second)
    m[OWNER+0x16]=c.flags;m[OWNER+0x17]=selector;m[OWNER+0x1B]=c.enabled
    for i,w in enumerate(CONSTANTS):put(m,COEFFICIENT+4*i,w)
    table=(O/'original-table-v9.bin').read_bytes();m.update({0x80082ECC+i:v for i,v in enumerate(table)})
    return m

def wire(m):return b''.join(bytes(m[p+i] for i in range(n)) for p,n in REGIONS)

def mutation(m,c):
    if c.mode&1:
        for off in (0,2,4,6):put(m,OWNER+off,read(m,OWNER+off,2)^0x55AA,2)
        m[OWNER+0x16]^=0x55;m[OWNER+0x1B]^=0x80
    if c.mode&2:
        for i in range(6):put(m,COEFFICIENT+4*i,bits(-1.-i))
        put(m,OWNER+0x0C,bits(-2.25));put(m,OWNER+0x10,bits(3.75))
    put(m,MARK,0x13572468)

def reference(initial,c,home=None,parent=False,selector=22):
    m=dict(initial);home=STACK+c.phase if home is None else home
    if parent and selector!=22:return m,[],None,[]
    m[OWNER+0x16]|=4
    scale,c0,c1,p20,p3c,p40=[read(m,COEFFICIENT+4*i) for i in range(6)]
    first_product=FOP(lambda a,b:a*b,read(m,OWNER+0x10),scale)
    second_product=FOP(lambda a,b:a*b,read(m,OWNER+0x0C),scale)
    first=S16(math.trunc(F(first_product)))
    second=S16(math.trunc(F(FOP(lambda a,b:a-b,second_product,bits(64.)))))
    radius=bits(float(S16(read(m,OWNER+6,2))))
    amount=FOP(lambda a,b:a*b,FOP(lambda a,b:a*b,radius,c0),c1)
    calls=[(OFFSET,(U(S16(first-64)),radius,home-88,home-84))];wires=[wire(m)]
    mutation(m,c)
    packet=bytearray(80)
    for off,v in ((0,first),(2,20),(4,second),(6,8),(56,100),(58,100),(68,40),(70,20)):struct.pack_into('>H',packet,off,v&65535)
    x=bits(float(S16(read(m,OWNER,2))));y=bits(float(S16(read(m,OWNER+2,2))));z=bits(float(S16(read(m,OWNER+4,2))))
    fields={8:FOP(lambda a,b:a-b,x,c.offsetX),12:y,16:FOP(lambda a,b:a-b,z,c.offsetZ),20:FOP(lambda a,b:a+b,c.offsetX,c.offsetX),24:0,28:FOP(lambda a,b:a+b,c.offsetZ,c.offsetZ),32:p20,36:bits(7.5),40:amount,44:0,48:bits(7.),52:bits(6.),60:p3c,64:p40,72:4,76:2}
    for off,v in fields.items():struct.pack_into('>I',packet,off,v)
    calls.append((PROVIDER,(home-80,m[OWNER+0x1B])));wires.append(wire(m))
    for i,v in enumerate(packet):m[OUTPUT+i]=v
    put(m,MARK,0x24681357)
    return m,calls,bytes(packet),wires

@lru_cache(None)
def roots():
    original=struct.unpack('>117I',(O/'original-target.bin').read_bytes())
    raw=tuple(bound_blob(*payload(O/'candidate-v26-owner.o',FN),SYMBOLS))
    fitted=tuple(bound_blob(*payload(O/'selected-v31-generic.o',FN),SYMBOLS))
    assert len(raw)==116 and fitted==original
    return original,raw,fitted

class Machine(FactoryOracle):
    def __init__(self,words,memory,c,entry=ENTRY,connected=None):
        super().__init__(words,memory,c,entry=entry,s={},arguments=(OWNER,),connected=connected)
        self.root_home=STACK+c.phase;self.observations=[];self.call_wires=[];self.root_entries=[];self.root_exits=[]
    def record_call(self,target):
        assert target in (ENTRY,OFFSET,PROVIDER),hex(target)
        count=1 if target==ENTRY else 4 if target==OFFSET else 2
        args=tuple(map(U,self.arguments(count)));self.calls.append((target,args));self.events.append(('CALL',target,args))
        if target==ENTRY:self.root_home=self.r[29]
        else:self.call_wires.append(wire(self.memory))
    def hook(self,target):
        args=self.calls[-1][1]
        if target==OFFSET:
            assert args[2:]==(self.root_home-88,self.root_home-84),args
            self.put(args[2],self.case.offsetX,4);self.put(args[3],self.case.offsetZ,4);mutation(self.memory,self.case)
        else:
            assert target==PROVIDER and args[0]==self.root_home-80,(target,args)
            packet=bytes(self.memory[args[0]+i] for i in range(80));self.observations.append(packet)
            for i,v in enumerate(packet):self.memory[OUTPUT+i]=v
            put(self.memory,MARK,0x24681357)
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=0xDEADBEEF

def main():
    dest=O/'guest-v32.json';assert not dest.exists();count=0;visits=[set(),set(),set()]
    for c in cases():
        initial=fixture(c);expected,calls,packet,call_wires=reference(initial,c);states=[]
        for i,words in enumerate(roots()):
            m=Machine(words,initial,c).run();assert wire(m.memory)==wire(expected),(i,c,'public wire')
            assert m.calls==calls and m.call_wires==call_wires and m.observations==[packet],(i,c,'calls/packet')
            assert m.r[2]==1 and m.r[29]==STACK+c.phase
            assert all(m.r[j]==m.before[j] for j in SAVED)
            visits[i]|={a for a in m.visits if ENTRY<=a<ENTRY+468}
            states.append((wire(m.memory),m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.call_wires))
        assert states[0]==states[1]==states[2],(c,'complete exit state');count+=1
    assert [len(v) for v in visits]==[117,116,117]
    row=dict(passed=True,cases=count,executions=3*count,raw_reachable_words=116,original_and_padded_reachable_words=117,full_public_wire_bytes=sum(n for p,n in REGIONS),all_80_descriptor_bytes_checked=True,callback_arguments_private_addresses_and_all_exit_GPR_FPR_HILO_equal=True,all_flags_and_enabled_byte_values_covered=True,service_mutation_modes=4,SP_phases=[0,8],contract_services_only=True,private_RAM_and_access_order_differences_not_credited=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
