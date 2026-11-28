"""Actual row60 installer and both original callback/result-discard windows."""
from pathlib import Path
from tools.experiments import game_secondary_angle_motion_150ea944_packet as target_packet
from dataclasses import dataclass
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x150ea944;MATERIAL=0x30000;TABLE=0x80088c90;SCRIPT=0x260000;GROUP=0x270000
@dataclass(frozen=True)
class Case:phase:int=0;flags:int=3;gate:int=0;timer:int=255
def fixture(c):
 m={STACK+i:(i*17+0xa5)&255 for i in range(-1024,512)}
 m.update({MATERIAL+i:(i*29+0x5a)&255 for i in range(0xa0)})
 for off,f in((0,359.5),(4,-1.),(8,360.),(0x60,1.),(0x64,-1.),(0x68,.5)):put(m,MATERIAL+off,struct.unpack('>I',struct.pack('>f',f))[0])
 for off,n in((0x10,-17),(0x12,99),(0x14,5),(0x5a,-3),(0x5c,31),(0x5e,-7)):put(m,MATERIAL+off,n,2)
 for off,n in((0x38,ENTRY),(0x3c,2),(0x7c,-136),(0x80,11)):put(m,MATERIAL+off,n)
 m[MATERIAL+0x73]=c.flags;m[MATERIAL+0x6e]=c.gate;m[MATERIAL+0x6f]=0x40;m[MATERIAL+0x8a]=c.timer
 put(m,0x800be9e4,1);put(m,0x80087380,0x87654321);put(m,0x800d23c0,GROUP)
 m.update({GROUP+i:0 for i in range(32)});return m
def public(m):return{a:v for a,v in m.items()if not STACK-1024<=a<STACK+512}
class Oracle(FactoryOracle):
 def __init__(self,words,initial,c,entry=ENTRY,connected=None):
  super().__init__(words,initial,c,entry=entry,arguments=(MATERIAL,),connected=connected);self.fcsr=0x1000000;self.condition=False
 def execute(self,w):
  prior=self.own_instruction;self.own_instruction=True
  try:return super().execute(w)
  finally:self.own_instruction=prior
 def record_call(self,t):
  assert t==ENTRY;args=tuple(self.arguments(1));assert args==(MATERIAL,)
  self.calls.append((t,args));self.events.append(('CALL',t,args))
class Window(WindowCode):
 def __getitem__(self,pc):
  if pc==getattr(self.owner,'poison_pc',None):self.owner.r[2]=self.owner.poison
  return super().__getitem__(pc)
def run_window(m,stop,registers,after=None,poison=0):
 m.poison_pc=after;m.poison=poison;m.code=Window(m.code,m);m.code.ends=(stop,)
 for i,v in registers.items():m.r[i]=v&0xffffffff
 try:m.run()
 except WindowBoundary:pass
 else:raise AssertionError('window boundary not reached')
 return m
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.fcsr,m.condition,m.calls,m.events,m.trace,m.current_pc,m.delay_of
def main():
 target_packet.prepare()
 rom=(R/'conker/conker.us.bin').read_bytes();delta=0x15000000-0x2d4b0;row=rom[0x22da20:0x22da2c];assert struct.unpack('>3I',row)==(ENTRY,0,0)
 parent=rom[0x141304:0x141500];assert len(parent)==127*4;(O/'original-parent.bin').write_bytes(parent)
 table=rom[0x22d750:0x22db80];assert len(table)==1072
 producer=0x1509ebbc;words=struct.unpack_from('>22I',rom,0xcc06c);c=Case();initial=fixture(c)
 initial.update({TABLE+i:b for i,b in enumerate(table)});initial.update({SCRIPT+i:0xa5 for i in range(32)});put(initial,SCRIPT+8,60)
 expected=dict(initial);put(expected,MATERIAL+0x38,ENTRY);put(expected,MATERIAL+0x78,0);expected[MATERIAL+0x92]=0
 installed=run_window(Oracle(words,initial,c,producer),0x1509ed5c,{16:SCRIPT,2:MATERIAL})
 assert public(installed.memory)==public(expected)and installed.r[2]==MATERIAL
 assert all(producer+4*i in installed.visits for i in range(22))
 raw,refs=payload(O/'selected-owner.o','func_150EA944');bound=bound_blob(raw,refs,{n:int(n.split('_',1)[1],16)for rr in refs.values()for _,n in rr})
 retail=list(struct.unpack_from('>115I',rom,0x117df4));assert bound==retail
 runs=0;seen=set();cases=0
 for lane in(0,1):
  start,stop,after=(0x15113ed4,0x15113f08,0x15113ef0)if lane==0 else(0x15113f94,0x1511400c,0x15113fc8)
  window=struct.unpack_from('>%dI'%((stop-start)//4),rom,start-delta)
  for gate,iteration,flags,timer,phase in itertools.product((0,1),(0,)if lane==0 else(0,1),(0,3),(0,255),(0,8)):
   c=Case(phase,flags,gate,timer);initial=fixture(c);put(initial,GROUP+2,iteration+1,2);prepared=dict(initial)
   if lane and iteration and not gate:
    for off,value in((0x5a,111),(0x5c,222),(0x5e,333)):put(prepared,MATERIAL+off,value,2)
    put(prepared,MATERIAL+0x80,0x11223344)
   wanted=Oracle(retail,prepared,c).run().memory if not gate else prepared
   models=[]
   for label,child in(('retail',retail),('raw-C',bound)):
    poisons=[]
    for poison in(0,0xffffffff,0x7fffffff,0x12345678):
     code=dict(zip(range(ENTRY,ENTRY+460,4),child));m=Oracle(window,initial,c,start,connected=code)
     registers={4:iteration+1,16:MATERIAL,17:iteration,18:1 if lane==0 else 0,19:111,20:222,21:333,22:0x11223344,23:0,30:0}
     m=run_window(m,stop,registers,after,poison)
     assert public(m.memory)==public(wanted),(lane,gate,iteration,flags,timer,label)
     assert m.calls==([]if gate else[(ENTRY,(MATERIAL,))])
     assert m.r[2]==0x87654321 and m.r[29]==STACK+phase
     poisons.append(m);seen.update(m.visits);runs+=1
    assert all(state(m)==state(poisons[0])for m in poisons[1:]);models.append(poisons[0])
   assert state(models[0])==state(models[1]);cases+=1
 q=dict(registration_ROM='0x22DA20',table='D_80088C90',row=60,row_words=[hex(ENTRY),0,0],table_bytes_pinned=1072,
  original_installer_words=22,all_installer_words_visited=True,parent_words_pinned=127,parent_windows={'0x15113ED4':13,'0x15113F94':30},window_cases=cases,
  connected_executions=runs,return_poisons=4,return_ignored_proven=True,ABI='void(u8 *effect)',whole_parent_qualified=False,
  child_words_executed=sum(ENTRY+4*i in seen for i in range(115)),source_installed=target_packet.installed(),matching_credit=0)
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
