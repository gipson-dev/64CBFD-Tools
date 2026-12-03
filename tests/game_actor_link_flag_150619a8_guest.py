"""Retail/C guest differential with a separate public-memory reference model."""
from dataclasses import dataclass
import json,struct
from tools.experiments import game_actor_link_flag_150619a8_compile as q
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
ENTRY=q.ENTRY;BASE=0x800cc2d0;EXTRA=0x40000;H1=0x150617bc;H2=0x150623f4;LOOKUP=0x15083e90
@dataclass(frozen=True)
class Case:
 count:int=25;mode:int=0;seed:int=0;identity:int=0;slot:int=0;phase:int=0
def actor(i):return BASE+812*i
def fixture(c):
 m={STACK+c.phase+i:(i*17+165)&255 for i in range(-256,256)}
 for i in range(27):
  base=actor(i) if i<26 else EXTRA
  m.update({base+j:(j*29+i*7+c.seed*11+90)&255 for j in range(-4,816)})
  active=(1,0x80000000,0xffffffff,0x100)[(i+c.seed)%4] if c.mode==3 else (0,1,0x80000000,0xffffffff,0x100)[(i+c.seed)%5]
  put(m,base,active if i<c.count else 0,4)
  m[base+0x2fd]=(0,1,255,2)[(i+c.seed)%4];m[base+0x2fa]=(i*19+c.seed*13)&255
  for j in range(4):m[base+0x20b+j]=0 if c.mode==0 else ((i+j+c.seed)%26+1 if c.mode<4 else (1,128,255,0)[(i+j+c.seed)%4])
  if c.identity:m[base+0x20b+c.slot]=c.identity
 return m
def public(m):return {a:b for a,b in m.items() if not STACK-256<=a<STACK+272}
def provider(m,c,t,arg,ordinal):
 if t in (H1,H2):
  index=(arg-BASE)//812;assert 0<=index<25 and actor(index)==arg
  if t==H1:
   if c.mode&1:put(m,arg,0,4)
   if c.mode&2:m[arg+0x2fa]^=128
   if c.mode&4:m[arg+0x20b+(index&3)]=(index+c.seed)%255+1
   return 0xdeadbeef
  if c.mode&2:m[arg+0x2fa]^=64
  return (0,1,0x80000000,0xffffffff,0x100)[(index+c.seed)%5] if c.mode not in (0,3,7) else 0
 assert t==LOOKUP and 1<=arg<=255
 if c.mode==7:
  destination=actor((c.seed+ordinal)%25)
  m[destination+0x2fa]^=0x81
 if c.mode==0:return 0
 kind=(arg+c.mode+c.seed)%5
 return 0 if kind==0 else actor((arg+c.seed)%25) if kind==1 else actor((arg+c.seed+24)%25) if kind==2 else actor(25) if kind==3 else EXTRA
def reference(initial,c):
 m=dict(initial);calls=[];pending=[]
 def call(t,a):
  calls.append((t,(a,)));return provider(m,c,t,a,len(calls))
 for i in range(25):
  p=actor(i)
  if read(m,p,4)==0:continue
  if m[p+0x2fd]:m[p+0x2fd]-=1
  call(H1,p)
  if call(H2,p):m[p+0x2fa]|=1
  else:
   m[p+0x2fa]&=254
   if any(m[p+0x20b+j] for j in range(4)):pending.append(i)
 for i in pending:
  p=actor(i)
  for j in range(4):
   link=m[p+0x20b+j]
   if not link:continue
   linked=call(LOOKUP,link)
   if linked and m[linked+0x2fa]&1:
    m[p+0x2fa]|=1;break
 return m,calls,len(pending)
class Oracle(FactoryOracle):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=());self.c=c;self.visits=set()
 def execute(self,w):self.visits.add(self.current_pc);super().execute(w)
 def record_call(self,t):
  assert t in (ENTRY,H1,H2,LOOKUP);args=() if t==ENTRY else (self.r[4]&0xffffffff,);self.calls.append((t,args));self.events.append(('CALL',t,args))
 def hook(self,t):
  assert t in (H1,H2,LOOKUP);ordinal=len(self.calls)-(1 if self.calls[0][0]==ENTRY else 0);value=provider(self.memory,self.c,t,self.calls[-1][1][0],ordinal)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value
