from tools.experiments import game_triple_transform_constructor_151669a0_packet as target_packet
"""All three original call sites, including the complete small script wrapper."""
from dataclasses import replace
import json,math,struct
from tools.tests import game_triple_transform_constructor_151669a0_guest as g
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ACTOR=0x90000;CURRENT=0x800D154C
class Caller(g.Machine):
 def __init__(self,words,c,site,position,control=None):
  whole=site==0xA37D8;self.whole=whole;self.position=position;self.site=site
  start,stop=(0xA3784,0xA37F0)if whole else(0x8095C,0x809B4)if site==0x809A4 else(0x1466B4,0x1466EC)
  entry=0x15000000+start-0x2D4B0
  window=list(struct.unpack_from('>'+str((stop-start)//4)+'I',(g.R/'conker/conker.us.bin').read_bytes(),start))
  if control:
   old,new=control;assert window.count(old)==1;window[window.index(old)]=new
  super().__init__(window,c,entry=entry,arguments=(),connected=dict(zip(range(g.ENTRY,g.ENTRY+432,4),words)))
  self.entered=[];self.expected=None;self.fp_prefix=[];self.initial_v0=0x10203040;self.r[2]=self.initial_v0;self.r[8]=0xABCD0020;self.r[16]=ACTOR
  for i in range(0x100):self.memory[ACTOR+i]=(i*7+0x55)&255
  g.put(self.memory,CURRENT,ACTOR)
  if site==0x1466DC:
   for i,v in enumerate(position):g.put(self.memory,ACTOR+0x10+2*i,int(v)&65535,2)
   xyz=tuple(int(v)for v in position);scale=0x3E19999A
  else:
   for i,v in enumerate(position):g.put(self.memory,ACTOR+0x14+4*i,g.bits(v))
   offset=100.0 if whole else 50.0
   xyz=(math.trunc(g.floating(g.bits(position[0]))),math.trunc(g.floating(g.bits(g.floating(g.bits(position[1]))+offset))),math.trunc(g.floating(g.bits(position[2]))))
   scale=0x3EE66666 if whole else 0x3F000000
  self.wanted=tuple(map(g.u32,(*xyz,scale,255,0)));self.before=self.r[:];self.saved_f=self.f[20:].copy()
  self.f[12]=0x3F200000;self.f[18]=0x41200000
  if not whole:
   end=entry+len(window)*4
   class Boundary(WindowCode):ends=(end,)
   self.code=Boundary(self.code,self);self.code[end]=0
 def execute(self,w):
  if w>>26==17 and w>>21&31==16 and w&63 in (0,13):
   a,b=self.f[w>>11&31],self.f[w>>16&31];fd=w>>6&31;fn=w&63
   value,flags=g.q.trunc(a)if fn==13 else g.q.arithmetic(a,b,fn,self.fcsr&3)
   self.fp_operations.append(('caller-FP',fn,a,b,self.fcsr));self.f[fd]=value;self.fcsr=(self.fcsr&~0x3F000)|flags
  else:super().execute(w)
 def record_call(self,t):
  if t==g.ENTRY:
   a=tuple(map(g.u32,self.arguments(6)));assert a==self.wanted,('original caller arguments',a,self.wanted)
   self.home=self.r[29];self.entered.append(a);self.fp_prefix=list(self.fp_operations);self.expected=g.reference(dict(self.memory),self.c,self.home,a,self.fcsr);return
  super().record_call(t)
 def finish(self):
  if self.whole:self.run()
  else:
   try:self.run();raise AssertionError('missing original return boundary')
   except WindowBoundary:pass
  assert len(self.entered)==1
  want,resource,calls,observations,ops,csr=self.expected
  assert g.public(self.memory,self.c)==want and g.resource(self.memory,self.c,self.home)==resource
  assert self.calls==calls and self.observations==observations and self.fp_operations==self.fp_prefix+ops and self.fcsr==csr
  assert all(self.r[i]==self.before[i]for i in (*range(16,24),28,29,30))and self.f[20:]==self.saved_f
  if self.site==0x809A4:assert self.r[8]==0x20 and self.r[9]==0
  if self.site==0x1466DC:assert self.r[2]==self.initial_v0 and self.f[12]==0x3F200000
  return self
def main():
 target_packet.prepare()
 programs=g.streams();census=json.loads((g.O/'caller-census.json').read_bytes());assert len(census['direct'])==3 and not census['literal_entry_words']
 executions=0
 for row in census['direct']:
  site=int(row['ROM'],16)
  positions=((-32768,0,32767),(17,-91,255),(32767,-32768,-1))if site==0x1466DC else((-17.75,-90.5,255.75),(32767.5,-32768.75,-1.25),(0.0,0.0,0.0))
  for position,success,mutation in __import__('itertools').product(positions,(0,1),(0,1)):
   c=g.Case(success=success,mutation=mutation,phase=8,pattern=2)
   xs=[Caller(w,c,site,position).finish()for w in programs];assert all(g.q.state(x)==g.q.state(xs[0])for x in xs[1:]);executions+=4
 controls=[]
 for label,site,old,new in [('wrong-selector-home',0x809A4,0xAFAC0010,0xAFAC0014),('wrong-third-scale',0x1466DC,0x3C073E19,0x3C073F19),('wrong-wrapper-scale',0xA37D8,0x34E76666,0x34E76667)]:
  try:Caller(programs[0],g.Case(),site,(17,-91,255),(old,new)).finish();raise RuntimeError('ineffective '+label)
  except AssertionError as e:assert 'original caller arguments'in str(e)
  controls.append(label)
 report=dict(executions=executions,authentic_direct_call_sites=3,literal_entry_pointers=0,complete_original_wrapper_words=27,other_original_setup_return_windows_words=[22,14],all_six_argument_words_connected=True,void_return_and_live_caller_reload_checked=True,full_boundary_states_equal=True,effective_controls=controls,large_enclosing_callers_and_opaque_providers_not_qualified=True,source_installed=target_packet.installed(),matching_credit=0)
 (g.O/'replay-caller.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
