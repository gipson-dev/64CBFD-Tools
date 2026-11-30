from tools.experiments import game_power_1504a400_packet as target_packet
"""Bounded finite power semantics, full literal state, helpers and access cuts."""
from dataclasses import dataclass
from pathlib import Path
import itertools,json,math,random,struct
from tools.experiments import game_power_1504a400_compile as m
from tools.experiments.game_power_1504a400_owner import bound
from tools.tests import game_exponential_1504a2b0_oracle as e,game_logarithm_approximation_oracle as log
from tools.tests.test_game_point_transform_match import put
from tools.tests.test_game_table_range_loader import STACK
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
O=m.O;R=m.R;ENTRY=0x1504a400;LOG=0x1504a620;EXP=0x1504a2b0
bits=e.bits;floating=e.floating;rounded=log.rounded;rounded_bits=log.rounded_bits
@dataclass(frozen=True)
class Case:
    base:int=bits(2.)
    exponent:int=bits(.5)
    phase:int=0
    mutation:int=0
    seed:int=0

def cases():
    rows=[Case(bits(a),bits(b),phase,0,i)for i,(a,b,phase)in enumerate(itertools.product((-4.,-2.,-1.,-.5,-0.,0.,.125,.5,1.,2.,4.,8.),(-8.,-3.,-2.,-1.,-.5,-.25,-0.,0.,.25,.5,1.,2.,3.,4.,8.),(0,8)))]
    rng=random.Random(1504400)
    rows.extend(Case(bits(rng.uniform(.125,4.)),bits(rng.randrange(-32,33)*.25),seed=i)for i in range(128))
    return rows

def reference(c):
    base=floating(c.base);exponent=floating(c.exponent);calls=[]
    if base!=0. and exponent==0.:return bits(1.),calls
    if base==0.:return 0,calls
    if (base==0. and exponent==0.)or(base<0. and exponent!=math.trunc(exponent)):return 0,calls
    if exponent!=math.trunc(exponent):
        result=log.reference(c.base);calls.append((LOG,c.base))
        if c.mutation:exponent=-.25
        value=rounded_bits(floating(result)*exponent);calls.append((EXP,value));return e.reference(value),calls
    if exponent>0:
        result=base
        for _ in range(int(exponent)-1):result=rounded(result*base)
    else:
        result=1.
        for _ in range(-int(exponent)):result=rounded(result/base)
    return rounded_bits(result),calls

class Code(dict):
    def __init__(self,data,owner):super().__init__(data);self.owner=owner;self.last=None
    def __getitem__(self,pc):
        w=super().__getitem__(pc);old=self.last;self.owner.current_pc=pc;self.owner.delay_of=None
        if old is not None:
            a,v=old;op=v>>26;rs=v>>21&31
            branch=op in(1,2,3,4,5,6,7,20,21)or(op==0 and v&63 in(8,9))or(op==17 and rs==8)
            if branch and pc==a+4:self.owner.delay_of=a
        self.last=(pc,w);return w

class Machine(e.Oracle):
    def __init__(self,words,c,connected=False,code=None,entry=ENTRY):
        self.active=False;self.c=c;memory={STACK+c.phase+i:(i*29+c.seed*13+91)&255 for i in range(-1024,256)}
        for p in(0x800990a0,0x800990a8,0x800990b0,0x800990b4):put(memory,p,0x3f317218)
        put(memory,0x800990a4,0x7f7fffff)
        more=dict(code or{})
        if connected:
            rom=(R/'conker/conker.us.bin').read_bytes()
            for at,n in((LOG,68),(EXP,84)):
                offset=at-0x15000000+0x2d4b0;more.update(zip(range(at,at+4*n,4),struct.unpack_from('>'+str(n)+'I',rom,offset)))
        super().__init__(words,memory,c.base,entry=entry,connected=more)
        self.r[29]=self.before[29]=STACK+c.phase;self.f[14]=c.exponent;self.trace=[];self.accesses=0;self.cut=None;self.calls=[];self.current_pc=entry;self.delay_of=None;self.hi=0
        self.before_f=self.f[:];self.initial=dict(self.memory);self.code=Code(self.code,self);self.active=True;self.instruction=False
    def execute(self,w):
        self.instruction=True;self.dispatched=w
        try:super().execute(w)
        finally:self.instruction=False
    def access(self):
        if self.active and self.instruction:
            if self.accesses==self.cut:raise AccessBoundary
            self.accesses+=1
    def get(self,p,n):
        if getattr(self,'active',False):self.access()
        v=super().get(p,n)
        if self.active and self.instruction:self.trace.append(('R',p,n,v))
        return v
    def put(self,p,v,n):
        if getattr(self,'active',False):self.access()
        super().put(p,v,n)
        if self.active and self.instruction:self.trace.append(('W',p,n,v&((1<<(8*n))-1)))
    def record_call(self,t):
        assert t in(LOG,EXP),hex(t);self.calls.append((t,self.f[12]))
    def hook(self,t):
        arg=self.calls[-1][1];result=log.reference(arg)if t==LOG else e.reference(arg)
        if t==LOG and self.c.mutation:put(self.memory,STACK+self.c.phase+4,bits(-.25))
        # Deliberately clobber caller-saved state and helper outgoing homes.
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.f[0]=result;self.hi,self.lo=0xa5000010,0xa5000011

