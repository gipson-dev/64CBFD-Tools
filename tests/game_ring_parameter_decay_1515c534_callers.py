"""Complete original outer dispatcher, actual second-table selector8."""
from dataclasses import replace
from pathlib import Path
from tools.experiments import game_ring_parameter_decay_1515c534_packet as target_packet
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_ring_parameter_decay_1515c534_reference as g
from tools.experiments.game_ring_parameter_decay_1515c534_programs import streams, ENTRY
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
PARENT=0x15147740;FREE=0x1516972c;TABLE=0x8008a23c;TIMER=0x800be9e4
class ReturnCode(dict):
    def __getitem__(self,pc):
        if self.owner.pending and pc==0x15147828:self.owner.child_return()
        return super().__getitem__(pc)
class Connected(g.Oracle):
    def __init__(self,parent,leaf,c,selector=8,flags=0,lifetime=10,delta=1,poison=None,invert=False):
        memory=g.fixture(c);memory[g.ACTOR+0x2f]=0;memory[g.ACTOR+0x30]=selector;memory[g.ACTOR+0x24]=255
        g.put(memory,g.ACTOR+0x1e,flags,2);g.put(memory,g.ACTOR+0x1c,lifetime&65535,2);g.put(memory,TIMER,delta,4)
        memory.update({TABLE+i:v for i,v in enumerate((O/'outer-table-original.bin').read_bytes())})
        super().__init__(parent,c,memory=memory,entry=PARENT,connected=dict(zip(range(ENTRY,ENTRY+448,4),leaf)),arguments=(g.ACTOR,))
        self.outer=c;self.pending=False;self.expected=None;self.child_checks=0;self.post_calls=[];self.poison=poison;self.code=ReturnCode(self.code);self.code.owner=self
        if invert:self.code[0x1514782c]=0x10400002
        signed16=lambda v:((v&65535)^32768)-32768
        expired=bool(flags&1 and signed16(lifetime-delta)<0);self.expected_children=int(selector==8 and not expired)
        self.expected_free=selector>=18 or expired;self.observed_result=None
    def record_call(self,t):
        if t==ENTRY:
            assert tuple(self.arguments(1))==(g.ACTOR,);self.pending=True;self.expected=g.reference(self.memory,replace(self.c,phase=self.c.phase-32));self.fp_start=len(self.fp);self.calls_start=len(self.calls);return
        if t==FREE:self.post_calls.append((t,tuple(self.arguments(1))));return
        super().record_call(t)
    def child_return(self):
        assert self.expected is not None;q=self.expected
        actual=(g.public(self.memory),self.fp[self.fp_start:],self.fcsr,self.r[2],self.calls[self.calls_start:]);wanted=tuple(q[n]for n in('public','ops','fcsr','result','calls'))
        assert actual==wanted,(self.c,[a==b for a,b in zip(actual,wanted)])
        self.observed_result=self.r[2];self.pending=False;self.child_checks+=1
        if self.poison is not None:self.r[2]=self.poison
    def hook(self,t):
        if t!=FREE:return super().hook(t)
        for i in range(4):self.put(self.r[29]+4*i,0xb6000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa6000000+i
        self.f[:20]=[0x3e000000+i for i in range(20)];self.hi,self.lo=0xa6000010,0xa6000011
    def verify(self):
        assert not self.pending and self.child_checks==self.expected_children
        free=self.expected_free or bool(self.expected_children and self.observed_result==0)
        assert self.post_calls==([(FREE,(g.ACTOR,))]if free else[]),(self.post_calls,free)
        assert all(self.r[i]==self.initial_gpr[i]for i in(*range(16,24),28,29,30,31))and self.f[20:]==self.initial_fpr[20:];return self
def main():
    target_packet.prepare()
    blob=(O/'func_15147740-original.bin').read_bytes();parent=struct.unpack('>100I',blob);before=(O/'baseline/conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(before,PARENT,len(blob));assert before[at:at+len(blob)]==blob
    count=children=0;ws=streams()
    for selector,flags,lifetime,delta,result,rm in itertools.product((0,8,18,255),(0,1,16,17),(-1,10),(0,1,4),(0,1,0x80000000,0xffffffff),range(4)):
        c=g.Case(callback=0,result=result,fcsr=rm);ms=[Connected(parent,w,c,selector,flags,lifetime,delta).run().verify()for w in ws];a,b,d=ms
        assert a.memory==b.memory and g.abi(a)==g.abi(b)and a.post_calls==b.post_calls
        assert g.literal(a)==g.literal(d)and a.post_calls==d.post_calls;count+=1;children+=a.child_checks
    controls=[]
    for label,result,kwargs,expected in [('force-zero',1,dict(poison=0),True),('force-one',0,dict(poison=1),False),('invert-zero-test',1,dict(invert=True),True)]:
        m=Connected(parent,ws[0],g.Case(callback=0,result=result),**kwargs).run();assert bool(m.post_calls)==expected;controls.append(dict(control=label,retirement_decision_changed=True))
    q=dict(cases=count,executions=count*3,streams=3,connected_children_per_stream=children,parent_words=100,parent_frame=32,second_table_selector=8,
      actual_two_pointer_inner_callbacks_and_full_word_outer_result=True,parent_linked_byte_exact=True,opaque_retirement_helper=True,all_paths_with_first_selector_zero_third_disabled=True,
      effective_controls=controls,no_parent_matching_credit=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'callers.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
