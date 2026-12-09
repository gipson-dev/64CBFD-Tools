"""Complete original switch, actual reset body and bounded effect callbacks."""
from tools.experiments.game_actor_effect_dispatch_151c9ba0_match import *
from dataclasses import dataclass,replace
from functools import lru_cache
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
U=lambda n:n&0xffffffff
ENTRY=0x151C9BA0;ACTOR=0x30000;FIRST=0x40000;SECOND=0x41000
RESET=0x151C9ED4;CHILDREN=(0x15160274,0x1515572C,0x151A561C,0x151494E0)
TABLE=SYMBOLS['jtbl_800AADBC'];POOL=SYMBOLS['D_800CC2D0'];CATEGORY=SYMBOLS['D_800BE9F0'];MODE=SYMBOLS['D_80082FA0'];FLAG=SYMBOLS['D_8008CD00']
ARITIES={RESET:1,0x151C9F38:5,0x151CA6A0:2,0x151CAD28:2,0x151CCE94:1,0x151C9DE8:5,0x151CC524:6,0x151CC840:6,0x151CCD1C:4,0x151CB5FC:5,0x151CAB78:2,**dict.fromkeys(CHILDREN,2)}

@dataclass(frozen=True)
class Case:
    command:int=35
    slot:int=1
    kind:int=0
    category:int=0
    mode:int=0
    mutation:int=0
    phase:int=0
    seed:int=0

def cases():
    for n in(*range(-1,66),-2147483648,2147483647):
        yield Case(command=n,slot=0,seed=n&7)
    for n in(12,18,27,31,35,36,41,59):
        for slot in(0,1,26,127,255):
            for kind in(0,0x22,0x23,0x24,0x89,0x8a,0x8b,255):
                for category,mode in((0,0),(0x27,0),(0,1),(0x27,-1)):
                    yield Case(n,slot,kind,category,mode,phase=8*(slot&1),seed=slot&7)
    for slot in range(256):
        yield Case(35,slot,(0x23,0x8a,0x89)[slot%3],slot%2*0x27,slot%2,phase=8*(slot&1),seed=slot&7)
    for mutation in range(16):
        for command in(12,18,27,35,36,59):
            yield Case(command,1,(0x23,0)[mutation&1],0 if mutation&2 else 0x27,mutation&1,mutation,8*(mutation&1),mutation&7)
    # These probe literal guest incoming-home aliases, outside portable C.
    for command in(18,27,35):yield Case(command,1,0,0,0,16,8,3)

def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+0xa5)&255 for i in range(-1024,256)}
    for base,n in((ACTOR,0x9a0),(FIRST,812),(SECOND,812)):
        m.update({base+i:(i*29+c.seed*11+0x5a)&255 for i in range(n)})
    put(m,ACTOR+0x3d0,FIRST);m[FIRST+0x65]=c.slot;m[SECOND+0x65]=26
    for slot in range(1,256):m[POOL+(slot-1)*812+4]=c.kind if slot==c.slot else 0x89
    put(m,CATEGORY,c.category);put(m,MODE,c.mode);m[FLAG]=0x7d
    m.update({TABLE+i:b for i,b in enumerate((O/'original-dispatch-table-v3.bin').read_bytes())})
    return m

def effect(m,c,child):
    m[FLAG]=(child+1)*17
    if child==3:
        if c.mutation&1:put(m,ACTOR+0x3d0,SECOND)
        selected=read(m,ACTOR+0x3d0);slot=m[selected+0x65]
        if c.mutation&2 and slot:m[POOL+(slot-1)*812+4]=0x8a
        if c.mutation&4:put(m,CATEGORY,0 if c.category==0x27 else 0x27);put(m,MODE,0 if c.mode else 1)

