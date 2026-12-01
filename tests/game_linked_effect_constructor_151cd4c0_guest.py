from tools.experiments import game_linked_effect_constructor_151cd4c0_packet as target_packet
"""Private guest/model screen; factory and SDK copy are original instructions.

The lower allocator and sixteen-byte bzero are explicit providers. Inputs are
mapped outside private frames and incoming homes. This is not a fault proof.
"""
from pathlib import Path
from dataclasses import dataclass
import hashlib,itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.test_game_actor_triangle_transform_match import TriangleOracle
from tools.tests.test_game_table_range_loader import STACK
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows
ENTRY=0x151CD4C0;FACTORY=0x15147A80;LOWER=0x15167A68;COPY=0x10022EC0;ZERO=0x100226F0
SOURCE=0x21000;OBJECT=0x24000
u32=lambda n:n&0xFFFFFFFF
def put(m,p,v,n=4):m.update({p+i:b for i,b in enumerate((v&((1<<(8*n))-1)).to_bytes(n,'big'))})
def get(m,p,n=4):return int.from_bytes(bytes(m[p+i]for i in range(n)),'big')
def at(m,p,n):return bytes(m[p+i]for i in range(n))
def public(m):return{p:v for p,v in m.items()if not STACK-0x500<=p<STACK+0x100}
def fbits(v):return struct.unpack('>I',struct.pack('>f',v))[0]
def signed16(v):return((v&65535)^32768)-32768
@dataclass(frozen=True)
class Case:
    values:tuple=(1,-2,3,8,4)
    args:tuple=(0xA50000FF,0x87654321,0xFACA0080,0xFFFFFFFF)
    success:int=1
    phase:int=0
    pattern:int=0
    alias:int=0
    mutation:int=0
def arguments(c):return(OBJECT+0xA0 if c.alias else SOURCE,*map(u32,c.args))
def fixture(c):
    m={STACK+c.phase+i:(i*31+71+c.pattern*37)&255 for i in range(-0x500,0x100)}
    for base,n in((SOURCE-16,64),(OBJECT-16,0x520)):
        m.update({base+i:(i*17+93+c.pattern*29)&255 for i in range(n)})
    a=arguments(c)
    for i,v in enumerate(c.values):put(m,a[0]+i*2,v,2)
    for i,v in enumerate((0x3F000000,0x3F800000,0x3DCCCCCD)):put(m,0x800AAFB4+i*4,v)
    return m
def reference(c):
    m=fixture(c);a=arguments(c);sp=STACK+c.phase
    desc=bytearray(at(m,sp-32,28));data=bytearray(at(m,sp-112,80))
    def setv(buf,off,v,n=4):buf[off:off+n]=(v&((1<<(n*8))-1)).to_bytes(n,'big')
    x,y,z,w,h=map(signed16,c.values)
    for off,val in((0,fbits(x)),(4,fbits(y+h)),(8,fbits(z))):setv(desc,off,val)
    setv(desc,12,300,2);setv(desc,14,52,2);setv(desc,16,11);desc[20:22]=bytes((7,35));setv(desc,24,0)
    fields={0:fbits(w*.125),4:fbits(w*.125),8:0,12:0,16:0x3F000000,20:0x3F800000,24:fbits(x),28:fbits(z),32:0,36:fbits(w*.875),40:fbits(w*.0625),44:0,48:0x3DCCCCCD,52:fbits(w*.875),56:0xC6800000,60:0xC6800000,64:0,68:fbits(y),72:a[2]}
    for off,v in fields.items():setv(data,off,v)
    data[76]=a[1]&255
    return bytes(desc),bytes(data),(0x22,a[4],1220,1,a[3]&255,1)
def load(label):
    rom=(R/'conker/conker.us.bin').read_bytes();pins=json.loads((O/'baseline/fingerprints.json').read_bytes())['inputs']
    assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    elf=(O/'baseline/conker/build/conker.us.elf').read_bytes();symbols={n:row[1]for _,n,row,_ in symbol_rows(elf)if n}
    blob,refs=payload(O/(label+'-owner.o'),'func_151CD4C0');raw=tuple(bound_blob(blob,refs,symbols))
    original=struct.unpack('>109I',(O/'original-function.bin').read_bytes());helpers={}
    for name,entry,offset,n in(('factory',FACTORY,0x174F30,115),('copy',COPY,0x22EC0,11)):
        data=rom[offset:offset+n*4];helpers.update(zip(range(entry,entry+n*4,4),struct.unpack('>'+str(n)+'I',data)))
        (O/('replay-original-'+name+'.bin')).write_bytes(data)
    return original,raw,helpers
