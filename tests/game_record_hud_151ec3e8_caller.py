"""Complete original incoming dispatcher, callback slots and overflow acceptance."""
from pathlib import Path
from dataclasses import replace
import json,struct,sys
from tools.experiments import game_record_hud_151ec3e8_match as p
from tools.tests import game_record_hud_151ec3e8_models as e
PARENT=0x151e8620;TABLE=0x8008ffc0;SELECTOR=0x800e0b94;SEGMENT=0x8003c8e0;PAGE=0x800be9c0;BASES=0x800be9c8;CAPACITY=0x800beba4;CLEAN=0x80090058;HALF=0x800e0c78
rom=(p.R/'conker/conker.us.bin').read_bytes();PARENT_WORDS=struct.unpack_from('>49I',rom,PARENT-0x15000000+0x2d4b0)
def extra_effect(m,c,t):
    if c.effects&8:m[SELECTOR]=0;m[PAGE]^=1;e.put(m,CAPACITY,(0,1,255,0xffffffff)[c.seed%4])
def fixture(c,null,leaf):
    m=e.fixture(c)
    for base,n in((TABLE,16),(SELECTOR,1),(SEGMENT,4),(PAGE,1),(BASES,8),(CAPACITY,4),(HALF,2)):m.update({base+j:0xa5 for j in range(n)})
    e.put(m,TABLE,0);e.put(m,TABLE+12,0 if null else leaf);m[SELECTOR]=0 if null and c.seed&1 else 3;e.put(m,SEGMENT,0xdeadbeef);m[PAGE]=c.seed&1;e.put(m,BASES,e.BUFFERS[0]);e.put(m,BASES+4,e.BUFFERS[1]);e.put(m,CAPACITY,(0,1,31,128,0x7fffffff,0xffffffff)[c.seed%6]);return m
class Connected(e.Machine):
    def __init__(self,words,c,null,raw=False):
        leaf=e.RAW_ENTRY if raw else e.ENTRY;helpers=dict(zip(range(leaf,leaf+4*len(words),4),words));super().__init__(PARENT_WORDS,c,fixture(c,null,leaf),entry=PARENT,connected=helpers);self.leaf=leaf;self.parent_calls=[];self.leaf_initial=None;self.leaf_argument=None;self.leaf_csr=None
    def record_call(self,t):
        if t==self.leaf:
            args=tuple(map(e.U,self.arguments(1)));self.parent_calls.append((e.ENTRY,args));self.events.append(('CALLBACK',e.ENTRY,args));self.leaf_initial=dict(self.memory);self.leaf_argument=args[0];self.leaf_csr=self.fcsr
        else:super().record_call(t)
    def hook(self,t):
        super().hook(t);extra_effect(self.memory,self.c,t)
def expected_parent(q,c,null):
    if null:m=dict(q.initial);cursor=c.pointer;calls=[];observations=[];csr=c.fcsr
    else:
        leaf=e.reference(c,q.leaf_initial,q.leaf_argument,q.leaf_csr,extra_effect);m=dict(leaf['memory']);cursor=leaf['result'];calls=leaf['calls'];observations=leaf['observations'];csr=leaf['fcsr']
    if m[SELECTOR]!=0:e.put(m,CLEAN,0);e.put(m,HALF,0,2)
    e.put(m,SEGMENT,0);base=e.read(m,BASES+4*m[PAGE]);length=e.signed(e.U(cursor-base))>>3;result=c.pointer if e.signed(e.read(m,CAPACITY))<length else cursor
    return dict(memory=e.public(m),calls=calls,observations=observations,fcsr=csr,result=result)
def main():
    streams=e.streams();seen=set();count=0;overflow=0
    for index,case in enumerate(e.corpus()):
        c=replace(case,effects=case.effects|(8 if index&1 else 0))
        for null in(0,1):
            ms=[Connected(w,c,null,raw=i==1).run()for i,w in enumerate(streams)]
            for i,q in enumerate(ms):
                want=expected_parent(q,c,null);got=q.observable();different=[k for k,v in got.items()if v!=want[k]];assert not different and q.preserved(),(index,null,i,different);assert q.parent_calls==([]if null else[(e.ENTRY,(c.pointer,))])
            a,b=ms[0],ms[2];assert(a.memory,a.r,a.f,a.fcsr,a.condition,a.hi,a.lo,a.trace,a.calls,a.parent_calls)==(b.memory,b.r,b.f,b.fcsr,b.condition,b.hi,b.lo,b.trace,b.calls,b.parent_calls);seen|=a.visits&set(range(PARENT,PARENT+196,4));count+=1
    missing=[hex(at)for at in range(PARENT,PARENT+196,4)if at not in seen];assert missing==['0x151e86d8'],missing
    row=dict(cases=count,executions=count*3,complete_original_parent_words=49,reached_parent_words=len(seen),unreachable_duplicated_parent_return=missing,callback_index=3,callback_present_and_null_and_mode_zero_paths=True,callback_mutates_live_selector_page_and_capacity=True,all_overflow_acceptance_paths_and_cleanup_branches=True,pointer_argument_and_result_and_parent_saved_original_pointer_qualified=True,complete_public_memory_calls_FP_observations_and_saved_registers_equal=True,normalized_every_physical_state_and_access_equal=True,raw_body_runs_at_separate_same_JAL_segment_address=hex(e.RAW_ENTRY),all_four_render_services_typed_opaque=True,original_callee_bodies_or_hardware_or_gameplay_acceptance_claimed=False,source_installed=False,matching_credit=0);(p.O/'caller-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
