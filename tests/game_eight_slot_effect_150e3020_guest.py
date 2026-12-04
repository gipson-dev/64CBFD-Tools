"""Original/raw/both-padder constructor execution and literal fault prefixes."""
from functools import lru_cache
import json
from tools.experiments import game_eight_slot_effect_150e3020_match as p
from tools.tests import game_eight_slot_effect_150e3020_reference as ref
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_preset_pointer_selector_1519003c_match import bound_blob

class Machine(FactoryOracle):
    def __init__(self,words,memory,c,entry=ref.ENTRY,connected=None,args=None):
        super().__init__(words,memory,c,entry=entry,s={},arguments=ref.arguments(c)if args is None else args,connected=connected)
        self.target_arguments=[]

    def record_call(self,target):
        if target==ref.ENTRY:
            args=tuple(self.arguments(14));self.target_arguments.append(args)
        else:
            assert target==ref.ALLOCATE,hex(target)
            args=tuple(self.arguments(6))
        self.calls.append((target,args));self.events.append(('CALL',target,args))

    def hook(self,target):
        assert target==ref.ALLOCATE
        ref.service(self.memory,self.case)
        for i in range(6):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for register in(1,2,3,*range(4,16),24,25):self.r[register]=0xA5000000+register
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011
        self.r[2]=ref.effect_address(self.case)if self.case.outcome else 0

@lru_cache(None)
def words(name):
    raw,refs=p.payload(p.O/name,p.FN);symbols={n:int(n.rsplit('_',1)[1],16)for values in refs.values()for _,n in values}
    return bound_blob(raw,refs,symbols)

def run(name,c,cut=None):
    m=Machine(words(name),ref.fixture(c),c);m.cut=cut;fault=None
    try:m.run()
    except AccessBoundary:fault='access'
    return m,fault

def snapshot(m,fault):return m.memory,m.r,m.f,m.condition,m.hi,m.lo,m.calls,m.trace,m.current_pc,m.delay_of,fault

def main():
    names=('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o');corpus=list(ref.cases());visited=set();slots=set()
    for c in corpus:
        expected,calls,value=ref.reference(ref.fixture(c),c);states=[]
        for name in names:
            m,fault=run(name,c);assert fault is None and ref.public(m.memory)==ref.public(expected),(c,name,'RAM')
            assert m.calls==calls and m.r[2]==value,(c,name,'ABI/calls')
            assert m.r[29]==ref.STACK+c.phase
            for reg in(*range(16,24),30,31):assert m.r[reg]==m.before[reg],(c,name,reg)
            visited|=m.visits;states.append(snapshot(m,fault))
        assert all(s==states[0]for s in states[1:]),c
        if value:slots.add(expected[value+0x48])
    aliases=0
    for seed in range(12):
        for alias in(1,2):
            c=ref.Case(seed,255,1,seed%3,8*(seed&1),alias)
            states=[snapshot(*run(name,c))for name in names];assert all(s==states[0]for s in states[1:]),c;aliases+=1
    prefixes=0
    for c in(ref.Case(),ref.Case(mask=255),ref.Case(outcome=0),ref.Case(seed=3,mask=0xFE,mutation=1),ref.Case(seed=7,alias=1,mutation=2)):
        base,_=run(names[0],c)
        for cut in range(base.all_accesses+1):
            states=[snapshot(*run(name,c,cut))for name in names];assert all(s==states[0]for s in states[1:]),(c,cut);prefixes+=1
    reached={v for v in visited if ref.ENTRY<=v<ref.ENTRY+488}
    missing=tuple(v for v in range(ref.ENTRY,ref.ENTRY+488,4)if v not in reached)
    assert slots==set(range(8))and len(reached)==118 and missing==(0x150E3184,0x150E31A4,0x150E31C4,0x150E31E4),(slots,missing)
    literal=words('original-target.o')
    for va in missing:
        prior=literal[(va-ref.ENTRY)//4-2]
        assert prior>>16==0x1000  # Unconditional branch plus its delay slot precedes each orphan copy.
    for i,w in enumerate(literal):
        if w>>26 in(1,4,5,6,7,20,21,22,23):
            destination=ref.ENTRY+4*i+4+4*(((w&65535)^32768)-32768)
            assert destination not in missing
    report=dict(function=p.FN,cases=len(corpus)+aliases,executions=4*(len(corpus)+aliases),independent_contract_cases=len(corpus),guest_stack_alias_cases=aliases,literal_fault_prefix_quadruples=prefixes,reachable_retail_words_reached=118,unreachable_orphan_delay_slot_copies=[hex(v)for v in missing],orphan_CFG_predecessors_checked=True,all_eight_slots_and_full_table_fallback=True,allocation_failure_and_post_call_table_mutations=True,full_RAM_registers_calls_and_access_traces_equal=True,standard_frame_and_saved_register_ABI=True,all14_argument_words_and_signed_selector=True,allocation_service_is_contract_stub=True,hardware_FCSR_and_cycle_timing_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'guest-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)

if __name__=='__main__':main()
