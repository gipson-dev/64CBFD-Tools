"""Effect-handle guest oracle: dynamic bounds, late reloads and opaque effects."""
from dataclasses import dataclass
import itertools,struct
from tools.experiments import game_actor_effect_handle_1502c1a4_compile as q
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
ENTRY=q.ENTRY;BASE=0x800cc2d0;END=BASE+25*812;HEAP=0x60000;MARK=0x70000;LIMIT=0x80082fa0;GATEFLAG=0x800c3638;GATEBLOCK=0x800c3656
GATE,VIEW,CREATE,DROP=0x150229e4,0x1506196c,0x1510d970,0x1516972c
U=lambda x:x&0xffffffff
S=lambda x:((x&0xffffffff)^0x80000000)-0x80000000
H=lambda x:((x&65535)^32768)-32768
@dataclass(frozen=True)
class Case:
 count:int=1;mode:int=0;seed:int=0;fail:int=0;viewmax:int=3;cc:int=-150;presence:int=1;handle:int=0;field:int=-1;value:int=0;phase:int=0
def actor(i):return BASE+812*i
def heap(i):return HEAP+576*i
def fixture(c):
 assert HEAP-4>STACK+272 and MARK-4>HEAP+26*576+4,('Fixture regions must be disjoint',hex(STACK),hex(HEAP),hex(MARK))
 m={STACK+c.phase+i:(i*17+165)&255 for i in range(-256,256)}
 for i in range(26):
  for base,n in ((actor(i),812),(heap(i),576)):m.update({base+j:(j*29+i*7+c.seed*11+90)&255 for j in range(-4,n+4)})
  p=actor(i);put(m,p,(1,0x80000000,0xffffffff,0x100)[(i+c.seed)&3] if i<c.count else 0)
  m[p+4]=77 if (i+c.seed)%3==0 else 0x21+(i&3);m[p+5]=(0,1,2,5,7)[(i+c.seed)%5]
  m[p+0x123]=0;m[p+0x66]=0xef;m[p+0x65]=0;m[p+0x88]=(i+c.seed)&1;put(m,p+0xcc,c.cc,2);put(m,p+0x160,c.presence,2)
  pointer=0 if c.handle==0 else heap(i) if c.handle==1 else p if c.handle==2 else actor(0) if c.handle==3 else (heap(i) if i&1 else 0) if c.handle==4 else actor((i+1)%25);put(m,p+0x2d4,pointer)
  if c.fail==1:m[p+5]=3
  elif c.fail==2:m[p+4]=255
  elif c.fail==3:m[p+0x123]=1
  elif c.fail==4:m[p+0x66]|=16
  elif c.fail==5:put(m,p+0x160,0,2)
  elif c.fail==6:m[p+0x65]=128
  elif c.fail==8:m[p+0x88]=1;put(m,p+0xcc,-151,2)
  if c.field>=4:m[p+c.field]=c.value
 for address,n in ((LIMIT,4),(GATEFLAG,1),(GATEBLOCK,1),(MARK,4)):m.update({address+j:(j*19+c.seed*3+0xa5)&255 for j in range(-4,n+4)})
 put(m,LIMIT,c.viewmax);put(m,MARK,0)
 m[GATEFLAG]=(0,1,128,255)[c.seed&3];m[GATEBLOCK]=(0,1,128,255)[(c.seed>>2)&3]
 if c.fail==7:m[GATEFLAG]=1;m[GATEBLOCK]=0
 if c.field==1:m[GATEFLAG]=c.value;m[GATEBLOCK]=0
 if c.field==2:m[GATEFLAG]=1;m[GATEBLOCK]=c.value
 return m
