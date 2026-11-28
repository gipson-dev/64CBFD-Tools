"""Execute the complete retained dispatcher, callback and lifetime reloads."""
from pathlib import Path
from tools.experiments import game_linked_attachments_update_150f6178_packet as target_packet
from dataclasses import replace
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT;from tools.tests import game_linked_attachments_update_150f6178_reference as g
from tools.tests import game_linked_attachments_update_150f6178_guest as guest_full
from tools.experiments import game_linked_attachments_update_150f6178_objects as objects
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.test_game_character_effect_pair import WindowCode
PARENT,AFTER,TABLE,FREE,DESTRUCTOR,TICKS=0x15149264,0x151492b8,0x8008a4e8,0x1516972c,0x17400000,0x800be9e4
class Code(WindowCode):
 def __getitem__(self,pc):
  if pc==AFTER:self.owner.r[2]=self.owner.poison;self.owner.return_hits+=1
  return super().__getitem__(pc)
class Oracle(g.Oracle):
 def __init__(self,ws,c,child,initial,poison,reset):
  connected=dict(zip(range(g.ENTRY,g.ENTRY+len(child)*4,4),child));super().__init__(ws,c,entry=PARENT,connected=connected,memory=initial);self.target_frame=104;self.poison=poison;self.reset=reset;self.return_hits=0;self.code=Code(self.code,self);self.code.ends=()
 def record_call(self,t):
  if t in(g.ENTRY,FREE,DESTRUCTOR):self.calls.append((t,tuple(self.arguments(1))));return
  super().record_call(t)
 def hook(self,t):
  if t==g.HELPER:return super().hook(t)
  assert t in(FREE,DESTRUCTOR)
  if t==FREE:g.put(self.memory,g.RECORD,0xdeadf00d)
  if t==DESTRUCTOR and self.reset:g.put(self.memory,g.RECORD+14,0,2)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
def signed16(n):return((n&65535)^32768)-32768
def main():
 target_packet.prepare()
 rom=(R/'conker/conker.us.bin').read_bytes();elf=(O/'baseline/conker/build/conker.us.elf').read_bytes();parent=list(struct.unpack_from('>45I',rom,0x176714));at=elf_slot_offset(elf,PARENT,180);assert elf[at:at+180]==rom[0x176714:0x1767c8];(O/'original-parent.bin').write_bytes(rom[0x176714:0x1767c8]);assert parent[(AFTER-PARENT)//4:(AFTER-PARENT)//4+2]==[0x8fa40018,0x8482000e]
 table=rom[0x22efa8:0x22f130];assert len(table)==392 and struct.unpack_from('>I',table,84*4)[0]==g.ENTRY;at=elf_slot_offset(elf,TABLE,392);assert elf[at:at+392]==table
 retail=objects.original();normalized=objects.bound(O/'pad-screen/selected-generic.o');raw=objects.bound(O/'selected-owner.o');assert retail==normalized;cases=0;executions=0;seen=set();controls=[]
 inputs=[g.Case(),g.Case(active=0),g.Case(match=0),g.Case(matrix=0),g.Case(flags=2,children=0),g.Case(mode=31,alias=1,phase=8),g.Case(alias=2,values=(g.FIRST,g.SECOND,g.RENDER)),g.Case(alias=3,values=(g.RENDER2,g.bits(2.),g.bits(3.)))]
 for c,flags,lifetime,delta,dtor,reset in itertools.product(inputs,(0xa4,0xa5),(-1,0,32767),(0,0xffffffff),(-1,0),(False,True)):
  initial=g.fixture(c);initial.update({TABLE+i:v for i,v in enumerate(table)});initial[g.RECORD+13]=flags;initial[g.RECORD+16]=dtor&255;initial[g.RECORD+17]=84;g.put(initial,g.RECORD+14,lifetime,2);g.put(initial,TICKS,delta);g.put(initial,0x8008a4c0,DESTRUCTOR)
  adjusted=dict(initial)
  if flags&1:g.put(adjusted,g.RECORD+14,(lifetime-delta)&65535,2)
  expected,helper_calls,fcsr=g.reference(adjusted,c);extra=[]
  if signed16(g.read(expected,g.RECORD+14,2))<0 and dtor!=-1:
   extra.append(DESTRUCTOR)
   if reset:g.put(expected,g.RECORD+14,0,2)
  if signed16(g.read(expected,g.RECORD+14,2))<0:extra.append(FREE);g.put(expected,g.RECORD,0xdeadf00d)
  expected_calls=[(g.ENTRY,(g.RECORD,)),*[(g.HELPER,None)for _ in helper_calls],*[(t,(g.RECORD,))for t in extra]];models=[];fp_models=[]
  for label,child in(('retail',retail),('normalized',normalized),('raw',raw)):
   for poison in(0,0xffffffff,0x80000001):
    m=Oracle(parent,c,child,initial,poison,reset).run();assert g.public(m.memory)==expected and m.canonical==helper_calls and m.fcsr==fcsr
    assert len(m.calls)==len(expected_calls)
    for (t,args),(wanted,wa)in zip(m.calls,expected_calls):assert t==wanted and(wa is None or args==wa)
    assert m.return_hits==1 and m.r[29]==g.STACK+c.phase;assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:];fp_models.append((m.f,m.fcsr,m.hi,m.lo));seen.update(p for p in m.visits if PARENT<=p<PARENT+180);executions+=1
    if label!='raw':models.append(guest_full.state(m))
   # Raw scratch registers can differ; preserved ABI/public state are checked.
  assert all(v==models[0]for v in models[1:])and all(v==fp_models[0]for v in fp_models[1:]);cases+=1
 assert seen==set(range(PARENT,PARENT+180,4))
 c=g.Case(active=0);initial=g.fixture(c);initial.update({TABLE+i:v for i,v in enumerate(table)});initial[g.RECORD+13]=0xa4;initial[g.RECORD+16]=255;initial[g.RECORD+17]=84;g.put(initial,TICKS,0);g.put(initial,0x8008a4c0,DESTRUCTOR);expected=g.reference(initial,c)[0];g.put(expected,g.RECORD,0xdeadf00d)
 bad=parent[:];bad[(0x151492b0-PARENT)//4]=0;m=Oracle(bad,c,retail,initial,0,False).run();assert g.public(m.memory)!=expected and m.return_hits==1;controls.append('missing-callback-JALR')
 q=dict(callback_table='D_8008A4E8',callback_index=84,table_entries=98,table_VA=hex(TABLE),pointer_VA='0x8008A638',pointer_ROM='0x22F0F8',original_parent_words=45,retained_parent_literal_equal=True,all45_parent_words_visited=True,complete_original_parent_execution=True,cases=cases,connected_executions=executions,three_return_poison_values_ignored=True,two_post_callback_words_discard_V0=True,signed16_timer_wrapping_and_live_rechecks=True,optional_destructor_and_free_bounded=True,normalized_literal_full_parent_states_equal=True,raw_public_FP_and_ABI_checked=True,raw_literal_full_scratch_state_claimed=False,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