class Oracle(TriangleOracle):
    def __init__(self,words,c,helpers):
        self.case=c;self.observed=[];self.argcalls=[];self.buffer_addresses=[]
        super().__init__(words,fixture(c),phase=c.phase,entry=ENTRY,arguments=arguments(c),connected=helpers)
    def record_call(self,t):
        n={FACTORY:11,LOWER:6,COPY:3,ZERO:2}[t];a=tuple(self.arguments(n));self.argcalls.append((t,a))
        if t==FACTORY:
            self.buffer_addresses.append(a[0]);record=(t,a[1:],at(self.memory,a[0],28))
        elif t==LOWER:record=(t,a)
        elif t==COPY:
            assert a[2]in(28,80);record=(t,a[0],a[2],at(self.memory,a[1],a[2]));self.buffer_addresses.append(a[1])
        else:record=(t,a)
        self.calls.append(record);self.events.append(('CALL',t,record[1:]))
    def hook(self,t):
        if t==LOWER:
            assert tuple(self.arguments(6))==reference(self.case)[2]
            if self.case.mutation:
                put(self.memory,arguments(self.case)[0],0x7FFF8000)
                put(self.memory,0x800AAFB4,0x42C80000)
            result=OBJECT if self.case.success else 0
        else:
            assert t==ZERO;dst,n=self.r[4:6];assert dst==OBJECT+0x84 and n==16
            for i in range(n):self.put(dst+i,0,1)
            result=0xCC00CC00
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
        self.f[:20]=[0xA5000000+i for i in range(20)]
        self.r[2]=result
def cases():
    values=[(0,0,0,0,0),(32767,-32768,32767,32767,-32768),(-32768,32767,-32768,-32768,32767),(1,-2,3,8,4),(-1,1,-1,1,-1),(32767,32767,32767,32767,32767),(-32768,-32768,-32768,-32768,-32768)]
    args=[(0,0,0,0),(0xA50000FF,0x87654321,0xFACA0080,0xFFFFFFFF),(0xBEEF0080,0x80000000,0xDADA00FF,0x7FFFFFFF)]
    for v,a,s,p,pat,alias,mut in itertools.product(values,args,(0,1),(0,8),(0,1),(0,1),(0,1)):
        yield Case(v,a,s,p,pat,alias,mut)
def main(label='complete-effect-first-explicit'):
    target_packet.prepare()
    original,raw,helpers=load(label);count=0;cover=[set(),set()]
    for c in cases():
        desc,data,lower=reference(c);models=[]
        for index,words in enumerate((original,raw)):
            m=Oracle(words,c,helpers).run();models.append(m);cover[index].update(m.visits)
            assert m.calls[0]==(FACTORY,(80,28,9,9,9,0,0,0,arguments(c)[3]&255,arguments(c)[4]),desc),(c,index,'factory')
            assert m.r[2]==(OBJECT if c.success else 0)
            if c.success:
                assert at(m.memory,OBJECT+0x10,28)==desc,(c,index,'request')
                assert at(m.memory,OBJECT+0xA0,80)==data,(c,index,'payload')
                assert m.calls[-1]==(COPY,OBJECT+0xA0,80,data),(c,index,'copy')
            assert m.r[29]==STACK+c.phase
        assert models[0].calls==models[1].calls,(c,'all call bytes')
        assert models[0].argcalls[0]==models[1].argcalls[0],(c,'all factory arguments/address')
        assert models[0].buffer_addresses==models[1].buffer_addresses,(c,'passed addresses')
        assert public(models[0].memory)==public(models[1].memory),(c,'public bytes')
        count+=1
    q=dict(label=label,cases=count,executions=count*2,original_words=109,raw_words=len(raw),all28_request_bytes_equal=True,all80_payload_bytes_equal=True,passed_private_buffer_addresses_equal=True,all_factory_arguments_equal=True,all_recorded_call_buffers_equal=True,public_bytes_and_return_equal=True,target_coverage=[len({x for x in s if ENTRY<=x<ENTRY+n*4})for s,n in zip(cover,(109,len(raw)))],factory_coverage=[len({x for x in s if FACTORY<=x<FACTORY+460})for s in cover],SDK_copy_coverage=[len({x for x in s if COPY<=x<COPY+44})for s in cover],lower_allocator_and_bzero_are_explicit_providers=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/('replay-'+label+'-guest-screen.json')).write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
