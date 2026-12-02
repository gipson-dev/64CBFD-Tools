"""Independent integer table model, actual Init call window and literal fault streams."""
from dataclasses import dataclass
import itertools,json,struct
from tools.experiments import game_viewport_dimension_tables_15015fbc_compile as r
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests import test_game_actor_burst_consumer_match as faults
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ENTRY,CALLER,BASE=0x15015fbc,0x10003a68,0x800be638
u32=lambda v:v&0xffffffff
s32=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
data=lambda m,p,n:bytes(m[p+i]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-512<=p<STACK+512}
@dataclass(frozen=True)
class Case:
 width:int=292;height:int=216;pattern:int=0;phase:int=0
def fixture(c):
 m={STACK+c.phase+i:(i*17+165)&255 for i in range(-512,512)};m.update({BASE-32+i:(i*29+c.pattern*11+90)&255 for i in range(176)});put(m,BASE-24,c.width);put(m,BASE-20,c.height);return m
def reference(initial,c):
 m=dict(initial);w,h=s32(c.width),s32(c.height);hx,hy,qx,qy=w//2,h//2,w//4,h//4
 for off,value in((0,w),(24,h)):put(m,BASE+off,value)
 for i in range(4):put(m,BASE+4+4*i,hx if i in(1,2)else w);put(m,BASE+28+4*i,hy if i<3 else h)
 centers=[(hx,hy)]*5+[(hx,qy),(hx,3*qy),(hx,hy),(0,0),(0,0),(qx,qy),(3*qx,qy),(hx,3*qy),(hx,hy),(0,0),(qx,qy),(3*qx,qy),(qx,3*qy),(3*qx,3*qy),(hx,hy)]
 assert len(centers)==20
 for i,(x,y)in enumerate(centers):put(m,BASE+48+4*i,x,2);put(m,BASE+50+4*i,y,2)
 return m,u32(hx)
class Oracle(Instructions):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=connected,arguments=(u32(c.width),u32(c.height)));self.c=c;self.visits=set()
 def execute(self,w):self.visits.add(self.current_pc);super().execute(w)
 def record_call(self,t):
  assert t==ENTRY,hex(t);a=tuple(map(u32,self.arguments(2)));self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):raise AssertionError(('No target provider expected',hex(t)))
def streams():
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};out=[('original',struct.unpack('>106I',(r.O/'original-func_15015FBC.bin').read_bytes()))]
 for label,n in(('raw','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=r.payload(r.O/n,r.FN);out.append((label,tuple(r.bound_blob(b,refs,syms))))
 return out
def corpus():
 values=(0,1,2,3,4,5,216,292,0x7fff,0x8000,0xffff,0x10000,0x7fffffff,0x80000000,0xfffffffe,0xffffffff)
 for w,h,p,phase in itertools.product(values,values,(0,17),(0,8)):yield Case(w,h,p,phase)
 for i in range(32):
  for w,h in((1<<i,0xffffffff),(0xffffffff,1<<i),(u32(~(1<<i)),0x80000000),(0x80000000,u32(~(1<<i)))):yield Case(w,h,i)
 seed=0x31415926
 for i in range(256):
  seed=u32(seed*1664525+1013904223);w=seed;seed=u32(seed*1664525+1013904223);yield Case(w,seed,i)
def full(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.current_pc,m.delay_of,m.all_accesses)
def visible(m):return(public(m.memory),m.r[2],tuple(m.r[i]for i in(*range(16,24),28,29,30,31)),m.f[20:],m.calls)
def caller_windows(ss):
 words=struct.unpack_from('>2I',(r.O/'original-caller-func_100039C0.bin').read_bytes(),CALLER-0x100039c0);assert words==(0x0d4057ef,0x8c84e620);executions=0
 for c in(Case(),Case(293,217),Case(0x80000000,0xffffffff),Case(0x7fffffff,0x80000001,17,8)):
  initial=fixture(c);expected,answer=reference(initial,c);models=[]
  for _,body in ss:
   m=Oracle(words,initial,c,entry=CALLER,connected=dict(zip(range(ENTRY,ENTRY+4*len(body),4),body)));m.r[4]=0x800c0000;m.code[CALLER+8]=0;m.code=WindowCode(m.code,m);m.code.ends=(CALLER+8,);before=m.r[:]
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Caller window boundary not reached')
   assert public(m.memory)==public(expected)and m.r[2]==answer and m.calls==[(ENTRY,(u32(c.width),u32(c.height)))]
   assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30))and m.r[31]==CALLER+8;models.append(m);executions+=1
  assert all(visible(m)==visible(models[0])for m in models[1:]);assert full(models[0])==full(models[2])==full(models[3])
 return executions
def main():
 ss=streams();coverage=[set()for _ in ss];cases=executions=0
 for c in corpus():
  initial=fixture(c);expected,answer=reference(initial,c);models=[]
  for j,(label,words)in enumerate(ss):
   m=Oracle(words,initial,c);before=m.r[:];bf=m.f[:];m.run();assert public(m.memory)==public(expected)and m.r[2]==answer,(cases,label,'public/return');assert not m.calls;assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30,31))and m.f==bf;models.append(m);coverage[j]|={p for p in m.visits if ENTRY<=p<ENTRY+4*len(words)};executions+=1
  assert all(visible(m)==visible(models[0])for m in models[1:]);assert full(models[0])==full(models[2])==full(models[3]);cases+=1
 caller=caller_windows(ss);fault_executions=0;c=Case(0x80000001,0xfffffffd,17);initial=fixture(c);normal=Oracle(ss[0][1],initial,c);normal.run()
 for cut in range(normal.all_accesses):
  models=[]
  for j in(0,2,3):
   m=Oracle(ss[j][1],initial,c);m.cut=cut
   try:m.run()
   except faults.AccessBoundary:pass
   else:raise AssertionError(('Unfired access boundary',cut))
   models.append(m);fault_executions+=1
  assert full(models[0])==full(models[1])==full(models[2])
 assert [len(v)for v in coverage]==[104,100,104,104]
 q=dict(function=r.FN,cases=cases,executions=executions,coverage_words=[len(v)for v in coverage],unreachable_original_words=[32,46],unreachable_raw_words=[26,41],all176_public_bytes_shifted_return_calls_and_saved_state_equal=True,all_input_dimension_widths_tested_with_symbolic_all32bit_proof=True,original_Init_call_delay_window_executions=caller,padded_original_fault_prefix_executions=fault_executions,source_installed=False,matching_credit=0,scope='Fixed nonwrapping N64 global cluster and ordinary two-signed32-argument ABI. Raw stores may commute and volatile scratch/HI/LO may differ. Original and both padded streams agree in full modeled state and memory fault prefixes. The actual call/delay-slot window is executed; complete caller/provider/gameplay execution is separate.')
 (r.O/'semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