def public(m):return {a:b for a,b in m.items() if not STACK-256<=a<STACK+272}
def provider(m,c,t,args,ordinal):
 kind={GATE:1,VIEW:2,CREATE:3,DROP:4}[t];put(m,MARK,read(m,MARK)+0x101+kind*16+ordinal);m[heap(ordinal%26)+7]^=kind
 if t==GATE:
  (p,)=args;i=(p-BASE)//812;assert 0<=i<25 and actor(i)==p
  if c.mode&1:
   put(m,p,0);m[p+4]=77;m[p+0x88]=1;put(m,p+0xcc,-150,2);put(m,p+0x160,0,2)
   if i+1<25:put(m,actor(i+1),1)
  return 0 if c.fail==7 else (1,0x100,0x80000000,0xffffffff)[(i+c.seed)&3]
 if t==VIEW:
  p,view=args;i=(p-BASE)//812;assert 0<=i<25 and 0<=S(view)<32
  if c.mode&1:m[p+4]=77 if not view&1 else 0x42;put(m,p,0)
  if c.mode&2:
   if view==0:put(m,p+0x2d4,heap((i+c.seed)%26) if c.seed&1 else 0)
   elif view==1:put(m,p+0x2d4,0 if c.seed&1 else actor((i+1)%25))
  if c.mode&4 or read(m,LIMIT)==0x7fffffff:
   put(m,LIMIT,(2 if c.seed&1 else 0) if view==0 else 3 if view==1 else 1)
  if c.mode==3:return 0
  if c.mode==5:return int(view==0)
  return (0,1,0x100,0x80000000,0xffffffff)[(i+view+c.seed)%5]
 if t==CREATE:
  kind,p,mode,flags,variant=args;i=(p-BASE)//812;assert kind==flags==0 and (mode,variant) in ((0,0),(2,1))
  put(m,p+0x2d4,heap((i+1)%26));m[p+0x65]^=0x80;selection=(i+c.seed+ordinal)&3
  return 0 if selection==0 else heap((i+ordinal)%26) if selection==1 else p if selection==2 else actor((i+1)%25)
 assert t==DROP and len(args)==1 and args[0]!=0
 handle=args[0]
 for i in range(25):
  p=actor(i)
  if read(m,p+0x2d4)==handle:put(m,p+0x2d4,heap((i+1)%26));m[p+4]^=1
 return 0xdeadbeef
def reference(initial,c):
 m=dict(initial);calls=[]
 def call(t,*args):
  args=tuple(map(U,args));calls.append((t,args));return provider(m,c,t,args,len(calls))
 for i in range(25):
  p=actor(i)
  if read(m,p)==0:continue
  visible=False;eligible=m[p+5]!=3 and m[p+4]!=255 and m[p+0x123]==0 and m[p+0x66]&16!=16 and read(m,p+0x160,2)!=0 and m[p+0x65]==0
  if eligible and m[GATEFLAG]!=0 and m[GATEBLOCK]==0:eligible=call(GATE,p)!=0
  if eligible:eligible=m[p+0x88]==0 or H(read(m,p+0xcc,2))>=-150
  if eligible:
   view=0;iterations=0
   while S(view)<=S(read(m,LIMIT)):
    if call(VIEW,p,view)!=0:visible=True
    view=U(view+1);iterations+=1;assert iterations<=32
  if visible:
   if read(m,p+0x2d4)==0:
    special=m[p+4]==77;answer=call(CREATE,0,p,2 if special else 0,0,int(special));put(m,p+0x2d4,answer)
  elif read(m,p+0x2d4)!=0:
   call(DROP,read(m,p+0x2d4));put(m,p+0x2d4,0)
 return m,calls
class Oracle(FactoryOracle):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=());self.c=c;self.visits=set()
 def execute(self,w):self.visits.add(self.current_pc);super().execute(w)
 def record_call(self,t):
  n={ENTRY:0,GATE:1,VIEW:2,CREATE:5,DROP:1}[t];args=tuple(map(U,self.arguments(n)));self.calls.append((t,args));self.events.append(('CALL',t,args))
 def hook(self,t):
  assert t in (GATE,VIEW,CREATE,DROP);ordinal=len(self.calls)-(1 if self.calls[0][0]==ENTRY else 0);answer=provider(self.memory,self.c,t,self.calls[-1][1],ordinal)
  for i in range(5):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(answer)
def streams():
 result=[('original',struct.unpack('>119I',(q.O/'original-func_1502C1A4.bin').read_bytes()))]
 for label in ('selected','selected-generic','selected-generated'):
  b,refs=q.payload(q.O/(label+'-owner.o'),q.FN);result.append((label,tuple(q.bound_blob(b,refs,q.symbols()))))
 assert result[0][1]==result[2][1]==result[3][1] and len(result[1][1])==118;return result
