"""Actual 115-word request factory and byte-copy path under this constructor's arguments."""
from pathlib import Path
import hashlib,itertools,json,struct,sys
from tools.experiments import game_callback_particle_151b7328_match as p
from tools.tests import game_callback_particle_151b7328_models as g
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
ALLOC,ZERO=0x15167a68,0x100226f0
def pin(a,n,rom,elf):
    offset=a-0x15000000+0x2d4b0 if a>=0x15000000 else a-0x10000000;blob=rom[offset:offset+4*n];at=elf_slot_offset(elf,a,len(blob));assert elf[at:at+len(blob)]==blob
    return list(struct.unpack('>'+str(n)+'I',blob)),dict(address=hex(a),words=n,sha256=hashlib.sha256(blob).hexdigest(),matches_frozen_ELF=True)
class Capture(g.Machine):
    def hook(self,t):
        if t==g.FACTORY:self.factory_input=(dict(self.memory),self.calls[-1][1])
        super().hook(t)
def initialize(m,c):
    for i in range(640):m[g.RECORD+i]=(i*19+c.seed*7+49)&255
def allocate(m,c,args):
    g.put(m,g.MARK,g.read(m,g.MARK)+1)
    if c.alloc:initialize(m,c)
    if c.mutation&1:
        for j in range(3):g.put(m,args[0]+4*j,0x3f000000+j*0x100000)
class Factory(g.FactoryOracle):
    def __init__(self,words,copy,c,memory,args):
        self.c=c;self.input_args=args;self.allocations=[];self.copies=[];self.zeros=[]
        super().__init__(words,memory,c,entry=g.FACTORY,arguments=args[:4],connected=dict(zip(range(g.COPY,g.COPY+44,4),copy)))
        self.memory=dict(memory);self.r[29]=self.before[29]=self.target_home=g.home(c)-256
        for i,v in enumerate(args[4:],4):g.put(self.memory,self.target_home+4*i,v)
        self.initial=dict(self.memory);self.before_f=self.f[:]
    def record_call(self,t):
        assert t in(ALLOC,g.COPY,ZERO),hex(t);a=tuple(map(g.U,self.arguments(6 if t==ALLOC else 3 if t==g.COPY else 2)));self.calls.append((t,a));self.events.append(('CALL',t,a))
        (self.allocations if t==ALLOC else self.copies if t==g.COPY else self.zeros).append(a)
    def hook(self,t):
        assert t in(ALLOC,ZERO)
        if t==ALLOC:allocate(self.memory,self.c,self.input_args);value=g.RECORD if self.c.alloc else 0
        else:
            a=self.calls[-1][1];assert a==(g.RECORD+0x84,16)
            for j in range(a[1]):self.memory[a[0]+j]=0
            value=0xdeadbeef
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value
def verify(m,c,memory,args):
    expected=dict(memory);allocate(expected,c,args);assert args[2:9]==(20,0,14,14,0,0,0)
    assert m.allocations==[(34,args[10],g.U(args[1]+560),1,args[9],1)]
    if c.alloc:
        g.put(expected,g.RECORD+0x98,g.RECORD+0xa0);g.put(expected,g.RECORD+0x94,g.RECORD+0xa0+args[1])
        for j,b in enumerate(g.data(expected,args[0],28)):expected[g.RECORD+16+j]=b
        for j,b in enumerate((0,0,0,0,14,14)):expected[g.RECORD+0x2c+j]=b
        expected[g.RECORD+0x7c]=0;g.put(expected,g.RECORD+0x34,0);g.put(expected,g.RECORD+0x50,0);expected[g.RECORD+0x38]=0
        for at in(0x3c,0x40,0x44,0x48,0x4c,0x54,0x58,0x5c):g.put(expected,g.RECORD+at,0)
        for j in range(16):expected[g.RECORD+0x84+j]=0
    assert m.copies==([(g.RECORD+16,args[0],28)]if c.alloc else[])and m.zeros==([(g.RECORD+0x84,16)]if c.alloc else[])
    assert g.public(m.memory,c)==g.public(expected,c)
    assert g.data(m.memory,args[0],28)==g.data(expected,args[0],28)
    assert m.r[2]==(g.RECORD if c.alloc else 0)and m.r[29]==g.home(c)-256 and m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
def main():
    rom=(p.R/'conker/conker.us.bin').read_bytes();elf=(p.B/'conker/build/conker.us.elf').read_bytes();factory,pf=pin(g.FACTORY,115,rom,elf);copy,pc=pin(g.COPY,11,rom,elf);fv=set();cv=set();count=0
    for size,alloc,mode,mutation in itertools.product((0,1,8,31),(0,1),(0,255),(0,1)):
        c=g.Case(size=size,alloc=alloc,priority=mode,mutation=mutation,phase=8*alloc,seed=size);capture=Capture(g.streams()[0],c).run();memory,args=capture.factory_input;m=Factory(factory,copy,c,memory,args).run();verify(m,c,memory,args);fv|=m.visits&set(range(g.FACTORY,g.FACTORY+460,4));cv|=m.visits&set(range(g.COPY,g.COPY+44,4));count+=1
    assert len(cv)==11 and len(fv)>65
    c=g.Case();capture=Capture(g.streams()[0],c).run();memory,args=capture.factory_input;controls=[]
    for name,old,new in(('copy-width',0x2406001c,0x2406001b),('payload-start',0x261100a0,0x261100a4)):
        bad=list(factory)
        if old not in bad and name=='payload-start':
            i=next(i for i,w in enumerate(bad)if w>>26==9 and w&65535==0xa0);bad[i]+=4
        else:i=bad.index(old);bad[i]=new
        try:verify(Factory(bad,copy,c,memory,args).run(),c,memory,args)
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective helper control',name))
    result=dict(original_helpers=[pf,pc],cases=count,original_factory_words=115,actual_factory_path_words_visited=len(fv),all_11_memcpy_words_visited=True,full_28_byte_request_copy_including_six_unspecified_bytes=True,allocator_mutation_of_exposed_request=True,actual_count20_entry20_payload_plus16_allocation_formula=True,resource_zero_optional_null=True,effective_controls=controls,allocator_and_bzero_internals_contracted=True,source_installed=False,matching_credit=0)
    (p.O/'helpers.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
