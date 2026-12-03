"""Expanded raw/retail/padded execution, FP rounding/status and literal fault cuts."""
import itertools,json
from dataclasses import dataclass
from unittest.mock import patch
from tools.experiments import game_directional_menu_records_150b7220_match as p
from tools.tests import game_directional_menu_records_150b7220_guest as g
from tools.tests import game_directional_menu_records_150b7220_fp32 as fp
from tools.tests import test_game_actor_burst_consumer_match as faults
@dataclass(frozen=True)
class Case(g.Case):rm:int=0;environment:int=0
class Env:
    def __init__(self,c):self.rm=c.rm;self.flags=0;self.c=c
    def convert(self,value):
        result,status=fp.convert(value,self.rm);self.flags|=status;return result
    def after(self,ordinal):
        if self.c.environment:self.rm=(self.c.rm+ordinal+1)%4;self.flags=(0,1,32,33)[ordinal%4]
def reference(initial,c):
    env=Env(c);states=[];provider=g.provider
    def service(memory,c,packet,home,ordinal):
        states.append((env.rm,env.flags));result=provider(memory,c,packet,home,ordinal);env.after(ordinal);return result
    with patch.multiple(g,bits=env.convert,provider=service):expected,calls=g.reference(initial,c)
    return expected,calls,states,env
class Machine(g.Machine):
    def __init__(self,words,c):self.env=Env(c);self.observations=[];super().__init__(words,c)
    def execute(self,w):
        if w>>26==17 and w>>21&31==20 and w&63==32:self.f[w>>6&31]=self.env.convert(self.f[w>>11&31]);self.r[0]=0
        else:super().execute(w)
    def record_call(self,target):super().record_call(target);self.observations.append((self.env.rm,self.env.flags))
    def hook(self,target):super().hook(target);self.env.after(len(self.calls)-1)
def cases():
    values=(0,1,-1,159,160,320,0x7fffffff,0x80000000)
    for index,(x,y,width,mutation,rm,environment) in enumerate(itertools.product(values,values,(0,1,320,-1,0x7fffffff,0x80000000),(0,1),range(4),(0,1))):
        yield Case(x=x,y=y,width=width,mutation=mutation,rm=rm,environment=environment,phase=(index&1)*8,seed=index%5,size=(0,1,-1,0x12348001,0x7fffffff,0x80000000)[index%6],priority=(255,0xffffffff,0xabcd1234,0x80000000)[index%4])
def verify(words,c):
    m=Machine(words,c).run();expected,calls,observations,env=reference(m.initial,c)
    assert m.calls==calls and m.observations==observations,('descriptor/FP observations',c)
    public=lambda memory:{a:b for a,b in memory.items() if not g.STACK-1024<=a<g.STACK+1024}
    assert public(m.memory)==public(expected) and (m.env.rm,m.env.flags)==(env.rm,env.flags)
    assert tuple(m.r[16:24])+tuple(m.r[28:])==m.saved and tuple(m.f[20:])==m.saved_fp
    return m
def state(m):return (m.r,m.f,m.memory,m.trace,m.calls,m.hi,m.lo,m.env.rm,m.env.flags,m.observations,getattr(m,'pc',None),getattr(m,'dispatched_word',None))
def streams():return [g.bound_blob(*p.payload(p.O/name,p.FN),g.syms) for name in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def main():
    fp.main();programs=streams();assert programs[0]==programs[2]==programs[3]
    seen=[set() for _ in programs];count=0
    for c in cases():
        runs=[]
        for i,words in enumerate(programs):m=verify(words,c);seen[i].update(m.visits);runs.append(m)
        assert state(runs[0])==state(runs[2])==state(runs[3])
        count+=1
        if count%1536==0:print(json.dumps(dict(guest_cases_completed=count)),flush=True)
    cuts=0
    for c in (Case(),Case(x=0x7fffffff,y=0x80000000,width=-1,mutation=1,environment=1,rm=3,phase=8),Case(x=-1,y=-1,width=0,rm=2),Case(x=160,y=159,width=320,mutation=1)):
        full=Machine(programs[0],c).run()
        for cut in range(full.all_accesses):
            runs=[]
            for words in (programs[0],programs[2],programs[3]):
                m=Machine(words,c);m.cut=cut
                try:m.run()
                except faults.AccessBoundary:pass
                else:raise AssertionError(('Unfired fault cut',cut))
                runs.append(m)
            assert state(runs[0])==state(runs[1])==state(runs[2]),('literal fault state',c,cut);cuts+=1
    reflection=Case(homes=True,environment=1,rm=3);a=verify(programs[0],reflection)
    for words in programs[2:]:assert state(verify(words,reflection))==state(a)
    assert Machine(programs[1],reflection).run().calls!=a.calls
    report=dict(function=p.FN,cases=count,executions=count*4,streams=4,coverage=[len(s&set(range(g.ENTRY,g.ENTRY+464,4))) for s in seen],full60_byte_descriptors_and_public_memory=True,rounding_modes=4,provider_FP_environment_mutations=True,ordered_rounded_results_and_inexact_status=True,literal_fault_prefix_triples=cuts,literal_streams_full_state_equal=True,raw_private_home_reflection_counterexample_preserved=True,normalized_incoming_home_reflection_matches_retail=True,masked_SSE_rounding_status_scope=True,R4300_hardware_traps_or_cause_register_unclaimed=True,source_installed=False,matching_credit=0)
    (p.O/'guest-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