def streams():
    words=[list(struct.unpack('>117I',(O/'original-function.bin').read_bytes()))]
    for n in('qualified-owner.o','replay-proposed-generic.o','replay-proposed-generated.o'):words.append(list(struct.unpack('>117I',bound(O/n,'func_1504A400'))))
    assert all(w==words[0]for w in words);return words
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.trace,m.current_pc,m.delay_of,m.condition
def check(w,c,connected=False):
    machine=Machine(w,c,connected).run();expected,calls=reference(c)
    assert(machine.f[0],machine.calls)==(expected,calls),(c,hex(machine.f[0]),hex(expected),machine.calls,calls)
    assert all(machine.r[i]==machine.before[i]for i in(*range(16,24),28,29,30,31))and machine.f[20:]==machine.before_f[20:]
    assert {p:v for p,v in machine.memory.items()if not STACK+c.phase-1024<=p<STACK+c.phase+256}=={p:v for p,v in machine.initial.items()if not STACK+c.phase-1024<=p<STACK+c.phase+256}
    return machine
def main():
    target_packet.prepare()
    programs=streams();seen=set();rows=cases()
    for c in rows:
        machines=[check(w,c)for w in programs];assert all(state(x)==state(machines[0])for x in machines);seen.update(machines[0].visits)
    private=0;prefixes=0
    for c in[Case(bits(0.),bits(0.)),Case(bits(-2.),bits(.5)),Case(bits(2.),bits(3.)),Case(bits(.5),bits(-3.)),Case(),Case(phase=8,mutation=1)]:
        machines=[check(w,c)for w in programs];assert all(state(x)==state(machines[0])for x in machines);private+=1
        for cut in range(machines[0].accesses+1):
            stopped=[];models=[]
            for w in programs:
                machine=Machine(w,c);machine.cut=cut
                try:machine.run();stopped.append(False)
                except AccessBoundary:stopped.append(True)
                models.append(machine)
            assert len(set(stopped))==1 and all(state(x)==state(models[0])for x in models);prefixes+=1
    connected=0
    for c in(Case(bits(2.),bits(.25)),Case(bits(.5),bits(-.5)),Case(bits(4.),bits(1.25),8)):
        for w in programs:check(w,c,True)
        connected+=1
    controls=[]
    for label,index,old,word,c in [('zero-power-one',13,0x44810000,0x44801000,Case(bits(2.),0)),('wrong-initial-decrement',72,0x46027381,0x46027380,Case(bits(2.),bits(2.))),('wrong-negative-operation',104,0x46140003,0x46140002,Case(bits(2.),bits(-2.)))]:
        bad=programs[0][:];assert bad[index]==old and old!=word;bad[index]=word;failed=False
        try:check(bad,c)
        except AssertionError as error:
            assert 'opcode'not in str(error).lower();failed=True
        assert failed,label;controls.append(label)
    q=dict(finite_cases=len(rows),literal_streams=4,executions=len(rows)*4,private_helper_mutation_cases=private,access_cut_quadruplets=prefixes,connected_original_helper_cases=connected,unexecuted_body_words=sorted(set(range(117))-{(p-ENTRY)//4 for p in seen if ENTRY<=p<ENTRY+468}),full_literal_private_states_equal=True,callee_saved_registers_and_FPRs_preserved=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0,limits='Finite binary32/RNE model; bounded call windows and allocated guest stack. No out-of-range C float casts, NaN payload/FCSR, unrestricted aliases, hardware or gameplay proof.')
    (O/'replay-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
