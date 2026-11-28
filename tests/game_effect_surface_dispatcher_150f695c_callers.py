"""Original callback registration, argument window and both first V0 kills."""
from pathlib import Path
from tools.experiments import game_effect_surface_dispatcher_150f695c_packet as target_packet
from dataclasses import replace
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT;from tools.tests import game_effect_surface_dispatcher_150f695c_reference as cases
from tools.tests import game_effect_surface_dispatcher_150f695c_guest as guest
from tools.experiments import game_effect_surface_dispatcher_150f695c_objects as objects
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
PARENT=0x15134e48;TABLE=0x80089b38;WINDOW=0x1513514c;AFTER=0x15135180;EXIT=0x15135238
class Code(WindowCode):
 def __getitem__(self,pc):
  m=self.owner
  if pc==WINDOW:
   if m.entered_window:raise WindowBoundary
   m.entered_window=True
  if pc==cases.ENTRY and m.child_initial is None:m.child_initial=dict(m.memory)
  if pc==AFTER and m.child_exit is None:
   m.child_exit=dict(memory=dict(m.memory),fcsr=m.fcsr);m.r[2]=m.poison
  return super().__getitem__(pc)
def verify_return_kills(rom):
 # Exhaust the sole post-call branch: taken BC1TL executes its LB delay,
 # untaken annuls that delay and reaches a later LB. No old V0 read precedes it.
 pending=[AFTER];visited=set();kills=set()
 while pending:
  pc=pending.pop()
  if pc in visited:continue
  visited.add(pc);w=struct.unpack_from('>I',rom,pc-0x15000000+0x2d4b0)[0];op=w>>26;rs=w>>21&31;rt=w>>16&31
  if op in(32,33,35,36,37)and rt==2:kills.add(pc);continue
  reads=set()
  if op in(32,33,35,36,37,49):reads={rs}
  elif op in(40,41,43):reads={rs,rt}
  elif op in(57,61,53):reads={rs}
  elif op==17:
   if rs==8:
    assert rt==3 and pc==0x151351f0
    delay=struct.unpack_from('>I',rom,pc+4-0x15000000+0x2d4b0)[0];assert delay>>26==32 and delay>>16&31==2;kills.add(pc+4);pending.append(pc+8);continue
  elif op==0:
   assert w&63 in(0,37);reads={rs,rt}
  else:raise AssertionError(('Unqualified post-call opcode',hex(pc),hex(w)))
  assert 2 not in reads,('Old callback V0 read',hex(pc));pending.append(pc+4)
 assert kills=={0x151351f4,0x15135234};return sorted(kills),len(visited)