def reference(initial,c):
    m=dict(initial);home=STACK+c.phase;local=home-44;calls=[(RESET,(ACTOR,))];value=ACTOR
    for i,t in enumerate(CHILDREN):
        calls.append((t,(local,0x21)))
        effect(m,c,i)
        if c.mutation&8 and i==0:value=SECOND
    m[FLAG]=0
    command=27 if c.mutation&16 else c.command
    slot=m[read(m,ACTOR+0x3d0)+0x65]
    if slot and m[POOL+(slot-1)*812+4]in(0x23,0x8a):command=27
    def call(t,*a):calls.append((t,tuple(map(U,(ACTOR,*a)))))
    if command==35:call(0x151C9F38,1,1,-1,255);call(0x151CA6A0,0)
    elif command in(31,41):call(0x151C9F38,2,1,-1,255);call(0x151CAD28,0)
    elif command in(12,22):call(0x151CAD28,0);call(0x151CCE94)
    elif command==27:
        if read(m,CATEGORY)==0x27:call(0x151C9DE8,1,-1,255,1)
        else:
            if read(m,MODE)==0:call(0x151CC524,255,0,0,1,255);call(0x151CC840,255,0,0,1,255)
            else:call(0x151CCD1C,255,0,0)
            call(0x151C9F38,3,1,-1,255);call(0x151CB5FC,1,1,-1,255)
    elif command==36:call(0x151C9F38,0,1,-1,255);call(0x151CA6A0,0)
    elif command not in(18,24,56,59):call(0x151CAB78,0)
    return m,calls,value

class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.reset_values=[]
        reset=struct.unpack('>25I',(O/'inventory-v3/func_151C9ED4.bin').read_bytes())
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=(ACTOR,U(c.command)),connected={RESET+4*i:w for i,w in enumerate(reset)})
        self.initial=dict(self.memory);self.before_f=self.f[:]
    def record_call(self,t):
        assert t in ARITIES,hex(t)
        a=tuple(map(U,self.arguments(ARITIES[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t in CHILDREN:self.reset_values.append(read(self.memory,a[0]))
    def hook(self,t):
        a=self.calls[-1][1]
        if t in CHILDREN:
            i=CHILDREN.index(t);assert a==(STACK+self.c.phase-44,0x21)
            effect(self.memory,self.c,i)
            if self.c.mutation&8 and i==0:put(self.memory,a[0],SECOND)
            if self.c.mutation&16 and i==3:put(self.memory,STACK+self.c.phase+4,27)
        else:assert t!=RESET
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=0x87654321
    def verify(self):
        expected,calls,value=reference(self.initial,self.c)
        assert self.calls==calls,(self.c,self.calls,calls)
        assert self.reset_values==[ACTOR]+[SECOND if self.c.mutation&8 else ACTOR]*3
        public=lambda m:{p:b for p,b in m.items()if not STACK-2048<=p<STACK+1024}
        assert public(self.memory)==public(expected),self.c
        assert self.r[29]==self.before[29] and all(self.r[r]==self.before[r]for r in(*range(16,24),28,30))
        assert self.f[20:]==self.before_f[20:]
        return self

@lru_cache(maxsize=1)
def streams():
    truth=struct.unpack('>146I',(O/'original-target.bin').read_bytes())
    raw=tuple(bound_blob(*payload(O/'candidate-v13-owner.o',FN),{**SYMBOLS,'.rodata':TABLE}))
    final=tuple(bound_blob(*payload(O/'selected-v15-generated.o',FN),SYMBOLS))
    assert truth==raw==final
    return truth,raw,final

def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.reset_values,m.trace)

def main():
    dest=O/'guest-v16.json';assert not dest.exists()
    coverage=set();count=0;guest_only=0
    for c in cases():
        models=[Machine(words,c).run().verify()for words in streams()]
        assert state(models[0])==state(models[1])==state(models[2])
        coverage.update(models[0].visits);count+=1;guest_only+=bool(c.slot>26 or c.mutation&16)
    root_visited=sum(ENTRY+4*i in coverage for i in range(146));reset_visited=sum(RESET+4*i in coverage for i in range(25))
    assert root_visited==146 and reset_visited==25,(root_visited,reset_visited)
    result=dict(passed=True,cases=count,executions=count*3,root_words_visited=root_visited,actual_reset_words_visited=reset_visited,
                all11_direct_provider_argument_protocols_observed=True,actual_reset_4_ordered_callbacks_connected=True,
                original_raw_final_complete_states_and_traces_equal=True,post_reset_owner_slot_pool_and_global_reads_qualified=True,
                saved_GP_FP_and_SP_restored=True,guest_only_large_slots_or_incoming_home_cases=guest_only,
                other_providers_bounded_unchanged_and_uncredited=True,full_transitive_gameplay_and_portable_fault_behavior_not_claimed=True,
                source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
