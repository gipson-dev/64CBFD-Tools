"""Full original 2032-word caller on command5/opcode43; bounded producer/creator services."""
import itertools,json,struct
from dataclasses import dataclass
from unittest.mock import patch
from tools.experiments import game_directional_menu_records_150b7220_match as p
from tools.tests import game_directional_menu_records_150b7220_guest_qualification as gq
g=gq.g;CALLER=0x1502460c;PRODUCER=0x15023bb0;COMMAND=0x30000;GATE=0x800e0bf4;TABLE=0x800c3958;BASE=0x50000;ALT=0x60000
@dataclass(frozen=True)
class Case(gq.Case):
    index:int=0;bank:int=0;flag:int=0;gate:int=0;table_mutation:int=0;offset:int=0;producer_value:int=300
def fixture(c):
    m=g.fixture(c);m[GATE]=c.gate
    for i in range(16):m[COMMAND+i]=0
    m[COMMAND]=5;g.put(m,COMMAND+2,0x43,2);m[COMMAND+4]=c.flag
    for bank in range(2):
        g.put(m,TABLE+bank*4,BASE+bank*0x1000)
        for index in range(4):
            for base in (BASE,ALT):
                at=base+bank*0x1000+index*0x44
                for off in range(0x44):m[at+off]=0xa5
                x,y=(17,-23) if c.table_mutation and base==BASE else (c.x,c.y)
                g.put(m,at+0x24,gq.fp.convert(g.U(x),0)[0]);g.put(m,at+0x28,gq.fp.convert(g.U(y),0)[0])
    return m
class Machine(gq.Machine):
    def __init__(self,words,c):
        self.c=c;self.env=gq.Env(c);self.observations=[];self.target_args=None;self.target_initial=None;self.producer_args=None
        code=dict(zip(range(g.ENTRY,g.ENTRY+464,4),words));root=struct.unpack('>2032I',(p.O/'original-caller-func_1502460C.bin').read_bytes())
        arguments=tuple(map(g.U,(COMMAND,c.index,0x12345678,c.offset,c.bank,0,0,0,c.priority)))
        g.FactoryOracle.__init__(self,root,fixture(c),c,entry=CALLER,s=g.syms,arguments=arguments,connected=code)
        self.initial=dict(self.memory);self.saved=tuple(self.r[16:24])+tuple(self.r[28:]);self.saved_fp=tuple(self.f[20:])
    def record_call(self,target):
        if target==g.ENTRY:
            assert self.target_args is None;self.target_args=tuple(map(g.U,self.arguments(4)));self.target_initial=dict(self.memory)
        elif target==PRODUCER:
            assert self.producer_args is None;self.producer_args=tuple(map(g.U,self.arguments(11)))
            a=self.producer_args;assert a[0]==COMMAND and a[2]==self.c.index and a[3]==g.STACK+self.c.phase-344+0x98 and a[4:]==(1,0x43,0,0,0,0,self.c.bank),a
        else:super().record_call(target)
    def hook(self,target):
        if target!=PRODUCER:return super().hook(target)
        if self.c.table_mutation:g.put(self.memory,TABLE+self.c.bank*4,ALT+self.c.bank*0x1000)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi=self.lo=0xdeadbeef;self.r[2]=g.U(self.c.producer_value)
def verify(words,c):
    m=Machine(words,c).run();assert m.r[2]==1
    assert tuple(m.r[16:24])+tuple(m.r[28:])==m.saved and tuple(m.f[20:])==m.saved_fp
    if c.flag:
        assert m.target_args is m.target_initial is m.producer_args is None and not m.calls
    else:
        assert m.target_args==tuple(map(g.U,(c.x,c.y,c.producer_value-c.offset,c.priority))),m.target_args
        assert m.producer_args is not None
        with patch.object(g,'STACK',g.STACK-344):expected,calls,observations,env=gq.reference(m.target_initial,c)
        assert m.calls==calls and m.observations==observations,('connected target observations',c)
        public=lambda memory:{a:b for a,b in memory.items() if not g.STACK-1024<=a<g.STACK+1024}
        assert public(m.memory)==public(expected) and (m.env.rm,m.env.flags)==(env.rm,env.flags),('connected public/FP result',c)
    return m
def main():
    programs=gq.streams();count=active=0;coverage=set();producer_second=set()
    coordinates=((0,0),(160,80),(-1,320),(2147483520,-2147483648))
    for index,(xy,slot,bank,flag,gate,mutation,rm,environment) in enumerate(itertools.product(coordinates,(0,3),(0,1),(0,1),(0,1),(0,1),range(4),(0,1))):
        value=(0,1,0x12348001,0x80000000)[index%4];offset=(0,1,-1,0x10000)[index%4]
        c=Case(x=xy[0],y=xy[1],size=g.U(value-offset),priority=(255,0xffffffff,0xabcd1234,0x80000000)[index%4],width=(0,320,-1,0x7fffffff)[index%4],mutation=index&1,rm=rm,environment=environment,phase=(index&1)*8,index=slot,bank=bank,flag=flag,gate=gate,table_mutation=mutation,offset=offset,producer_value=value)
        machines=[verify(words,c) for words in programs];count+=1;active+=int(not flag)
        assert gq.state(machines[0])==gq.state(machines[2])==gq.state(machines[3])
        coverage.update(machines[0].visits&set(range(CALLER,CALLER+2032*4,4)))
        if machines[0].producer_args:producer_second.add(machines[0].producer_args[1])
        if count%256==0:print(json.dumps(dict(full_caller_cases_completed=count)),flush=True)
    out=dict(function=p.FN,full_original_caller='func_1502460C',caller_words=2032,caller_frame=344,caller_cases=count,executions=count*4,target_entered_cases=active*4,command_type=5,opcode=0x43,caller_words_visited=len(coverage),caller_return_forced_to_one_verified=True,four_target_words_independently_verified=True,table_reload_after_producer_mutation=True,producer_second_argument_observed=sorted(producer_second),producer_and_four_creator_calls_are_bounded_services=True,actual_creator_allocator_and_bcopy_bodies_not_executed=True,full_literal_machine_states_equal=True,raw_private_frame_identity_excluded=True,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