def corpus():
 for fail,count,mode,seed in itertools.product(range(9),(0,1,25),range(8),(0,1)):
  yield Case(count,mode,seed,fail,3,-150,1,mode%6,phase=seed*8)
 for cc,presence,viewmax,handle in itertools.product((-32768,-151,-150,-149,0,32767),(0,1,0x100,0x8000,0xffff),(-0x80000000,-1,0,1,3,0x7fffffff),(0,1)):
  seed=(cc+presence)&31;yield Case(25,seed%8,seed,0,viewmax,cc,presence,handle,phase=(seed&1)*8)
 for value in range(256):
  for field in (4,5,0x66,0x65,0x123,0x88,1,2):yield Case(1,(field+value)%8,value%16,0,3,-150,0x100,value%6,field,value,(value&1)*8)
def full(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.current_pc,m.delay_of,m.all_accesses
def visible(m):return public(m.memory),tuple(m.r[i] for i in (*range(16,24),28,29,30,31)),m.f[20:],m.calls
def main():
 ss=streams();coverage=[set() for _ in ss];cases=0;maximum=0
 for c in corpus():
  initial=fixture(c);expected,calls=reference(initial,c);models=[]
  for j,(label,words) in enumerate(ss):
   m=Oracle(words,initial,c);saved=m.r[:];sf=m.f[:];m.run();assert public(m.memory)==public(expected) and m.calls==calls,(cases,c,label,m.calls,calls)
   assert all(m.r[i]==saved[i] for i in (*range(16,24),28,29,30,31)) and m.f[20:]==sf[20:];coverage[j]|=m.visits;models.append(m)
  assert all(visible(m)==visible(models[0]) for m in models[1:]);assert full(models[0])==full(models[2])==full(models[3]);maximum=max(maximum,len(calls));cases+=1
  if cases%256==0:print('guest cases',cases,flush=True)
 connected=0;rom=(q.R/'conker/conker.us.bin').read_bytes();window=0x1501932c;end=window+8;callwords=struct.unpack_from('>2I',rom,0x467dc)
 for c in (Case(0),Case(25,5,1),Case(1,7,1,viewmax=0),Case(1,3,1,handle=3)):
  initial=fixture(c);expected,calls=reference(initial,c)
  for _,words in ss:
   code=dict(zip(range(ENTRY,ENTRY+4*len(words),4),words));code[end]=0;m=Oracle(callwords,initial,c,entry=window,connected=code);m.code=WindowCode(m.code,m);m.code.ends=(end,)
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Missing original caller continuation')
   assert m.calls==[(ENTRY,())]+calls and public(m.memory)==public(expected) and m.r[31]==end;connected+=1
 cuts=0
 for c in (Case(0),Case(1,5,1,viewmax=0)):
  initial=fixture(c);base=Oracle(ss[0][1],initial,c);base.run()
  for cut in range(base.all_accesses+1):
   models=[]
   for j in (0,2,3):
    m=Oracle(ss[j][1],initial,c);m.cut=cut
    try:m.run()
    except AccessBoundary:assert m.all_accesses==cut
    else:assert cut==base.all_accesses
    models.append(m);cuts+=1
   assert full(models[0])==full(models[1])==full(models[2])
 return q.report('guest-screen',dict(function=q.FN,cases=cases,executions=cases*4,coverage_words=[len(c) for c in coverage],caller_window_executions=connected,fault_prefix_executions=cuts,maximum_provider_calls=maximum,all_public_bytes_saved_state_calls_and_five_constructor_words_equal=True,original_and_both_padders_full_machine_equal=True,all256_values_in_six_actor_and_two_global_bytes=True,signed_CC_boundaries_unsigned_presence_high_bits_and_dynamic_signed_limits=True,late_handle_and_id_reloads_and_provider_alias_mutations=True,view_queries_continue_after_first_success=True,all_five_outgoing_homes_and_volatile_GPR_FPR_clobbers=True,scope='Ordinary accessible actor and opaque handle storage, disjoint private frame, ABI providers without caller-PC dependence; no complete provider/gameplay claim.',source_installed=False,matching_credit=0))
if __name__=='__main__':main()
