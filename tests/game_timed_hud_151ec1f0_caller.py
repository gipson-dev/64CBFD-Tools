"""Complete original caller and original finalizer; image/overlay/text services bounded."""
from pathlib import Path
from dataclasses import replace
import json,struct,sys
from tools.experiments import game_timed_hud_151ec1f0_match as p
from tools.tests import game_timed_hud_151ec1f0_models as e
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
PARENT=0x151e84b0;OVERLAY=0x151ed1e0;COLOR=0x1504332c;TEXT=0x15042d94
TABLE=0x8008fff4;SELECTOR=0x800e0b94;SEGMENT=0x8003c8e0;MSG_TABLE=0x800e0bd8;STRINGS=0x70000
FIELDS=((0x80000300,4),(0x800be616,1),(0x8008fd90,1),(0x800be740,1),(0x800e0bd3,1))
def code(entry,end):
    rom=(p.R/'conker/conker.us.bin').read_bytes();return struct.unpack_from('>%dI'%((end-entry)//4),rom,entry-0x15000000+0x2d4b0)
FINISH_WORDS=code(e.FINISH,0x15096964);assert len(FINISH_WORDS)==12
PARENT_WORDS=code(PARENT,0x151e8620);assert len(PARENT_WORDS)==92
def fixture(c,index,null):
    m=e.fixture(c);e.put(m,TABLE,0);e.put(m,TABLE+8,0 if null else e.ENTRY);m[SELECTOR]=2;e.put(m,SEGMENT,0xdeadbeef);e.put(m,MSG_TABLE,STRINGS)
    for j in range(64):e.put(m,STRINGS+4*j,0x71000+32*j)
    values=(index%2,(index//2)%2,(index//4)%4,(0,1,15,16)[index//8%4],(0,1,2,255)[index//32%4])
    for(address,width),v in zip(FIELDS,values):e.put(m,address,v,width)
    return m
class Connected(e.Machine):
    def __init__(self,leaf,c,index,null,parent=True):
        helpers=dict(zip(range(e.FINISH,e.FINISH+48,4),FINISH_WORDS));initial=fixture(c,index,null)
        if parent:helpers.update(zip(range(e.ENTRY,e.ENTRY+4*len(leaf),4),leaf));body=PARENT_WORDS;entry=PARENT
        else:body=leaf;entry=e.ENTRY
        super().__init__(body,c,initial,entry=entry,connected=helpers);self.parent=parent;self.parent_calls=[];self.leaf_memory=None;self.leaf_input=None;self.overlay_output=None
    def record_call(self,t):
        if t in(e.ENTRY,OVERLAY,COLOR,TEXT):
            n=1 if t in(e.ENTRY,OVERLAY)else 4;args=tuple(map(e.U,self.arguments(n)));self.parent_calls.append((t,args));self.events.append(('CALL',t,args))
            if t==e.ENTRY:self.leaf_memory=dict(self.memory);self.leaf_input=args[0]
        else:super().record_call(t)
    def hook(self,t):
        if t==e.DRAW:return super().hook(t)
        assert t in(OVERLAY,COLOR,TEXT),'Original finish unexpectedly opaque'
        args=self.parent_calls[-1][1]
        if t==OVERLAY:
            value=args[0]
            if self.memory[e.FADE]:self.put(value,0xe7000000,4);self.put(value+4,0,4);value+=8
            self.overlay_output=value
        else:value=0xa5dead00
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=e.U(value)
def complete(q):return q.memory,q.r,q.f,q.hi,q.lo,q.calls,q.parent_calls,q.trace,q.current_pc,q.delay_of
def main():
    programs=e.streams();seen_parent=set();seen_finish=set();cases=0
    for i,original_case in enumerate(e.corpus()):
        c=replace(original_case,effects=original_case.effects&1)
        for null in(0,1):
            models=[Connected(w,c,i,null).run()for w in programs]
            if not null:
                expected=e.reference(c,models[0].leaf_memory,models[0].leaf_input);wanted=dict(expected['memory']);e.put(wanted,SEGMENT,0)
                for q in models:assert e.public(q.memory)==wanted and e.U(q.r[2])==expected['result']and q.calls==expected['calls'],(c,null,'Leaf contract under full parent')
            else:
                for q in models:assert not q.calls and e.U(q.r[2])==q.overlay_output
            common=lambda q:(e.public(q.memory),q.calls,q.parent_calls,e.U(q.r[2]))
            assert common(models[0])==common(models[1])and complete(models[0])==complete(models[2])
            for q in models:assert q.preserved()
            seen_parent|=models[0].visits&set(range(PARENT,PARENT+368,4));seen_finish|=models[0].visits&set(range(e.FINISH,e.FINISH+48,4));cases+=1
    missing=[hex(a)for a in range(PARENT,PARENT+368,4)if a not in seen_parent];assert set(missing)=={'0x151e8578','0x151e85b8'},missing
    assert len(seen_finish)==12
    original=struct.pack('>12I',*FINISH_WORDS);elf=(p.B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,e.FINISH,48)
    row=dict(cases=cases,executions=cases*3,complete_original_parent_words=92,reached_parent_words=len(seen_parent),unreachable_duplicated_parent_setup=missing,complete_original_finish_words=12,reached_finish_words=12,installed_finish_body_already_original=elf[at:at+48]==original,callback_table_index=2,callback_present_and_null_paths=True,scene_skips_timer_boundaries_buffer_overlap_and_counter_alias=True,pointer_argument_and_pointer_result_and_parent_result_cache=True,complete_public_memory_calls_and_preserved_registers_equal=True,normalized_every_physical_state_and_access_equal=True,image_overlay_color_and_text_services_typed_opaque=True,full_image_helper_or_hardware_or_gameplay_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (p.O/'caller-finish-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
