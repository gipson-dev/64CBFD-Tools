"""Dispatcher model, mutable callback services and the real registered integer provider."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_object_group_callbacks_15113e54_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests import game_record_halfword_approach_oracle as provider
ENTRY,PROVIDER=0x15113E54,0x151193F4
A,B,TA,TB,MARK=0x50000,0x70000,0x90000,0xB0000,0x110000
SERVICE_A,SERVICE_B=0x1F000000,0x1F000100
SYMS={n:r[1] for _,n,r,_ in symbol_rows((p.B/'conker/build/conker.us.elf').read_bytes()) if n}
TOTAL,TAIL,OBJECTS,GROUPS,TABLE=(SYMS[n] for n in ('D_800DBEF0','D_800DBF98','D_800DBEF4','D_80087380','D_800D23C0'))
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
H=lambda v:((v&65535)^32768)-32768
COUNTERS=((0,0),(1,0),(3,0),(4,1),(0,1),(0x80000000,0x7fffffff),(0x7fffffff,0x80000000))
class Mismatch(AssertionError):pass
class Unmapped(AssertionError):pass
@dataclass(frozen=True)
class Case:
 first:int=0;groups:int=1;pattern:int=0;mode:int=0;provider:int=0;scenario:int=0;alias:int=0;arg0:int=1;phase:int=0;seed:int=0;extended:int=0
def cases():
 for i,(first,groups,pattern,mode) in enumerate(itertools.product(range(7),(-1,0,1,3),range(4),range(7))):yield Case(first,groups,pattern,mode,0,0,0,1,8*(i&1),i%7)
 for i,(first,groups,pattern,scenario) in enumerate(itertools.product(range(7),(-1,0,1,3),range(4),range(4))):yield Case(first,groups,pattern,0,1,scenario,0,1,8*(i&1),i%7)
 for alias in (1,2):yield Case(groups=1,alias=alias)
 for arg in (0,0xffffffff,0x80000000,0x7fffffff):yield Case(first=2,groups=3,pattern=3,mode=5,arg0=arg)
 for connected in (0,1):yield Case(groups=1,provider=connected,extended=1)
def bases(c):return ((TABLE-0x80 if c.alias==2 else A),B,(A+0x58 if c.alias==1 else TA),TB)
def public(m):return {a:v for a,v in m.items() if not STACK-4096<=a<STACK+2304}
def fixture(c):
 a,b,ta,tb=bases(c);m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-4096,2304)}
 for base,size in ((a,16*0xA0),(b,16*0xA0),(ta,3*24),(tb,3*24),(MARK,4)):
  m.update({base+i:(i*29+c.seed*11+0x5a)&255 for i in range(size)})
 for block,base in enumerate((a,b)):
  for i in range(16):
   at=base+i*0xA0;scenario=(i+c.scenario)%7
   current=(0,10,-10,-10,10,10,0)[scenario];step=(0,1,7,17,7,17,-1)[scenario];rate=0 if scenario in (0,1) else 1;scale=-256 if scenario in (4,5) else 256
   origin=0 if (i+c.seed)&1 else U(0x80000000|(current&65535))
   fn=PROVIDER if c.provider else (SERVICE_A if i%2==0 else SERVICE_B)
   for off,value,n in ((0x12,current,2),(0x38,fn,4),(0x3C,rate<<16,4),(0x5A,(-3,-1,0,1,7,15,32767)[(i+c.seed)%7],2),(0x5C,20+i+block,2),(0x5E,-20-i,2),(0x73,0xFC|(i%4),1),(0x7C,step,4),(0x80,scale,4),(0x84,origin,4)):put(m,at+off,U(value),n)
   m[at+0x6E]=1 if c.pattern==1 and i%3==0 else 0;m[at+0x6F]=0 if c.pattern==2 and i%3==1 else 0x40|(i&0x80)
 for block,base in enumerate((ta,tb)):
  for row in range(3):
   at=base+row*24;count=(3,0,1,8)[c.pattern];put(m,at,0,2);put(m,at+2,count,2);put(m,at+4,0)
   for j in range(8):
    index=(row*3+j+block)%16;kind=1 if c.pattern==3 and j%3==1 else 2
    put(m,at+8+j*2,(kind<<12)|index,2)
   if c.pattern==2 and row==1:put(m,at+8,0x1000,2)
 if c.extended:
  put(m,ta+2,10,2)
  for j in range(8):put(m,ta+8+2*j,0x2000+j,2)
  put(m,ta+24,0x2008,2);put(m,ta+26,0x2009,2)
 if c.alias:
  put(m,ta+2,2,2);put(m,ta+8,0x2001,2);put(m,ta+10,0x2000,2)
  put(m,ta+22,0x40,2) if c.alias==1 else None
  put(m,a+0xA0+0x5A,0,2);put(m,a+0xA0+0x80,tb if c.alias==2 else 17)
  m[a+0x6E]=0;m[a+0x6F]=0x40;m[a+0xA0+0x6E]=0;m[a+0xA0+0x6F]=0x40
 total,tail=COUNTERS[c.first]
 for addr,value in ((TOTAL,total),(TAIL,tail),(OBJECTS,a),(GROUPS,c.groups),(TABLE,ta),(MARK,0)):put(m,addr,U(value))
 return m
def effect(m,c,fn,record,ordinal,home):
 if fn==PROVIDER:
  expected=provider.reference(m,provider.Case(base=record));m.clear();m.update(expected);return
 assert fn in (SERVICE_A,SERVICE_B);put(m,MARK,U(read(m,MARK)+1))
 if ordinal!=1:return
 a,b,ta,tb=bases(c)
 if c.mode==1:put(m,OBJECTS,b);put(m,TOTAL,0);put(m,TAIL,0)
 elif c.mode==2:put(m,TABLE,tb);put(m,GROUPS,2)
 elif c.mode==3:
  put(m,read(m,TABLE)+2,0,2)
  for off,value,n in ((0x5A,-7,2),(0x5C,11,2),(0x5E,-13,2),(0x80,127,4)):put(m,record+off,U(value),n)
 elif c.mode==4:put(m,GROUPS,0xffffffff)
 elif c.mode==5:
  m[read(m,OBJECTS)+2*0xA0+0x6E]=1;put(m,read(m,TABLE)+10,0x2005,2)
 elif c.mode==6:
  for i in range(4):put(m,home+4*i,0xB5000000+i);put(m,home-64+4*i,0xB6000000+i)
def reference(initial,c,home=None):
 m=dict(initial);calls=[];ordinal=0
 def call(fn,record):
  nonlocal ordinal
  ordinal+=1;calls.append((fn,(record,)));effect(m,c,fn,record,ordinal,STACK+c.phase if home is None else home)
 def active(record):return m[record+0x6F]&0x40==0x40 and m[record+0x6E]==0
 count=S(U(read(m,TOTAL)-read(m,TAIL)))
 assert -16<=count<=16
 for i in range(max(count,0)):
  record=U(read(m,OBJECTS)+i*0xA0)
  if active(record):call(read(m,record+0x38),record)
 cached=[0,0,0,0];index=0;outer_count=S(read(m,GROUPS));table=read(m,TABLE);entry=table
 while index<outer_count:
  assert index<16
  if read(m,entry+8,2)>>12==2:
   limit=read(m,entry+2,2);member=0
   if limit>0:
    while True:
     assert member<64
     packed=read(m,U(table+index*24+member*2+8),2)
     if packed>>12==2:
      record=U(read(m,OBJECTS)+(packed&4095)*0xA0)
      if active(record):
       if member:
        for off,value,n in zip((0x5A,0x5C,0x5E,0x80),cached,(2,2,2,4)):put(m,record+off,U(value),n)
       call(read(m,record+0x38),record);table=read(m,TABLE);entry=U(table+index*24);limit=read(m,entry+2,2)
      if member==0:cached=[H(read(m,record+off,2)) for off in (0x5A,0x5C,0x5E)]+[read(m,record+0x80)]
     member+=1
     if member>=limit:break
    outer_count=S(read(m,GROUPS))
  index+=1;entry=U(entry+24)
 return m,calls,U(outer_count)
def provider_code(raw=False):
 if raw:
  blob=(p.O/'registered-provider-raw.bin').read_bytes();assert p.hashlib.sha256(blob).hexdigest()=='75ee1936079c6e53d007dab8bf6bd8939c4d9b8bdb6d7ab937b2acb7e96b92bb'
 else:blob=(p.O/'original-provider-func_151193F4.bin').read_bytes()
 return dict(zip(range(PROVIDER,PROVIDER+len(blob),4),struct.unpack('>'+str(len(blob)//4)+'I',blob)))
class Machine(FactoryOracle):
 def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None,provider_raw=False):
  self.c=c;self.callback_ordinal=0;code=provider_code(provider_raw) if c.provider else {}
  if connected:code.update(connected)
  super().__init__(words,fixture(c) if memory is None else memory,c,entry=entry,s=SYMS,arguments=(U(c.arg0),) if arguments is None else arguments,connected=code)
  self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:]
 def get(self,a,n):
  if hasattr(self,'memory') and any(a+i not in self.memory for i in range(n)):raise Unmapped(('read',hex(a),n))
  return super().get(a,n)
 def put(self,a,v,n):
  if hasattr(self,'memory') and any(a+i not in self.memory for i in range(n)):raise Unmapped(('write',hex(a),n))
  return super().put(a,v,n)
 def record_call(self,t):
  assert t in (SERVICE_A,SERVICE_B,PROVIDER),('Unexpected callback',hex(t));args=tuple(map(U,self.arguments(1)));self.callback_ordinal+=1;self.calls.append((t,args));self.events.append(('CALL',t,args))
 def hook(self,t):
  assert t!=PROVIDER;effect(self.memory,self.c,t,self.calls[-1][1][0],self.callback_ordinal,self.target_home)
  for i in range(4):self.put(self.r[29]+4*i,0xA5000000+i,4)
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xA6000000+reg
  self.f[:20]=[0xA7000000+i for i in range(20)];self.hi,self.lo=0x87654321,0x12345678
def streams():return [bound_blob(*p.payload(p.O/n,p.FN),SYMS) for n in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def state(m):return (m.r,m.f,m.memory,m.trace,m.calls,m.hi,m.lo,m.current_pc,m.delay_of,getattr(m,'dispatched_word',None))
def observable(m):return (public(m.memory),m.r[2],m.r[16:24],m.r[28:],m.f[20:],m.calls,m.trace)
def verify(words,c,provider_raw=False):
 m=Machine(words,c,entry=ENTRY,provider_raw=provider_raw).run();expected,calls,result=reference(m.initial,c)
 if m.calls!=calls:raise Mismatch(('callback sequence',c,m.calls,calls))
 if public(m.memory)!=public(expected):raise Mismatch(('public memory',c,[hex(a) for a in public(expected) if m.memory.get(a)!=expected[a]][:20]))
 if m.r[2]!=result:raise Mismatch(('incidental emitted V0 differs',c,hex(m.r[2]),hex(result)))
 assert m.r[16:24]==m.initial_regs[16:24] and m.r[28:]==m.initial_regs[28:] and m.f[20:]==m.initial_fprs[20:]
 return m
def main():
 programs=streams();assert programs[0]==programs[2]==programs[3] and programs[1]!=programs[0];assert struct.pack('>127I',*programs[0])==(p.O/'original-target.bin').read_bytes()
 corpus=list(cases());seen=set();provider_seen=set();calls=0;provider_calls=0
 for i,c in enumerate(corpus):
  original=verify(programs[0],c);seen.update(original.visits);calls+=len(original.calls);provider_seen.update(original.visits&set(range(PROVIDER,PROVIDER+224,4)))
  if c.provider:provider_calls+=len(original.calls)
  for index,words in enumerate(programs[1:],1):assert observable(verify(words,c,provider_raw=index==1))==observable(original)
  if (i+1)%256==0:print(json.dumps(dict(guest_cases_completed=i+1)),flush=True)
 controls=[]
 tests=[('count_subtract',18,programs[0][18]^2),('first_flags',next(i for i,w in enumerate(programs[0]) if w>>26==36 and w&65535==0x6F),None),('group_type',50,programs[0][50]^1),('object_stride',41,programs[0][41]^4),('copy_x',next(i for i,w in enumerate(programs[0]) if w>>26==41 and w&65535==0x5A),None)]
 for label,index,wrong in tests:
  bad=programs[0][:];bad[index]=wrong if wrong is not None else (bad[index]&~65535)|(0x6E if label=='first_flags' else 0x5C)
  for c in corpus:
   try:verify(bad,c)
   except (Mismatch,Unmapped):controls.append(dict(label=label,index=index,case=vars(c)));break
  else:raise AssertionError(('Ineffective semantic control',label))
 cuts=0
 for c in (Case(first=2,groups=0),Case(first=0,groups=1,provider=1,scenario=2),Case(groups=1,alias=1),Case(groups=1,alias=2)):
  full=Machine(programs[0],c).run()
  for cut in range(full.all_accesses):
   runs=[]
   for words in (programs[0],programs[2],programs[3]):
    m=Machine(words,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError(('unfired prefix cut',cut))
    runs.append(m)
   assert all(state(m)==state(runs[0]) for m in runs);cuts+=1
 target_seen=seen&set(range(ENTRY,ENTRY+508,4));assert len(target_seen)==127
 out=dict(function=p.FN,cases=len(corpus),executions=len(corpus)*4,streams=4,target_words_visited=len(target_seen),actual_provider_words_visited=len(provider_seen),actual_provider_calls_in_original_cases=provider_calls,callback_calls_in_original_cases=calls,one_argument_callbacks_and_targets_checked=True,helper_global_reloads_and_cached_fields_checked=True,raw_target_with_raw_previously_guarded_provider_compared=True,raw_and_padded_public_RAM_return_saved_state_and_access_order_equal=True,literal_padded_fault_prefix_triples=cuts,semantic_controls=controls,table_count_and_global_table_pointer_aliases_guest_only=True,incoming_and_outgoing_home_mutations_guest_only=True,all_other_registered_callback_bodies_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'guest-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