def streams():
 result=[('original',tuple(struct.unpack('>105I',(q.O/'original-func_150619A8.bin').read_bytes())))]
 for label in ('selected','selected-generic','selected-generated'):
  b,refs=q.payload(q.O/(label+'-owner.o'),q.FN);result.append((label,tuple(q.bound_blob(b,refs,q.symbols()))))
 assert all(w==result[0][1] for _,w in result);return result
def corpus():
 for n in range(26):
  for mode in range(8):yield Case(n,mode,n*8+mode,phase=(n&1)*8)
 for identity in range(256):
  for slot in range(4):yield Case(25,3+(identity%5),identity,identity,slot,(slot&1)*8)
def full(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.current_pc,m.delay_of,m.all_accesses
def main():
 ss=streams();cases=0;coverage=[set() for _ in ss];counts=set();maxcalls=0
 for c in corpus():
  initial=fixture(c);expected,calls,n=reference(initial,c);counts.add(n);models=[]
  for j,(label,words) in enumerate(ss):
   m=Oracle(words,initial,c);saved=m.r[:];sf=m.f[:];m.run();assert public(m.memory)==public(expected) and m.calls==calls,(c,label,m.calls,calls)
   assert all(m.r[i]==saved[i] for i in (*range(16,24),28,29,30,31)) and m.f[20:]==sf[20:];coverage[j]|=m.visits;models.append(m)
  assert all(full(m)==full(models[0]) for m in models[1:]);maxcalls=max(maxcalls,len(calls));cases+=1
  if cases%256==0:print(json.dumps(dict(stage='guest',cases=cases)),flush=True)
 # All queue lengths are represented independently of helpers' nonzero returns.
 for n in range(26):
  c=Case(n,3,n*5);initial=fixture(c);expected,calls,count=reference(initial,c);assert count==n;counts.add(count)
  for _,words in ss:
   m=Oracle(words,initial,c);m.run();assert public(m.memory)==public(expected) and m.calls==calls
  cases+=1
 connected=0;rom=(q.R/'conker/conker.us.bin').read_bytes();callwords=struct.unpack_from('>2I',rom,0x462c0);window=0x15018e10;end=window+8
 for c in (Case(0),Case(25,3),Case(25,7,255),Case(1,1,128)):
  initial=fixture(c);expected,calls,_=reference(initial,c)
  for _,words in ss:
   code=dict(zip(range(ENTRY,ENTRY+420,4),words));code[end]=0;m=Oracle(callwords,initial,c,entry=window,connected=code);m.code=WindowCode(m.code,m);m.code.ends=(end,)
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Missing actual caller continuation')
   assert m.calls==[(ENTRY,())]+calls and public(m.memory)==public(expected) and m.r[31]==end;connected+=1
 cuts=0
 for c in (Case(0),Case(1,7,255)):
  initial=fixture(c);base=Oracle(ss[0][1],initial,c);base.run()
  for cut in range(base.all_accesses+1):
   models=[]
   for _,words in ss:
    m=Oracle(words,initial,c);m.cut=cut
    try:m.run()
    except AccessBoundary:assert m.all_accesses==cut
    else:assert cut==base.all_accesses
    models.append(m);cuts+=1
   assert all(full(m)==full(models[0]) for m in models[1:])
 assert counts==set(range(26))
 return q.report('guest-screen',dict(function=q.FN,cases=cases,executions=cases*4,coverage_words=[len(x) for x in coverage],queue_lengths=sorted(counts),caller_window_executions=connected,fault_prefix_executions=cuts,max_provider_calls=maxcalls,all_public_bytes_calls_saved_registers_equal=True,all_four_complete_machine_states_equal=True,all105_words_and_bindings_identical_even_unreachable=True,all256_link_IDs_in_all_four_slots=True,helper_mutations_alias_null_self_cross_and_external_results=True,volatile_register_FPR_and_outgoing_home_clobbers=True,scope='Ordinary accessible 26 actor records and helper-return actor objects, disjoint unescaped frame; providers opaque, no gameplay claim',source_installed=False,matching_credit=0))
if __name__=='__main__':main()
