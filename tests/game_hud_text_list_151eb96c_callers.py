"""Full original dispatcher and producer, with callback argument/return controls."""
import json,struct
from tools.experiments import game_hud_text_list_151eb96c_match as p
from tools.tests import game_hud_text_list_151eb96c_guest as g
CALLER,PRODUCER,RECT=0x151E84B0,0x151ED1E0,0x1501A6CC
class Caller(g.Machine):
 def __init__(self,program,c,active=0,missing=0,answer=None):
  m=g.fixture(c);self.entry_calls=[];self.producer_calls=[];self.rect_calls=[];self.override=answer;self.overrides=0
  self.producer_result=g.U(c.commands+(40+c.seed*8 if active else 0))
  for name,value,size in [('D_8003C8E0',0x88776655,4),('D_80000300',0,4),('D_800E0B94',8,1),
   ('D_800E0B96',255 if active else 0,1),('D_800BE624',96,4),('D_800BE620',288,4),('D_800BE616',0,1),
   ('D_8008FD90',0,1),('D_800BE740',0,1),('D_800E0BD3',0,1)]:
   g.put(m,g.SYMS[name],value,size)
  g.put(m,g.SYMS['D_8008FFF4']+8*4,0 if missing else g.ENTRY)
  m.update({c.commands+i:(i*29+c.seed*11+0x5a)&255 for i in range(128)})
  code=dict(zip(range(g.ENTRY,g.ENTRY+484,4),program))
  prod=(p.O/'original-producer-func_151ED1E0.bin').read_bytes();code.update(zip(range(PRODUCER,PRODUCER+len(prod),4),struct.unpack('>47I',prod)))
  body=struct.unpack('>92I',(p.O/'original-caller-func_151E84B0.bin').read_bytes())
  super().__init__(body,c,memory=m,entry=CALLER,connected=code)
  self.target_home-=32
  self.expected_entry=not missing
 def record_call(self,t):
  if t==PRODUCER:
   args=self.arguments(1);assert args==(self.c.commands,);self.producer_calls.append(args)
  elif t==g.ENTRY:
   args=self.arguments(1);assert args==(self.producer_result,);self.entry_calls.append(args)
  elif t==RECT:
   args=self.arguments(5);assert args==(g.U(self.c.commands+32),0,0,288,96);self.rect_calls.append(args)
  else:super().record_call(t)
 def hook(self,t):
  if t!=RECT:return super().hook(t)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.r[2]=self.producer_result
 def execute(self,w):
  returning=w==0x27bd0048 and self.r[29]==g.STACK+self.c.phase-32-72
  super().execute(w)
  if returning and self.override is not None:self.r[2]=self.override;self.overrides+=1
def verify(program,c,active=0,missing=0,answer=None):
 m=Caller(program,c,active,missing,answer).run();initial=dict(m.initial)
 if active:
  for i,w in enumerate((0xe7000000,0,0xef082c3f,0x00504340,0xfcffffff,0xfffefb7d,0xfb000000,255)):g.put(initial,c.commands+4*i,w)
 if missing:expected,calls,result=initial,[],m.producer_result
 else:expected,calls,result=g.reference(initial,c,home=g.STACK+c.phase-32,commands=m.producer_result)
 g.put(expected,g.SYMS['D_8003C8E0'],0)
 if answer is not None:assert m.overrides==1;result=answer
 assert len(m.producer_calls)==1 and len(m.rect_calls)==bool(active) and len(m.entry_calls)==(not missing)
 assert m.root_calls==calls and m.r[2]==result,('callback return',c,active,missing,hex(m.r[2]),hex(result))
 assert g.public(m.memory)==g.public(expected),('caller public bytes',c,active,missing)
 return m
def observed(m):return (g.observable(m),m.entry_calls,m.producer_calls,m.rect_calls)
def main():
 programs=g.streams();seen=set();cases=0;entered=0
 for i in range(128):
  c=g.Case(index=(-1,0,1,32767)[i%4],rows=(0,1,2,13,14,15,31)[i%7],timer=g.TIMES[i%20],
   mode=i//4%4,connected=i//16%2,phase=i%2*8,seed=i%7)
  for active,missing in ((0,0),(1,0),(0,1),(1,1)):
   first=verify(programs[0],c,active,missing);seen.update(first.visits)
   for program in programs[1:]:assert observed(verify(program,c,active,missing))==observed(first)
   cases+=1;entered+=not missing
 controls=0
 for i in range(16):
  c=g.Case(rows=i%3,timer=i*32,connected=i%2,seed=i%7)
  for active in (0,1):
   before=verify(programs[0],c,active)
   for value in (0,0xffffffff,0xdeadbeef,0x80000000):
    after=verify(programs[0],c,active,answer=value)
    assert after.r[2]==value and g.public(after.memory)==g.public(before.memory) and after.root_calls==before.root_calls
    controls+=1
 assert struct.unpack('>I',(p.O/'original-callback-table-entry.bin').read_bytes())==(g.ENTRY,)
 report=dict(function=p.FN,original_caller='func_151E84B0',complete_caller_words=92,caller_frame=32,original_producer='func_151ED1E0',complete_producer_words=47,
  cases=cases,executions=cases*4,target_entered_executions=entered*4,callback_table_entry=8,callback_Gfx_argument_and_observed_return_checked=True,
  null_callback_and_both_producer_branches=True,observed_return_controls=controls,caller_words_visited=len(seen&set(range(CALLER,CALLER+368,4))),
  producer_words_visited=len(seen&set(range(PRODUCER,PRODUCER+188,4))),optional_later_HUD_text_branch_gated_off=True,
  producer_rectangle_and_text_decoder_are_bounded_services=True,original_native_caller_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'caller-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
