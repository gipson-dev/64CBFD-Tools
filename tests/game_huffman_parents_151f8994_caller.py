from tools.experiments import game_huffman_parents_151f8994_packet as target_packet
"""Authentic caller argument setup, connected parents/children and result store."""
import json,struct
from dataclasses import replace
from tools.tests import game_huffman_parents_151f8994_guest as g
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
O=g.O
WINDOWS=((0x151F67B8,0x151F67F4,0x151F67E8),(0x151F685C,0x151F6890,0x151F6884))
class Caller(g.Machine):
 def __init__(self,body,c,window=None):
  start,end,call=WINDOWS[c.kind];home=g.STACK+c.phase;context=c.cursor-0x1C;c=replace(c,counterptr=context+0x2020,headsample=home+0x44,headsign=home+0x40);memory=g.fixture(c)
  for at,value in ((0x68,context),(0x38,c.bank),(0x48,c.index),(0x34,c.escape),(0x30,c.limit),(0x28,c.limit)):g.put(memory,home+at,g.u32(value))
  rom=(g.R/'conker/conker.us.bin').read_bytes();window=list(struct.unpack_from('>%dI'%((end-start)//4),rom,start-0x15000000+0x2D4B0))if window is None else window
  entry=g.QUAD if c.kind else g.PAIR;super().__init__(window,c,memory,entry=start,connected=dict(zip(range(entry,entry+4*len(body),4),body)));self.expected=g.reference(c,memory);self.parent_calls=[];self.home=home;self.end=end;self.call=call;self.code=WindowCode(self.code,self);self.code.ends=(end,)
 def record_call(self,t):
  if t in(g.PAIR,g.QUAD):
   c=self.c;expected=(c.cursor,c.counterptr,c.bank,c.index,c.limit,c.headsample,c.headsign)if c.kind else(c.cursor,c.counterptr,c.bank,c.index,c.escape,c.limit,c.headsample,c.headsign);actual=tuple(self.arguments(len(expected)));assert actual==tuple(map(g.u32,expected)),('caller argument mismatch',actual,expected);self.parent_calls.append(t);return
  super().record_call(t)
 def finish(self):
  try:self.run()
  except WindowBoundary:pass
  else:raise AssertionError('Caller boundary absent')
  expected,index,cursor,calls=self.expected;assert(g.public(self.memory),g.read(self.memory,self.home+0x48),self.r[4],self.calls)==(expected,index,cursor,calls),('caller result mismatch',self.c)
  delta=g.u32(index-self.c.index);assert g.read(self.memory,self.c.headsample)==g.u32(self.c.samples+delta*2)and g.read(self.memory,self.c.headsign)==g.u32(self.c.signs+delta)
  assert self.parent_calls==[g.QUAD if self.c.kind else g.PAIR]and self.r[31]==self.call+8
  assert all(self.r[i]==self.before[i]for i in(*range(16,24),28,29,30))and self.f==self.initial_f
  return self

def main():
 target_packet.prepare()
 programs=g.streams();count=0;rom=(g.R/'conker/conker.us.bin').read_bytes()
 for kind in(0,1):
  for c in [g.Case(kind=kind,cursor=0x30004,counter=counter,packed=packed,length=5,escape=escape,limit=(counter+1 if kind else 4),phase=phase,bank=bank,tree_depth=depth,first=15,second=15)for counter,packed,escape,phase,bank,depth in((0,0x52,0,0,0,0),(7,255,4,8,1,0),(3,1,0,0,33,0),(7,0,8,8,1,3))]+[g.Case(kind=kind,cursor=0x30004,limit=0)]:
   xs=[Caller(words,c).finish()for words in programs[g.QUAD if kind else g.PAIR]];assert all(g.state(m)==g.state(xs[0])for m in xs[1:]);count+=len(xs)
 start,end,_=WINDOWS[0];window=list(struct.unpack_from('>%dI'%((end-start)//4),rom,start-0x15000000+0x2D4B0));controls=[]
 for label,old,new in [('wrong-bank-argument',0x8FA60038,0x8FA60034),('wrong-output-cursor-argument',0xAFAF001C,0xAFB8001C),('missing-index-result-store',0xAFA20048,0)]:
  bad=window[:];assert bad.count(old)==1;bad[bad.index(old)]=new
  try:Caller(programs[g.PAIR][0],g.Case(cursor=0x30004,bank=1,escape=4,packed=255,limit=4),bad).finish()
  except AssertionError as e:assert any(k in str(e)for k in('caller argument mismatch','caller result mismatch')),str(e)
  else:raise AssertionError(('ineffective caller control',label))
  controls.append(label)
 report=dict(executions=count,original_caller_windows=2,full_parent_and_two_original_children_connected=True,all_saved_registers_preserved=True,eight_and_seven_argument_words_verified=True,returned_index_store_verified=True,full_literal_state_equal=True,effective_controls=controls,whole_func_151F63C4_and_hardware_not_qualified=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'caller.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
