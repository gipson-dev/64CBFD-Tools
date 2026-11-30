from tools.experiments import game_actor_timed_motion_150e0be0_packet as target_packet
"""Actual kind-16 callback load, skip gate and void result boundary."""
import json,struct
from tools.tests import game_actor_timed_motion_150e0be0_guest as g
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
O=g.O;TABLE=0x80086014;WINDOW=0x1504AB00;STOP=0x1504AB38
class StopCode(WindowCode):
 ends=(STOP,)
 def __getitem__(self,pc):
  if pc==STOP:raise WindowBoundary
  return super().__getitem__(pc)
class Caller(g.Machine):
 def __init__(self,words,c,skip=0,null=0,window=None):
  mem=g.fixture(c);g.put(mem,g.actor(c),16);g.put(mem,g.actor(c)+0x25C,skip)
  for i in range(256):mem[TABLE+i]=0
  g.put(mem,TABLE+64,0 if null else g.ENTRY)
  rom=(g.R/'conker/conker.us.bin').read_bytes();window=list(struct.unpack_from('>14I',rom,0x77FB0))if window is None else window
  super().__init__(window,c,memory=mem,entry=WINDOW,connected=dict(zip(range(g.ENTRY,g.ENTRY+424,4),words)));self.r[16]=g.actor(c);self.entered=[];self.code=StopCode(self.code,self)
 def record_call(self,t):
  if t==g.ENTRY:self.entered.append(tuple(self.arguments(1)));return
  super().record_call(t)
 def finish(self,skip,null):
  try:self.run();raise AssertionError('missing boundary')
  except WindowBoundary:pass
  if not skip and not null:
   assert self.entered==[(g.actor(self.c),)]and g.observable(self)==g.reference(self.initial,self.c)
  else:assert self.entered==[]and self.calls==[]
  assert self.r[15]==16 and self.r[29]==g.STACK+self.c.phase;return self
def main():
 target_packet.prepare()
 programs=g.streams();rom=(g.R/'conker/conker.us.bin').read_bytes();assert struct.unpack_from('>I',rom,0x22AB3C)[0]==g.ENTRY
 count=0
 for c in (g.Case(),g.Case(triggered=0,timer=61,mutation=1),g.Case(variant=2,stunned=1,phase=8),g.Case(alias=1,variant=3,mode=4)):
  for skip,null in ((0,0),(0x200,0),(0,1)):
   xs=[Caller(w,c,skip,null).finish(skip,null)for w in programs];assert all(g.q.state(x)==g.q.state(xs[0])for x in xs[1:]);count+=4
 controls=[];original=list(struct.unpack_from('>14I',rom,0x77FB0))
 for label,i,w,skip in [('wrong-disable-bit',1,0x31F80100,0x200),('wrong-kind-stride',6,0x000EC8C0,0)]:
  bad=original[:];assert bad[i]!=w;bad[i]=w
  try:Caller(programs[0],g.Case(),skip,0,bad).finish(skip,0);raise RuntimeError('ineffective '+label)
  except AssertionError as e:assert not any(s in str(e).lower()for s in ('opcode','unmapped','unknown'))
  controls.append(label)
 report=dict(executions=count,window_words=14,window='0x1504AB00..0x1504AB38',table='D_80086014',kind=16,pointer_ROM='0x22AB3C',aligned_J_JAL_census=0,exact_word_pointer_census=1,one_pointer_argument=True,return_ignored_before_kind_reload=True,full_private_window_states_equal=True,effective_controls=controls,other_table_consumer_15022998_restricts_to_kinds_4_and_27=True,whole_parent_and_computed_reference_absence_not_claimed=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-caller.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
