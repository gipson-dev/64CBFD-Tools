"""Original class-53 dispatcher, observed boolean result and bounded release control."""
from pathlib import Path
from dataclasses import replace
import json,struct,sys
from tools.experiments import game_projected_position_15108e10_match as p;from tools.tests import game_projected_position_15108e10_models as g
from tools.tests.test_game_character_effect_pair import WindowCode
DISPATCH=p.SYMBOLS['func_151603FC'];RETURN=0x15160470;RELEASE=p.SYMBOLS['func_1516972C'];TICKS=p.SYMBOLS['D_800BE9E4'];REGISTRY=0x8008b110
class Code(WindowCode):
    def __getitem__(self,pc):
        if pc==RETURN and self.owner.in_child:self.owner.finish_child()
        return super().__getitem__(pc)
def initial(c,i,scenario):
    m=g.fixture(c);m[g.OWNER+14]=i&1;m[g.OWNER+15]=8;g.put(m,g.OWNER+16,100,2);g.put(m,TICKS,i%7);g.put(m,REGISTRY,g.ENTRY)
    if scenario=='expired':m[g.OWNER+14]=1;g.put(m,g.OWNER+16,0,2);g.put(m,TICKS,1)
    elif scenario=='skip':m[g.OWNER+14]=0;m[g.OWNER+15]=255
    return m
class Machine(g.Machine):
    def __init__(self,words,body,c,i,scenario,poison=None,raw=False):
        self.in_child=False;self.finished=False;self.poison=poison;self.scenario=scenario;connected={g.ENTRY+4*j:w for j,w in enumerate(body)}
        super().__init__(words,c,raw=raw,memory=initial(c,i,scenario),entry=DISPATCH,arguments=(g.OWNER,),connected=connected)
        self.base_case=c;self.code=Code(self.code,self);self.code.ends=()
    def record_call(self,t):
        if t==g.ENTRY:
            assert self.scenario=='live'and not self.in_child and not self.finished and self.arguments(1)==(g.OWNER,)
            self.in_child=True;self.child_memory=dict(self.memory);self.child_r=self.r[:];self.child_f=self.f[:];self.child_calls=len(self.calls);self.child_observations=len(self.observations);self.child_events=len(self.fp_events)
            self.c=replace(self.base_case,entry_csr=self.fcsr);self.frame=self.r[29]-200;self.calls.append((t,(g.OWNER,)));self.events.append(('CALL',t,(g.OWNER,)));self.provider_count=0
        elif t==RELEASE:
            assert not self.in_child and self.arguments(1)==(g.OWNER,);self.calls.append((t,(g.OWNER,)));self.events.append(('CALL',t,(g.OWNER,)))
        else:super().record_call(t)
    def hook(self,t):
        if t!=RELEASE:return super().hook(t)
        g.put(self.memory,g.MARK+4,0x13579bdf)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=0xb1000000
    def finish_child(self):
        expected,calls,obs,events,csr,value=g.reference(self.child_memory,self.c,h=self.child_r[29])
        assert self.calls[self.child_calls+1:]==calls and self.observations[self.child_observations:]==obs
        assert g.public(self.memory,self.c)==g.public(expected,self.c)and self.fp_events[self.child_events:]==events and self.fcsr==csr and self.r[2]==value==1
        assert self.r[29]==self.child_r[29]and self.r[16:24]==self.child_r[16:24]and self.r[28:]==self.child_r[28:]and self.f[20:]==self.child_f[20:]
        self.in_child=False;self.finished=True
        if self.poison is not None:self.r[2]=self.poison
    def complete(self):
        self.run();assert not self.in_child and self.finished==(self.scenario=='live');return self
def observable(q):return q.memory,q.calls,q.observations,q.fp_events,q.fcsr,q.condition,q.r[16:24],q.r[28:30],q.r[30],q.f[20:]
def main():
    words=struct.unpack('>41I',(p.O/'original-dispatcher-func_151603FC.bin').read_bytes());programs=g.streams();seen=set();control_seen=set();child=set();counts=dict(live=0,expired=0,skip=0);executions=0
    for i in range(128):
        scenario='expired'if i%16==0 else'skip'if i%16==1 else'live';counts[scenario]+=1
        c=g.Case(hit=(0,1,0xffffffff)[i%3],mode=(0,1,255)[i//3%3],model=i%2,offset=i//2%2*64,seed=i,phase=(i&1)*8,mutation=i//2%64,rm=i//9%4)
        machines=[Machine(words,w,c,i,scenario,raw=side==1).complete()for side,w in enumerate(programs)];a,b,n=machines
        assert observable(a)==observable(b)==observable(n)and(a.r,a.f,a.hi,a.lo,a.trace)==(n.r,n.f,n.hi,n.lo,n.trace)
        seen|={pc for pc in a.visits if DISPATCH<=pc<DISPATCH+164};child|={pc for pc in a.visits if g.ENTRY<=pc<g.ENTRY+492};executions+=3
        released=any(t==RELEASE for t,_ in a.calls);assert released==(scenario=='expired')
        if scenario=='live':
            zero=Machine(words,programs[0],c,i,scenario,poison=0).complete();nonzero=Machine(words,programs[0],c,i,scenario,poison=0xffffffff).complete();assert any(t==RELEASE for t,_ in zero.calls)and not any(t==RELEASE for t,_ in nonzero.calls);assert observable(nonzero)==observable(a)
            assert g.read(zero.memory,g.MARK+4)==0x13579bdf and g.public(zero.memory,c)!=g.public(a.memory,c)
            control_seen|={pc for pc in zero.visits|nonzero.visits if DISPATCH<=pc<DISPATCH+164};executions+=2
    assert counts==dict(live=112,expired=8,skip=8)and child==set(range(g.ENTRY,g.ENTRY+492,4))-{g.ENTRY+115*4}
    row=dict(cases=128,executions=executions,callback_cases=112,expired_cases=8,skipped_callback_cases=8,original_dispatcher_words=41,positive_dispatcher_words_reached=len(seen),dispatcher_words_including_result_controls=len(seen|control_seen),callback='D_8008B0F0[8]',one_pointer_forwarded_argument_checked=True,original_child_words_reached=len(child),return_one_is_observed_and_keeps_owner=True,zero_result_controls_trigger_release=112,nonzero_result_controls_preserve_owner=112,actual_result_controls=[0,4294967295],complete_original_dispatcher_with_bounded_release=True,ray_provider_is_bounded_and_still_unmatched=True,all_child_buffers_public_mutations_saved_state_and_FP=True,normalized_literal_parent_child_state_and_accesses_equal=True,raw_abi_observables_equal=True,source_installed=False,matching_credit=0)
    (p.O/'caller-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
