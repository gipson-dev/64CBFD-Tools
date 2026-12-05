"""Complete original 100-word dispatcher, actual second-table slot11 and result consumer."""
from pathlib import Path
from dataclasses import replace
import itertools,json,struct,sys
from tools.experiments import game_actor_trail_update_151b65d4_match as p
from tools.tests import game_actor_trail_update_151b65d4_models as g
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
PARENT,RETURN,FREE,TABLE,TIMER=0x15147740,0x15147828,0x1516972c,0x8008a23c,0x800be9e4
ROM=(p.R/'conker/conker.us.bin').read_bytes();BODY=struct.unpack_from('>100I',ROM,0x174bf0);TABLE_BYTES=ROM[0x22ecfc:0x22ed44];assert int.from_bytes(TABLE_BYTES[44:48],'big')==g.ENTRY
S16=lambda v:((v&65535)^32768)-32768
class Connected(g.Machine):
    def __init__(self,words,c,selector,flags,lifetime,delta,poison=False):
        memory=g.fixture(c);memory.update({TABLE+i:b for i,b in enumerate(TABLE_BYTES)});memory[g.OWNER+47]=0;memory[g.OWNER+48]=selector;memory[g.OWNER+36]=255;g.put(memory,g.OWNER+30,flags,2);g.put(memory,g.OWNER+28,lifetime,2);g.put(memory,TIMER,delta)
        self.parent_case=c;self.pending=False;self.children=[];self.free_calls=[];self.child_raw=False;self.poison=poison;self.expected_child=selector==11 and not(flags&1 and S16(lifetime-delta)<0);self.expected_free=selector>=18 or bool(flags&1 and S16(lifetime-delta)<0)or bool(self.expected_child and poison)
        super().__init__(BODY,c,memory=memory,entry=PARENT,args=(g.OWNER,),connected=dict(zip(range(g.ENTRY,g.ENTRY+4*len(words),4),words)))
    def execute(self,w):
        if self.pending and self.current_pc==RETURN:
            self.children.append(dict(case=self.c,initial=self.child_initial,final=dict(self.memory),calls=list(self.calls),observations=list(self.observations),fp_ops=list(self.fp_ops),frame=self.frame(),fcsr=self.fcsr,result=self.r[2]));self.pending=False;self.c=self.parent_case;self.raw=False
            if self.poison:self.r[2]=0
        super().execute(w)
    def record_call(self,t):
        if t==g.ENTRY:
            assert not self.pending and self.r[4]==g.OWNER;self.c=replace(self.parent_case,phase=self.r[29]-g.STACK);self.raw=self.child_raw
            if self.child_raw:
                base=g.home(self.c)-184
                for a,b,n in((132,148,12),(72,76,4),(80,84,4)):
                    x,y=g.data(self.memory,base+a,n),g.data(self.memory,base+b,n)
                    for j in range(n):self.memory[base+a+j]=y[j];self.memory[base+b+j]=x[j]
            self.child_initial=dict(self.memory);self.pending=True;return
        if t==FREE:self.free_calls.append((t,(self.r[4],)));return
        assert self.pending;super().record_call(t)
    def hook(self,t):
        if t!=FREE:return super().hook(t)
        g.put(self.memory,g.MARK,g.read(self.memory,g.MARK)+1)
        for j in range(4):self.put(self.r[29]+4*j,0xb6000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa6000000+j
        self.f[:20]=[0xa6000000+j for j in range(20)];self.hi,self.lo=0xa6000010,0xa6000011
    def verify(self):
        assert not self.pending and len(self.children)==int(self.expected_child)
        if self.children:
            child=self.children[0];expected,ops,calls,obs,csr,_,_=g.reference(child['initial'],child['case']);assert child['result']==1 and child['calls']==calls and child['observations']==obs and child['fp_ops']==ops and child['fcsr']==csr;assert g.public(child['final'],child['case'])==g.public(expected,child['case'])
        assert self.free_calls==([(FREE,(g.OWNER,))]if self.expected_free else[])
        assert self.r[29]==g.home(self.parent_case)and self.r[16:24]==self.before[16:24]and self.r[28:]==self.before[28:]and self.f[20:]==self.before_f[20:];return self
def main():
    before=(p.B/'conker/build/conker.us.elf').read_bytes();a=elf_slot_offset(before,PARENT,400);assert before[a:a+400]==struct.pack('>100I',*BODY);a=elf_slot_offset(before,TABLE,72);assert before[a:a+72]==TABLE_BYTES;programs=g.streams();count=children=0;seen=set()
    for j,(selector,flags,lifetime,delta)in enumerate(itertools.product((0,11,18,255),(0,1,8,9,16,17,24,25),(-1,0,10),(-1,0,1))):
        c=g.Case(active=j%3,capacity=(1,2,3,4,7,8,10,12)[j%8],head=0,tail=0,count=0,mutation=j%4,rm=j%4,phase=(j&1)*8,seed=j%16,fraction=g.bits(2.25));ms=[]
        for side,w in enumerate(programs):
            m=Connected(w,c,selector,flags,lifetime,delta);m.child_raw=side==1;m.run().verify();ms.append(m)
        a,b,n=ms;assert(a.free_calls,g.public(a.memory,c),a.fcsr,a.calls,a.observations,a.fp_ops)==(b.free_calls,g.public(b.memory,c),b.fcsr,b.calls,b.observations,b.fp_ops)
        if a.children:assert a.children[0]['frame']==b.children[0]['frame']
        assert(a.memory,a.r,a.f,a.fcsr,a.trace)==(n.memory,n.r,n.f,n.fcsr,n.trace);seen|=a.visits&set(range(PARENT,PARENT+400,4));count+=1;children+=len(a.children)
    control=Connected(programs[0],g.Case(),11,0,10,1,poison=True).run().verify();assert control.children and control.free_calls
    row=dict(parent_words_pinned=100,parent_frame=32,parent_linked_byte_exact=True,cases=count,executions=count*3,connected_children_per_stream=children,parent_words_reached=len(seen),whole_parent_path_coverage_claim=False,actual_unsigned_second_selector11_table_and_JALR=True,second_callback_return_one_does_not_expire_owner=True,helper_effects_and_loop_and_all_child_memory_and_FP_reference_equal=True,raw_mapped_child_frames_equal=True,normalized_literal_parent_child_states_equal=True,third_callback_disabled_or_minus_one_only=True,first_callback_selector_zero_only=True,effective_zero_return_consumer_control=True,expiration_helper_typed_opaque=True,source_installed=False,matching_credit=0);(p.O/'caller-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
