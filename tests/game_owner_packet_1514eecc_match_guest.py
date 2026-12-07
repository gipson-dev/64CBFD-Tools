"""Independent full packet model with literal41/53/28-word providers and copies."""
from tools.experiments.game_owner_packet_1514eecc_match import *
from dataclasses import dataclass
import itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=0x1514eecc;CREATE=0x15160a58;ATTACH=0x1514ec1c;ALLOC=0x15189ff0;FACTORY=0x151407d0;FORWARD=0x1513d524;BASE=0x1513d2f0;COPY=0x10022ec0
OWNER=0x30000;ALTERNATE=0x40000;LAST=0x45000;CREATED=0x50000;OUTPUT=0x60000;MARK=0x70000;COUNTER=0x800dc9f0
VECTORS=(0x800a5934,0x800a5940,0x800a594c);GLOBALS=(0x800a5e48,0x800a5e4c,0x800a5e50,0x800a5e54)
PATTERNS=(0,0x80000000,1,0x007fffff,0x00800000,0x3f800000,0xbf800000,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc01234,0x7f801234,0xffffffff)
U=lambda v:v&0xffffffff
data=lambda m,p,n:bytes(m[p+i]for i in range(n))
@dataclass(frozen=True)
class Case:
    identity:int=255;created:int=CREATED;success:int=1;mutation:int=0;home_mutation:int=0;seed:int=0;phase:int=0
def fixture(c):
    home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-1024,256)}
    for base,size in((OWNER,1024),(ALTERNATE,1024),(LAST,1024),(CREATED,512),(OUTPUT,512),(MARK,12)):
        m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(size)})
    for base,identity in((OWNER,c.identity),(ALTERNATE,c.identity^0x55),(LAST,c.identity^0xaa)):m[base+59]=identity&255
    for j,base in enumerate(VECTORS):
        for i in range(3):put(m,base+4*i,PATTERNS[(c.seed+j*3+i)%len(PATTERNS)])
    for i,base in enumerate(GLOBALS):put(m,base,PATTERNS[(c.seed+i*3)%len(PATTERNS)])
    put(m,COUNTER,U(c.seed*0x10203));return m
def addresses(c):
    home=STACK+c.phase;return home-92,home-184,home-216
def records(m,c):
    d,s,r=addresses(c);return data(m,d,88),data(m,s,92),data(m,r,32)
def public(m,c):
    home=STACK+c.phase;return{a:v for a,v in m.items()if not home-1024<=a<home or home-216<=a<home-4}
def mutate(m,c,stage):
    home=STACK+c.phase;put(m,MARK+4*stage,read(m,MARK+4*stage)+1)
    if c.mutation&(1<<stage):
        for base in(OWNER,ALTERNATE,LAST):m[base+59]^=0x55+stage
        for i,base in enumerate(GLOBALS):put(m,base,read(m,base)^U(0x01234567+stage*0x11111111+i))
        for j,base in enumerate(VECTORS):
            for i in range(3):put(m,base+4*i,read(m,base+4*i)^U(0x089abcde+stage*0x1111+j*7+i))
        if stage==2:
            d,_,_=addresses(c)
            for i in range(88):m[d+i]=(i*17+c.seed*13+91)&255
    if stage<2 and c.home_mutation&(1<<stage):put(m,home,ALTERNATE if stage==0 else LAST)
def initialize(m,c):
    home=STACK+c.phase;d,s,r=addresses(c);owner=read(m,home)
    for off,value,n in((0,105,1),(1,3,1),(2,0x4403,2),(4,300,2),(8,0,4),(12,0,4),(16,255,1),(17,0,1),(18,0,1),(19,255,1),(20,0x42c80000,4),(24,0x42c80000,4),(64,0x04ed200a,4),(68,255,1),(69,255,1),(70,0,1),(71,6,1),(72,0,4),(76,255,1),(80,0,4),(84,1,2),(86,255,2)):put(m,d+off,value,n)
    for i in range(6):put(m,d+28+4*i,0)
    for i in range(3):put(m,d+52+4*i,0x3f800000)
    for i,v in enumerate((0x42be0000,0x42be0000,0x42820000,0x42820000,read(m,GLOBALS[0]),read(m,GLOBALS[0]),read(m,GLOBALS[1]),read(m,GLOBALS[2]),read(m,GLOBALS[3]))):put(m,s+4*i,v)
    put(m,s+72,0x3f800000)
    for i in range(4):put(m,s+84+i,0,1)
    for j,base in enumerate(VECTORS[1:]):
        for i in range(12):m[r+12*j+i]=m[base+i]
    put(m,r+24,owner);put(m,r+28,1,1);put(m,r+29,m[owner+59],1);put(m,r+30,3,1)
def reference(initial,c):
    m=dict(initial);home=STACK+c.phase;calls=[];snaps=[];copies=[];d,s,r=addresses(c);put(m,home,OWNER)
    calls.append((CREATE,(OWNER,1,VECTORS[0],2,300,2,255,0,0,255,0,3,0,0,255,1)));snaps.append(('create-vector',data(m,VECTORS[0],12),m[OWNER+59]));mutate(m,c,0)
    calls.append((ATTACH,(U(c.created),read(m,home),25)));mutate(m,c,1);initialize(m,c)
    calls.append((ALLOC,(d,s,r,2,0,0,0)));snaps.append(('packet',records(m,c)));m[s+88]=11
    calls.append((FACTORY,(s,128,d,2,0,0,0,0xffffffff,255,1)));snaps.append(('factory',records(m,c)))
    m[d+1]=3;put(m,d+64,read(m,d+64)|0x40400000)
    calls.append((FORWARD,(d,2,0,0,1,0,128,255,1)))
    calls.append((BASE,(d,0x800a4aa0,2,0,0,1,0,0,0,128,255,1)));snaps.append(('base-descriptor',data(m,d,88)));mutate(m,c,2)
    if c.success:
        for i,v in enumerate(data(m,d,88)):m[OUTPUT+24+i]=v
        for dst,src,n in((OUTPUT+272,s,128),(OUTPUT+368,r,32)):
            calls.append((COPY,(dst,src,n)));copies.append((dst,data(m,src,n)))
            for i,v in enumerate(data(m,src,n)):m[dst+i]=v
            if n==128:put(m,OUTPUT+340,0);m[OUTPUT+361]=255;put(m,COUNTER,U(read(m,COUNTER)+1))
    return m,calls,snaps,copies