def main():
 target_packet.prepare()
 rom=(R/'conker/conker.us.bin').read_bytes();elf=(O/'baseline/conker/build/conker.us.elf').read_bytes();table=rom[0x22e5f8:0x22e61c];assert len(table)==36 and struct.unpack_from('>I',table,32)[0]==cases.ENTRY
 at=elf_slot_offset(elf,TABLE,36);assert elf[at:at+36]==table
 parent=rom[0x1622f8:0x16279c];assert len(parent)==1188;(O/'original-parent.bin').write_bytes(parent)
 at=elf_slot_offset(elf,PARENT,1188);assert elf[at:at+1188]==struct.pack('>3I',0x00001025,0x03e00008,0)+bytes(1176)
 kills,kill_words=verify_return_kills(rom)
 def words(pc,n):return list(struct.unpack_from('>%dI'%n,rom,pc-0x15000000+0x2d4b0))
 origin=words(0x151350a0,4);m=guest.Oracle(origin,cases.Case(),entry=0x151350a0,connected={0x151350b0:0});m.r[16]=cases.EMITTER;m.code=WindowCode(m.code,m);m.code.ends=(0x151350b0,)
 try:m.run();raise AssertionError('missing origin boundary')
 except WindowBoundary:pass
 assert m.r[17]==TABLE
 window=words(WINDOW,13);continuation=words(AFTER,(EXIT-AFTER)//4);retail=objects.original();raw=objects.bound(O/'selected-owner.o');visited=set();child_seen=[set(),set()];fixtures=0
 def machine(ws,c,remaining,poison,control=None):
  h=cases.STACK+c.phase;memory=cases.fixture(c)
  for i,b in enumerate(table):memory[TABLE+i]=b
  for p in(0x76000,0x76100):memory.update({p+i:(i*13+0xa5)&255 for i in range(16)})
  cases.put(memory,h+16,cases.bits(-99.));cases.put(memory,h+20,0xbad00000);cases.put(memory,h+0x78,0x76100);cases.put(memory,h+0x7c,0x76000);cases.put(memory,h+0xe0,cases.bits(1.))
  cases.put(memory,cases.EMITTER+0x70,cases.bits(remaining));memory[cases.EMITTER+0x47]=8;memory[cases.EMITTER+0x51]=0xff
  connected=dict(zip(range(cases.ENTRY,cases.ENTRY+412,4),ws));connected.update(zip(range(AFTER,EXIT,4),continuation));connected[EXIT]=0
  body=window[:]
  if control=='missing-emitter-home':body[9]=0
  if control=='missing-time-home':body[8]=0
  m=guest.Oracle(body,c,entry=WINDOW,connected=connected,memory=memory);m.poison=poison;m.entered_window=False;m.child_initial=None;m.child_exit=None
  # The generic entry constructor fills incoming argument homes. Poison them
  # afterward so only the original caller's two stores can repair them.
  cases.put(m.memory,h+16,cases.bits(-99.));cases.put(m.memory,h+20,0xbad00000);m.initial=dict(m.memory)
  m.r[2]=8;m.r[16]=cases.EMITTER;m.r[17]=TABLE;m.r[18]=h+0xd4;m.r[19]=h+0xc8;m.r[20]=0xffffffff
  m.f[20]=c.fraction;m.f[22]=cases.bits(1.);m.f[2]=cases.bits(.25);m.f[12]=cases.bits(.75)
  for i in(24,26,28,30):m.f[i]=cases.bits((i-20)*.125)
  m.before=m.r[:];m.before_f=m.f[:];m.code=Code(m.code,m);m.code.ends=(EXIT,)
  return m
 for mode,phase,pattern,remaining,rm in itertools.product((0,1,2,4,8,15),(0,8),range(3),(0.,4.),range(4)):
  c=cases.Case(seed=fixtures,caller=True,mode=mode,phase=phase,fcsr=rm,floats=(cases.bits(.1),cases.bits(.875 if pattern==0 else .125),cases.bits(.25 if pattern==1 else .75)));states=[]
  for k,ws in enumerate((retail,raw)):
   for poison in(0,0xffffffff,0x80000001):
    m=machine(ws,c,remaining,poison)
    try:m.run();raise AssertionError('missing post-call boundary')
    except WindowBoundary:pass
    expected,calls,steps,packet,fcsr=cases.reference(m.child_initial,c)
    assert m.calls[0]==(cases.ENTRY,(*cases.pointers(c),c.fraction,cases.EMITTER))and m.calls[1:]==calls
    assert m.observations[1:]==steps and m.emitted==packet
    assert cases.public(m.child_exit['memory'])==cases.public(expected)and m.child_exit['fcsr']==fcsr
    assert m.r[2]in(8,0xffffffff)and m.r[29]==cases.STACK+phase
    states.append((m.memory,m.r,m.f,m.fcsr,m.hi,m.lo,m.calls,m.events,m.trace,m.condition));visited.update(p for p in m.visits if WINDOW<=p<EXIT);child_seen[k].update(p for p in m.visits if cases.ENTRY<=p<cases.ENTRY+412)
  assert all(s==states[0]for s in states[1:]),('Return poison/raw continuation state',c,remaining);fixtures+=1
 controls=[]
 for name in('missing-emitter-home','missing-time-home'):
  c=cases.Case(caller=True);m=machine(raw,c,0.,0,name);rejected=False
  try:
   m.run()
  except WindowBoundary:rejected=m.calls[0]!=(cases.ENTRY,(*cases.pointers(c),c.fraction,cases.EMITTER))
  except AssertionError:rejected=True
  assert rejected,name;controls.append(name)
 assert all(len(s)==103 for s in child_seen)
 q=dict(callback_index=8,table_entries=9,table_pointer_VA='0x80089B58',table_pointer_ROM='0x22E618',original_parent_words_pinned=297,current_parent_C_still_placeholder=True,original_origin_words_executed=4,original_argument_window_words=13,post_call_words_executed=len(visited)-13,first_V0_kill_addresses=kills,post_call_V0_liveness_words_checked=kill_words,all_six_argument_words_and_delay_checked=True,all103_child_words_executed=True,fixtures=fixtures,connected_executions=fixtures*6,three_V0_poisons_ignored_through_first_overwrite=True,both_loop_and_exit_continuations_checked=True,complete_original_parent_execution_claimed=False,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
