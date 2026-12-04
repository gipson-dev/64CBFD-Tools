"""Execute original and raw semantic callback with caller-clobbering services."""
import json
from functools import lru_cache
from tools.experiments import game_startup_motion_1500e8c0_match as p
from tools.tests import game_startup_motion_1500e8c0_reference as ref
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.experiments.game_preset_pointer_selector_1519003c_match import bound_blob
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

class Machine(FactoryOracle):
    def __init__(self,words,memory,c,entry=ref.ENTRY,connected=None,args=()):
        super().__init__(words,memory,c,entry=entry,s={},arguments=args,connected=connected)
        self.observations=[]
    def record_call(self,target):
        counts={ref.CHANNEL:8,ref.PROVIDER:2,ref.AUDIO:12};assert target in counts,hex(target)
        args=tuple(map(ref.U,self.arguments(counts[target])));self.calls.append((target,args));self.events.append(('CALL',target,args))
    def hook(self,target):
        index=len(self.calls)-1;args=self.calls[-1][1]
        if target==ref.PROVIDER:
            assert args[1]==1
            raw=bytes(self.memory[args[0]+i]for i in range(80));self.observations.append(raw)
            for i,v in enumerate(raw):self.memory[ref.OUTPUT+i]=v
        ref.service(self.memory,self.case,index)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=0xdeadbeef

@lru_cache(None)
def words(name):
    raw,refs=p.payload(p.O/name,p.FN);symbols={n:int(n.rsplit('_',1)[1],16)for values in refs.values()for _,n in values};return bound_blob(raw,refs,symbols)
def run(name,c,cut=None):
    m=Machine(words(name),ref.fixture(c),c);m.cut=cut;fault=None
    try:m.run()
    except AccessBoundary:fault='access'
    return m,fault
def snapshot(m,fault):return m.memory,m.r,m.f,m.condition,m.hi,m.lo,m.calls,m.trace,m.current_pc,m.delay_of,fault

def main():
    names=('original-target.o','selected-owner.o');corpus=list(ref.cases());visits=set()
    for c in corpus:
        expected,calls,raw=ref.reference(ref.fixture(c),c);states=[]
        for name in names:
            m,fault=run(name,c);assert fault is None and ref.public(m.memory)==ref.public(expected),(name,c,'RAM')
            assert m.calls==calls and m.observations==[raw],(name,c,'payload/calls',m.calls,calls)
            assert m.r[29]==ref.STACK+c.phase
            for reg in(*range(16,24),30,31):assert m.r[reg]==m.before[reg],(name,c,reg)
            if name==names[0]:visits|=m.visits
            states.append((m.memory,m.r,m.f,m.calls,m.observations))
        assert states[0]==states[1],(c,'return-state')
    reached={v for v in visits if ref.ENTRY<=v<ref.ENTRY+480};assert len(reached)==120,len(reached)
    report=dict(function=p.FN,independent_contract_cases=len(corpus),executions=2*len(corpus),all120_retail_words_reached=True,complete_80_byte_payload=True,post_channel_global_reload_and_post_provider_scene_mutation=True,all_call_arguments_frame_and_saved_registers=True,original_raw_complete_return_states_equal=True,raw_instruction_access_order_differs_and_is_not_credited=True,contract_services_only=True,source_installed=False,matching_credit=0)
    (p.O/'raw-guest-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
