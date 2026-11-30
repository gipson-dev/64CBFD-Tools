from tools.experiments import game_actor_movement_reset_150235dc_packet as target_packet
"""Original caller consumes neither return nor scratch before two typed calls."""
import json,struct
from tools.tests import game_actor_movement_reset_150235dc_guest as g
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
O=g.O;WINDOW=0x1501E8F0;STOP=0x1501E908;FOLLOWERS=(0x1501EA18,0x1501E540)
class StopCode(WindowCode):
 ends=(STOP,)
 def __getitem__(self,pc):
  if pc==STOP:raise WindowBoundary
  return super().__getitem__(pc)
class Caller(g.Machine):
 def __init__(self,words,c,window=None):
  window=list(struct.unpack_from('>6I',g.rom(),0x4BDA0))if window is None else window
  super().__init__(window,c,entry=WINDOW,arguments=(g.OTHER,),connected=dict(zip(range(g.ENTRY,g.ENTRY+432,4),words)));self.r[16]=g.OTHER;self.entered=[];self.followers=[];self.code=StopCode(self.code,self)
 def record_call(self,t):
  if t==g.ENTRY:self.entered.append(tuple(self.arguments(1)));return
  if t in FOLLOWERS:
   if not self.followers:assert g.observable(self)==g.reference(self.initial,self.c)
   self.followers.append((t,tuple(self.arguments(1))));return
  super().record_call(t)
 def hook(self,t):
  if t in FOLLOWERS:
   for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xA6000000+i
   self.f[:20]=[0xA6000000+i for i in range(20)];self.hi,self.lo=0xA6000010,0xA6000011;return
  super().hook(t)
 def finish(self):
  try:self.run();raise AssertionError('missing boundary')
  except WindowBoundary:pass
  assert self.entered==[(g.OTHER,)]and self.followers==[(t,(g.OTHER,))for t in FOLLOWERS];assert self.r[16]==g.OTHER and self.r[29]==g.STACK+self.c.phase;return self
def main():
 target_packet.prepare()
 programs=g.streams();rows=[g.Case(),g.Case(gate=255),g.Case(success=0),g.Case(index=25,mutation=1,phase=8),g.Case(pattern=1),g.Case(index=12,connected=3)];count=0
 for c in rows:
  xs=[Caller(w,c).finish()for w in programs];assert all(g.q.state(x)==g.q.state(xs[0])for x in xs[1:]);count+=4
 original=list(struct.unpack_from('>6I',g.rom(),0x4BDA0));assert original==[0x0D408D77,0x02002025,0x0D407A86,0x02002025,0x0D407950,0x02002025];controls=[]
 for label,i in [('wrong-subject-argument',1),('wrong-follower-argument',3)]:
  bad=original[:];bad[i]=0x02202025
  try:Caller(programs[0],g.Case(),bad).finish();raise RuntimeError('ineffective '+label)
  except AssertionError as e:assert not any(s in str(e).lower()for s in ('opcode','unmapped','unknown'))
  controls.append(label)
 report=dict(executions=count,window_words=6,window='0x1501E8F0..0x1501E908',JAL_ROM='0x4BDA0',caller='func_1501E81C',one_ignored_pointer_argument=True,void_return_ignored_before_two_calls=True,raw_and_normalized_full_boundary_states_equal=True,effective_controls=controls,whole_parent_and_following_providers_not_qualified=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-caller.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
