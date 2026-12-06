"""Original update dispatcher, ignored callback result and created-link cleanup."""
from pathlib import Path
from dataclasses import replace
import json,struct,sys
from tools.experiments import game_sequential_trail_emitter_151072bc_match as p;from tools.tests import game_sequential_trail_emitter_151072bc_models as g
from tools.tests.test_game_character_effect_pair import WindowCode
DISPATCH=p.SYMBOLS['func_15149264'];RETURN=DISPATCH+0x54;RELEASE=p.SYMBOLS['func_1516972C'];CLEAN=p.SYMBOLS['func_15107604']
class Code(WindowCode):
    def __getitem__(self,pc):
        if pc==RETURN and self.owner.in_child:self.owner.finish_child()
        return super().__getitem__(pc)

def initial(c,i):
    m=g.fixture(c);m[g.OWNER+16]=255;m[g.OWNER+17]=62;m[g.OWNER+13]=i&1;g.put(m,g.OWNER+14,-1 if i%13==0 else 30,2)
    g.put(m,p.SYMBOLS['D_800BE9E4'],i%7);g.put(m,0x8008a5e0,g.ENTRY);return m

class Machine(g.Machine):
    def __init__(self,words,body,c,i,poison=None,raw=False):
        self.in_child=False;self.finished=False;self.poison=poison;connected={g.ENTRY+4*j:w for j,w in enumerate(body)}
        super().__init__(words,c,raw=raw,memory=initial(c,i),entry=DISPATCH,arguments=(g.OWNER,),connected=connected)
        self.base_case=c;self.code=Code(self.code,self);self.code.ends=()
    def record_call(self,t):
        if t==g.ENTRY:
            assert not self.in_child and not self.finished;assert self.arguments(1)==(g.OWNER,)
            self.in_child=True;self.child_memory=dict(self.memory);self.child_r=self.r[:];self.child_f=self.f[:];self.child_events=len(self.fp_events);self.child_calls=len(self.calls);self.child_observations=len(self.observations)
            self.c=replace(self.base_case,entry_csr=self.fcsr);self.calls.append((t,(g.OWNER,)));self.events.append(('CALL',t,(g.OWNER,)));self.provider_count=0
        elif t==RELEASE:
            assert self.finished and not self.in_child and self.arguments(1)==(g.OWNER,);self.calls.append((t,(g.OWNER,)));self.events.append(('CALL',t,(g.OWNER,)))
        else:super().record_call(t)
    def hook(self,t):
        if t!=RELEASE:return super().hook(t)
        g.put(self.memory,g.MARK+4,0x13579bdf)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.r[2]=0xb1000000;self.hi,self.lo=0xa5000010,0xa5000011
    def finish_child(self):
        expected,calls,obs,events,csr=g.reference(self.child_memory,self.c,h=self.child_r[29])
        assert self.calls[self.child_calls+1:]==calls and self.observations[self.child_observations:]==obs
        assert g.public(self.memory,self.c)==g.public(expected,self.c)and self.fp_events[self.child_events:]==events and self.fcsr==csr
        assert self.r[29]==self.child_r[29]and self.r[16:24]==self.child_r[16:24]and self.r[28:]==self.child_r[28:]and self.f[20:]==self.child_f[20:]
        self.in_child=False;self.finished=True
        if self.poison is not None:self.r[2]=self.poison
    def complete(self):
        self.run();assert self.finished and not self.in_child;return self

def observable(q):return q.memory,q.calls,q.observations,q.fp_events,q.fcsr,q.condition,q.r[16:24],q.r[28:30],q.r[30],q.f[20:]

def main():
    programs=g.streams();original=(p.O/'original-dispatcher-func_15149264.bin').read_bytes();words=struct.unpack('>45I',original);cleanblob=(p.O/'original-consumer-func_15107604.bin').read_bytes();cleanwords=struct.unpack('>6I',cleanblob);seen=set();child=set();releases=cleanups=0
    for i in range(128):
        c=g.Case(active=i%7==0,count=(0,1,2,5)[i%4],index=i//4%4,allocated=i%5!=0,seed=i,phase=(i&1)*8,mutation=i//2%64,rm=i//9%4)
        machines=[Machine(words,w,c,i,raw=side==1).complete()for side,w in enumerate(programs)];a,b,n=machines
        assert observable(a)==observable(b)==observable(n)and(a.r,a.f,a.hi,a.lo,a.trace)==(n.r,n.f,n.hi,n.lo,n.trace)
        for poison in(0,0xffffffff):assert observable(Machine(words,programs[0],c,i,poison).complete())==observable(a)
        seen|={pc for pc in a.visits if DISPATCH<=pc<DISPATCH+180};child|={pc for pc in a.visits if g.ENTRY<=pc<g.ENTRY+840};releases+=int(any(t==RELEASE for t,_ in a.calls))
        if any(t==g.COPY for t,_ in a.calls):
            expected=dict(a.memory);g.put(expected,g.OWNER+48,0)
            q=g.Machine(cleanwords,c,memory=a.memory,entry=CLEAN,arguments=(g.RECORD,)).run();assert g.public(q.memory,c)==g.public(expected,c);cleanups+=1
    assert releases and cleanups
    row=dict(cases=128,executions=640,original_dispatcher_words=45,dispatcher_words_reached=len(seen),callback='D_8008A4E8[62]',original_one_pointer_argument_checked=True,original_child_words_reached=len(child),ignored_result_poison=[0,4294967295],all_child_packets_public_mutations_saved_state_and_FP=True,post_callback_timer_and_release_paths=True,release_provider_is_bounded=True,release_cases=releases,actual_six_word_created_link_cleanup_executions=cleanups,all_destructor_registry_branches_claimed=False,normalized_literal_parent_child_memory_registers_accesses_equal=True,raw_finite_observables_equal=True,source_installed=False,matching_credit=0)
    (p.O/'caller-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
