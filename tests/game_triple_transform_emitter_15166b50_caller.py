from tools.experiments import game_triple_transform_emitter_15166b50_packet as target_packet
"""Complete original 74-word two-row dispatcher through the registered JALR."""
import itertools,json,struct
from tools.tests import game_triple_transform_emitter_15166b50_guest as g
DISPATCH=0x151670C0;TABLE=0x8008B4A8;HEADS=0x800DCE50;DEPTH=0x800DD190;NEXT=0x800DD198
def original():
 data=(g.R/'conker/conker.us.bin').read_bytes();return list(struct.unpack_from('>74I',data,DISPATCH-0x15000000+0x2D4B0))
class Caller(g.Machine):
 def __init__(self,words,c,row,depth,control=None):
  code=original()
  if control:
   a,b=control;assert code.count(a)==1;code[code.index(a)]=b
  mem=g.fixture(c)
  for p,n in((TABLE,101*52),(HEADS,0x340),(DEPTH,1),(NEXT,32)):
   for i in range(n):mem[p+i]=0
  g.put(mem,TABLE+13*52,g.ENTRY);g.put(mem,HEADS+row*0x1A0+13*4,g.node(c));g.put(mem,g.node(c)+8,0);mem[DEPTH]=depth
  super().__init__(code,c,memory=mem,entry=DISPATCH,arguments=(),connected=dict(zip(range(g.ENTRY,g.ENTRY+536,4),words)))
  self.row=row;self.depth=depth;self.entered=[];self.expected=None
 def record_call(self,t):
  if t==g.ENTRY:
   a=self.arguments(1);assert a==[g.node(self.c)]or tuple(a)==(g.node(self.c),),('callback argument',a)
   assert self.memory[DEPTH]==self.depth+1 and g.read(self.memory,NEXT+4*(self.depth+1))==0,'cached next/depth'
   self.home=self.r[29];self.entered.append(tuple(a));self.expected=g.reference(dict(self.memory),self.c,self.home,self.fcsr);return
  super().record_call(t)
 def finish(self):
  self.run();assert len(self.entered)==1,'one registered callback'
  want,calls,observations,ops,csr=self.expected;want[DEPTH]=self.depth
  assert g.public(self.memory,self.c)==want,'public dispatcher/target state'
  assert self.calls==calls and self.observations==observations and self.fp_operations==ops and self.fcsr==csr
  assert all(self.r[i]==self.before[i]for i in(*range(16,24),28,29,30,31))and self.f[20:]==self.before_f[20:]
  return self
def main():
 target_packet.prepare()
 census=json.loads((g.O/'caller-census.json').read_bytes());assert not census['aligned_direct_JAL_sites']and len(census['loaded_literal_entries'])==1
 assert census['kind']==13 and census['update_callback_offset']==0
 rows=list(itertools.product((0,1),(0,2),(0,1,6),(0,1)));executions=0
 for row,depth,countdown,mutation in rows:
  c=g.Case(countdown=countdown,mutation=mutation,phase=8,seed=depth+row)
  xs=[Caller(w,c,row,depth).finish()for w in g.streams()];assert all(g.q.state(x)==g.q.state(xs[0])for x in xs[1:]);executions+=4
 controls=[]
 for label,a,b in[('wrong-callback-argument',0x02002025,0x02202025),('wrong-depth-store',0xA26A0000,0xA2690000)]:
  try:Caller(g.streams()[0],g.Case(),0,0,(a,b)).finish();raise RuntimeError('ineffective '+label)
  except AssertionError as e:assert 'callback argument'in str(e)or'cached next/depth'in str(e)
  controls.append(label)
 report=dict(executions=executions,complete_original_dispatcher_words=74,rows=2,columns=101,registered_kind=13,registered_pointer_address='0x8008B74C',one_struct102_pointer_argument=True,void_return_and_saved_registers=True,nesting_depth_cases=[0,2],cached_next_checked=True,effective_controls=controls,other_registered_callbacks_zero_in_fixture=True,source_installed=target_packet.installed(),matching_credit=0)
 (g.O/'replay-caller.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
