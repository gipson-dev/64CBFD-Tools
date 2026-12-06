"""Complete original render dispatcher, typed forwarding and observed drawing-result controls."""
from pathlib import Path
from dataclasses import replace
import json,struct,sys
from tools.experiments import game_vertex_texture_projection_15109120_match as p;from tools.tests import game_vertex_texture_projection_15109120_models as g
from tools.tests.test_game_character_effect_pair import WindowCode
DISPATCH=p.SYMBOLS['func_1513B83C'];RETURN=0x1513b8c4;REGISTRY=0x80089c38;DISPLAY=0x260000
class Code(WindowCode):
    def __getitem__(self,pc):
        if pc==RETURN and self.owner.in_child:self.owner.finish_child()
        return super().__getitem__(pc)
def initial(c,i,scenario):
    m=g.fixture(c);m[g.OWNER+16]=2 if scenario=='filtered'or i%8==7 else 0;m[g.OWNER+18]=255 if scenario=='skip'else 4;m[g.OWNER+73]=0 if scenario=='filtered'else 1<<g.view(c);g.put(m,REGISTRY,p.ENTRY)
    m.update({DISPLAY+j:(j*29+i*7+90)&255 for j in range(-16,128)});return m
class Machine(g.Machine):
    def __init__(self,words,body,c,i,scenario,poison=None,raw=False):
        self.in_child=False;self.finished=False;self.poison=poison;self.scenario=scenario;connected={p.ENTRY+4*j:w for j,w in enumerate(body)}
        super().__init__(words,c,raw=raw,memory=initial(c,i,scenario),entry=DISPATCH,arguments=(DISPLAY,g.OWNER,g.U(c.view)),connected=connected)
        self.base_case=c;self.code=Code(self.code,self);self.code.ends=()
    def record_call(self,t):
        if t==p.ENTRY:
            assert self.scenario=='live'and not self.in_child and not self.finished and self.arguments(2)==(g.OWNER,g.U(g.view(self.c)))
            self.in_child=True;self.child_memory=dict(self.memory);self.child_r=self.r[:];self.child_f=self.f[:];self.child_calls=len(self.calls);self.child_observations=len(self.observations)
            self.c=replace(self.base_case,entry_csr=self.fcsr);self.frame=self.r[29]-264;self.calls.append((t,(g.OWNER,g.U(g.view(self.c)))));self.events.append(('CALL',t,(g.OWNER,g.U(g.view(self.c)))));self.provider_count=0
        else:super().record_call(t)
    def finish_child(self):
        expected,calls,obs,events,csr,value=g.reference(self.child_memory,self.c,h=self.child_r[29])
        assert self.calls[self.child_calls+1:]==calls and self.observations[self.child_observations:]==obs
        assert g.public(self.memory,self.c)==g.public(expected,self.c)and self.fcsr==csr and self.r[2]==value==1
        assert self.r[29]==self.child_r[29]and self.r[16:24]==self.child_r[16:24]and self.r[28:]==self.child_r[28:]and self.f[20:]==self.child_f[20:]
        self.in_child=False;self.finished=True
        if self.poison is not None:self.r[2]=self.poison
    def complete(self):
        self.run();assert not self.in_child and self.finished==(self.scenario=='live')
        expected=g.reference(self.initial,self.base_case,h=g.home(self.base_case)-32)[0]if self.finished else dict(self.initial)
        draw=self.scenario!='filtered'and not(self.finished and self.poison==0)
        if draw:
            values=(0xda380003,g.OWNER+120+(expected[g.BANK]<<6),0xdb060004,g.read(expected,g.OWNER+88+(expected[g.BANK]<<4)+4*g.view(self.base_case)),0xde000000,g.read(expected,g.OWNER+84))
            for j,value in enumerate(values):g.put(expected,DISPLAY+4*j,value)
        assert g.public(self.memory,self.c)==g.public(expected,self.c)and self.r[2]==DISPLAY+(24 if draw else 0)
        assert self.r[29]==g.home(self.base_case)and self.r[16:24]==self.before[16:24]and self.r[28:]==self.before[28:]and self.f[20:]==self.before_f[20:]
        return self
def observable(q):return q.memory,q.calls,q.observations,q.fcsr,q.condition,q.r[2],q.r[16:24],q.r[28:30],q.r[30],q.f[20:]
def main():
    words=struct.unpack('>75I',(p.O/'original-dispatcher-func_1513B83C.bin').read_bytes());programs=g.streams();seen=set();control_seen=set();child=set();counts=dict(live=0,skip=0,filtered=0);executions=0
    corpus=list(g.corpus())
    for i in range(128):
        scenario='skip'if i%8==5 else'filtered'if i%8==6 else'live';counts[scenario]+=1;c=replace(corpus[i],mutation=(i*5)%512)
        machines=[Machine(words,w,c,i,scenario,raw=side==1).complete()for side,w in enumerate(programs)];a,b,n=machines
        assert observable(a)==observable(b)==observable(n)and(a.r,a.f,a.hi,a.lo,a.trace)==(n.r,n.f,n.hi,n.lo,n.trace)
        seen|={pc for pc in a.visits if DISPATCH<=pc<DISPATCH+300};child|={pc for pc in a.visits if p.ENTRY<=pc<p.ENTRY+740};executions+=3
        if scenario=='live':
            zero=Machine(words,programs[0],c,i,scenario,poison=0).complete();nonzero=Machine(words,programs[0],c,i,scenario,poison=0xffffffff).complete()
            assert zero.r[2]==DISPLAY and nonzero.r[2]==DISPLAY+24 and observable(nonzero)==observable(a)
            control_seen|={pc for pc in zero.visits|nonzero.visits if DISPATCH<=pc<DISPATCH+300};executions+=2
    assert counts==dict(live=96,skip=16,filtered=16)and child==set(range(p.ENTRY,p.ENTRY+740,4))-{p.ENTRY+105*4}
    row=dict(cases=128,executions=executions,callback_cases=96,skipped_callback_cases=16,view_filtered_cases=16,original_dispatcher_words=75,positive_dispatcher_words_reached=len(seen),dispatcher_words_including_result_controls=len(seen|control_seen),callback='D_80089C28[4]',resource_and_signed16_view_forwarding_checked=True,original_child_words_reached=len(child),three_exact_graphics_commands_and_returned_cursor_checked=True,zero_result_controls_suppress_drawing=96,nonzero_result_controls_enable_drawing=96,actual_result_controls=[0,4294967295],complete_original_dispatcher_with_bounded_target_providers=True,all_child_buffers_public_mutations_saved_state_and_FP=True,normalized_literal_parent_child_state_and_accesses_equal=True,raw_abi_observables_equal=True,source_installed=False,matching_credit=0)
    (p.O/'caller-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