def connected():
    q=json.loads((O/'providers-v25.json').read_bytes());code={}
    for name in('func_15189FF0','func_151407D0','func_1513D524','memcpy'):
        row=q['providers'][name];addr,n=int(row['entry'],0),row['words'];code.update(zip(range(addr,addr+4*n,4),struct.unpack('>'+str(n)+'I',(O/'providers-v25'/(name+'.bin')).read_bytes())))
    return code
class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.snapshots=[];self.copies=[]
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=(OWNER,),connected=connected())
        self.initial=dict(self.memory);self.before=self.r[:];self.before_f=self.f[:]
    def record_call(self,t):
        sizes={CREATE:16,ATTACH:3,ALLOC:7,FACTORY:10,FORWARD:9,BASE:12,COPY:3};assert t in sizes,hex(t);a=tuple(map(U,self.arguments(sizes[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));d,s,r=addresses(self.c)
        if t==CREATE:self.snapshots.append(('create-vector',data(self.memory,a[2],12),self.memory[a[0]+59]))
        elif t==ALLOC:self.snapshots.append(('packet',records(self.memory,self.c)))
        elif t==FACTORY:self.snapshots.append(('factory',records(self.memory,self.c)))
        elif t==BASE:self.snapshots.append(('base-descriptor',data(self.memory,d,88)))
        elif t==COPY:self.copies.append((a[0],data(self.memory,a[1],a[2])))
    def hook(self,t):
        assert t in(CREATE,ATTACH,BASE),hex(t);stage={CREATE:0,ATTACH:1,BASE:2}[t];mutate(self.memory,self.c,stage)
        value=U(self.c.created)if t==CREATE else 0xaabbccdd if t==ATTACH else OUTPUT if self.c.success else 0
        if t==BASE and value:
            d,_,_=addresses(self.c)
            for i,v in enumerate(data(self.memory,d,88)):self.memory[value+24+i]=v
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True;self.r[2]=value
    def verify(self,wanted):
        m,calls,snaps,copies=wanted
        assert public(self.memory,self.c)==public(m,self.c),('public',self.c)
        assert self.calls==calls,('calls',self.c,self.calls,calls);assert self.snapshots==snaps,('snapshots',self.c)
        assert self.copies==copies,('copies',self.c)
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]and self.f[20:]==self.before_f[20:]
        return self
def streams():
    original=struct.unpack('>145I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'selected-v24-owner.o',FN),SYMBOLS));normal=tuple(bound_blob(*payload(O/'selected-v24-generated.o',FN),SYMBOLS));assert original==normal;return original,raw,normal
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.snapshots,m.copies,m.trace)
def corpus():
    for i,(identity,created,success,mutation)in enumerate(itertools.product((0,1,127,128,254,255),(0,CREATED,0x80000000,0xffffffff),(0,1),range(8))):
        yield Case(identity=identity,created=created,success=success,mutation=mutation,seed=i%14,phase=8*(i%2))
    for i,(home,mutation,success)in enumerate(itertools.product((1,2,3),(0,3,7),(0,1))):yield Case(home_mutation=home,mutation=mutation,success=success,seed=i,phase=8*(i%2))
    for identity in range(256):yield Case(identity=identity,seed=identity,mutation=identity%8,success=identity%2)
def main():
    p=O/'guest-v27.json';assert not p.exists()and json.loads((O/'selection-v24.json').read_bytes())['passed'];programs=streams();count=0;seen=set();providers={a:set()for a in(ALLOC,FACTORY,FORWARD,COPY)}
    for c in corpus():
        models=[]
        for words in programs:
            m=Machine(words,c);m.run().verify(reference(m.initial,c));models.append(m)
        assert state(models[0])==state(models[2]);count+=1;seen|={a for a in models[0].visits if ENTRY<=a<ENTRY+580}
        for addr,n in((ALLOC,41),(FACTORY,53),(FORWARD,28),(COPY,11)):providers[addr]|={a for a in models[0].visits if addr<=a<addr+4*n}
        if count%250==0:print(json.dumps(dict(cases=count)),flush=True)
    assert len(seen)==145 and sorted(map(len,providers.values()))==[11,28,41,53]
    q=dict(passed=True,cases=count,executions=count*3,all145_root_words_visited=True,literal_provider_words_visited={hex(a):len(v)for a,v in providers.items()},original_normalized_complete_states_equal=True,
           raw_public_calls_full212_escaped_record_bytes_and_copies_equal=True,all_uninitialized_root_record_gap_bytes_observed=True,
           actual128_byte_source_copy_and32_byte_overwrite_in_order=True,actual_source_subtype_and_descriptor_flags_and_output_counter_checked=True,
           full_owner_identity_byte_sweep=True,all_float_payloads_are_bit_transfers_including_nonfinite=True,
           initial_constructor_attach_and_base_engine_are_explicit_typed_opaque_contracts=True,unpassed_home_mutations_guest_only=True,
           physical_raw_SP_saved_RA_and_fault_state_identity_not_claimed=True,source_installed=False,matching_credit=0)
    p.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
