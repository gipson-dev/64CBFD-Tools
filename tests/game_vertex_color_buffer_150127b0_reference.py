"""Bounded original/raw-C execution and independent ordered byte semantics."""

from tools.experiments import game_vertex_color_buffer_150127b0_packet as target_packet
from pathlib import Path
from dataclasses import dataclass,replace
import hashlib,itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x150127b0;ALLOC=0x10003c40;COLLECT=0x15012c84;SCAN=0x15012ed8;ZERO=0x100226f0
CONTEXT=0x800b0df0;DL=0x800b0e00;SOURCES=0x800b0e10;REMAPS=0x800b0e30;COUNTS=0x800b0e34;GROUPS=0x800b0e38;LENGTHS=0x800b0e40;ACTORCOUNT=0x800dbef0;ACTORS=0x800dbef4
POOL=0x800be510;TABLE=0x800be520;OFFSETS=0x800be524;CURSOR=0x800be528;ENV=0x800be530;COMMANDS=0x800be550;ENVCNT=0x800be564
CTRL=0x30000;ACT=0x32000;VERT=0x34000;COUNTSBUF=0x38000;LISTS=0x38100;DESC=0x39000;INDICES=0x3b000;DISPLAY=0x3c000;HEAP=0x50000
u32=lambda n:n&0xffffffff
signed=lambda n:(u32(n)^0x80000000)-0x80000000
class MemoryBoundary(Exception):pass
def get(m,p,n=4):
 p=u32(p)
 if p%n or any(p+i not in m for i in range(n)):raise MemoryBoundary(('R',p,n))
 return read(m,p,n)
def store(m,p,v,n=4):
 p=u32(p)
 if p%n or any(p+i not in m for i in range(n)):raise MemoryBoundary(('W',p,n))
 put(m,p,v,n)
@dataclass(frozen=True)
class Case:
 flags:int=7;mask:int=15;actors:int=3;groups:int=7;pattern:int=0;fail:int=0;mutation:int=0;phase:int=0;seed:int=0;alias:int=0
def fixture(c):
 m={STACK+c.phase+i:(i*17+165)&255 for i in range(-512,256)}
 for p,n in ((CONTEXT-16,128),(ACTORCOUNT-16,32),(POOL-16,128),(CTRL,128),(ACT,0x600),(VERT,0x3000),(COUNTSBUF,32),(LISTS,64),(DESC,0x1000),(INDICES,0x1000),(DISPLAY,128),(HEAP,0x16000)):
  m.update({p+i:(i*29+c.seed*13+90)&255 for i in range(n)})
 for p,v in ((CONTEXT,CTRL),(DL,DISPLAY),(REMAPS,LISTS),(COUNTS,COUNTSBUF),(ACTORCOUNT,c.actors),(ACTORS,ACT),(POOL,0xdead0000),(TABLE,0xdead0004),(OFFSETS,0xdead0008)):
  store(m,p,v)
 m[CTRL+33]=c.flags;m[GROUPS]=c.groups;store(m,CURSOR,0xa5f0,2);m[ENVCNT]=0xa5
 for i,n in enumerate((2,0,1,3)):
  store(m,SOURCES+4*i,VERT+i*0x100 if c.mask>>i&1 else 0);store(m,LENGTHS+4*i,n)
 for i in range(7):
  n=(2,0,1,3,0,2,1)[(i+c.pattern)%7]
  store(m,ACT+160*i+22,n,2);store(m,ACT+160*i+40,VERT+(i+4)*0x100)
 for i in range(8):
  m[COUNTSBUF+i]=(0,1,2)[(i+c.pattern)%3]
  store(m,LISTS+4*i,DESC+i*0x100)
  for j in range(2):
   p=DESC+i*0x100+12*j;store(m,p,0xface0000+i*16+j);store(m,p+4,INDICES+i*0x100+j*0x40)
   count=(0,1,3,-1)[(i+j+c.pattern)%4];store(m,p+8,count)
   for k,v in enumerate((2,0,1,2)):store(m,INDICES+i*0x100+j*0x40+2*k,v,2)
 # One retained command, two environment commands and a terminator.
 for i,(a,b)in enumerate(((0xe7000000,0),(0xfb000000,0x12345678),(0xfb000000,0x9abcdef0),(0xdf000000,0))):store(m,DISPLAY+8*i,a);store(m,DISPLAY+8*i+4,b)
 return m
def public(m):return{p:v for p,v in m.items()if not STACK-1024<=p<STACK+512}
class Semantics:
 def __init__(self,m,c):self.m=dict(m);self.c=c;self.calls=[];self.allocations=0;self.collected=0
 def effect(self,t,ordinal):
  m=self.m;c=self.c
  if c.mutation==1 and t==ALLOC and ordinal==1:m[CTRL+33]=c.flags^3
  if c.mutation==2 and t==COLLECT and ordinal==1:
   store(m,SOURCES+4,VERT+0x100);store(m,LENGTHS+4,2);m[CTRL+33]=c.flags^2
  if c.mutation==3 and t==COLLECT and ordinal==1:store(m,ACTORCOUNT,1);store(m,ACTORS,ACT+160)
  if c.mutation==4 and t==ALLOC and ordinal==2:m[GROUPS]=min(8,c.groups+1)
  if c.mutation==5 and t==ZERO:m[GROUPS]=max(0,c.groups-1)
  if c.mutation==6 and t==ALLOC and ordinal>=3:
   store(m,COUNTS,COUNTSBUF+8)
   for i in range(8):m[COUNTSBUF+8+i]=1
  if c.mutation==7 and t==ALLOC and ordinal>=4:
   store(m,REMAPS,LISTS+32)
   for i in range(8):store(m,LISTS+32+4*i,DESC+i*0x100+12)
  if c.mutation==8 and t==ALLOC and ordinal>=4:store(m,SOURCES,VERT+0x100);store(m,ACTORS,ACT+160)
  if c.mutation in (9,10)and t==COLLECT and ordinal==1:store(m,CURSOR,32768 if c.mutation==9 else 65535,2)
 def call(self,t,*a):
  a=tuple(map(u32,a));self.calls.append((t,a));m=self.m
  if t==ALLOC:
   self.allocations+=1;self.effect(t,self.allocations)
   if self.allocations==4 and self.c.alias:return {1:INDICES,2:DESC+8,3:TABLE+3,4:VERT+45,5:DESC+7}[self.c.alias]
   return 0 if self.c.fail==self.allocations else HEAP+(self.allocations-1)*0x1000
  if t==ZERO:
   for i in range(a[1]):store(m,a[0]+i,0,1)
   self.effect(t,1);return 0xdeadbeef
  if t==COLLECT:
   for i in range(a[1]):
    for ch in range(3):store(m,get(m,POOL)+3*get(m,CURSOR,2)+ch,get(m,a[0]+16*i+12+ch,1),1)
    store(m,CURSOR,get(m,CURSOR,2)+1,2)
   self.collected+=1;self.effect(t,self.collected);return 0xdeadbeef
  assert t==SCAN
  n=0;p=a[0]
  while signed(get(m,p)>>24 if get(m,p)>>24<128 else (get(m,p)>>24)-256)!=-33:
   if get(m,p)>>24==0xfb:
    slot=get(m,ENVCNT,1);store(m,COMMANDS+2*slot,n,2)
    store(m,ENV+3*slot,get(m,p+4)>>24,1);store(m,ENV+3*slot+1,get(m,p+4)>>16,1)
    v=get(m,p+4);store(m,ENVCNT,slot+1,1);store(m,ENV+3*slot+2,v>>8,1)
   n+=1;p+=8
  return n
 def run(self):
  m=self.m;store(m,TABLE,0);flags=get(m,get(m,CONTEXT)+33,1)
  if not flags:return
  total=0
  if flags&1:total=u32(sum(get(m,LENGTHS+4*i)for i in range(4)))
  if flags&2:
   for i in range(max(0,signed(get(m,ACTORCOUNT)))):total=u32(total+get(m,get(m,ACTORS)+160*i+22,2))
  answer=self.call(ALLOC,u32(total*3),1,0,0);store(m,POOL,answer)
  if not answer:store(m,POOL+4,0);return
  store(m,CURSOR,0,2);store(m,ENVCNT,0,1);flags=get(m,get(m,CONTEXT)+33,1)
  if flags&1:
   for i in range(4):
    source=get(m,SOURCES+4*i)
    if source:
     v=u32(get(m,POOL)+3*get(m,CURSOR,2));count=get(m,LENGTHS+4*i);store(m,POOL+4*i,v);self.call(COLLECT,source,count)
    else:store(m,POOL+4*i,0)
   flags=get(m,get(m,CONTEXT)+33,1)
  if flags&2:
   answer=self.call(ALLOC,u32(get(m,ACTORCOUNT)*2),1,0,0);store(m,OFFSETS,answer)
   i=0
   while i<signed(get(m,ACTORCOUNT)):
    n=get(m,get(m,ACTORS)+160*i+22,2)
    if n:
     v=get(m,CURSOR,2);store(m,get(m,OFFSETS)+2*i,v,2)
     p=get(m,ACTORS)+160*i;self.call(COLLECT,get(m,p+40),get(m,p+22,2))
    else:store(m,get(m,OFFSETS)+2*i,0xffff,2)
    i+=1
  if get(m,get(m,CONTEXT)+33,1)&4:
   answer=self.call(ALLOC,get(m,GROUPS,1)*4,1,0,0);store(m,TABLE,answer);self.call(ZERO,answer,get(m,GROUPS,1)*4)
   i=0;groupCount=get(m,GROUPS,1)
   while i<groupCount:
    n=get(m,get(m,COUNTS)+i,1)
    if n:
     answer=self.call(ALLOC,n*4,1,0,0);store(m,get(m,TABLE)+4*i,answer)
     record=get(m,get(m,REMAPS)+4*i);j=0
     while j<get(m,get(m,COUNTS)+i,1):
      answer=self.call(ALLOC,u32(get(m,record+8)*3),1,0,0);store(m,get(m,get(m,TABLE)+4*i)+4*j,answer)
      vertices=get(m,SOURCES+4*i)if i<4 else get(m,get(m,ACTORS)+160*(i-4)+40)
      k=0
      while k<signed(get(m,record+8)):
       for ch in range(3):
        # Values are read before the destination store; every component reloads.
        dest=get(m,get(m,get(m,TABLE)+4*i)+4*j)+3*k+ch
        v=get(m,vertices+16*get(m,get(m,record+4)+2*k,2)+12+ch,1);store(m,dest,v,1)
       k+=1
      j+=1;record+=12
     groupCount=get(m,GROUPS,1)
    i+=1
  self.call(SCAN,get(m,DL))
class Oracle(FactoryOracle):
 def __init__(self,w,c,connected=None):
  self.c=c;self.sem=Semantics(fixture(c),c)
  super().__init__(w,self.sem.m,c,entry=ENTRY,arguments=(),connected=connected)
  self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
 def get(self,p,n):get(self.memory,p,n);return super().get(p,n)
 def put(self,p,v,n):
  if self.recording and(p%n or any(p+i not in self.memory for i in range(n))):raise MemoryBoundary(('W',p,n))
  super().put(p,v,n)
 def record_call(self,t):
  a=tuple(self.arguments({ALLOC:4,COLLECT:2,SCAN:1,ZERO:2}[t]));self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):
  self.sem.m=self.memory;v=self.sem.call(t,*self.calls[-1][1])
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=u32(v)
def finish(m):
 try:m.run();return None
 except MemoryBoundary as e:return e.args
def streams(label):
 target_packet.prepare()
 d,rr=payload(O/(label+'-owner.o'),'func_150127B0');special=dict(allocate_memory=ALLOC,bzero=ZERO)
 syms={n:special[n]if n in special else int(n.rsplit('_',1)[1],16)for v in rr.values()for _,n in v}
 return list(struct.unpack('>309I',(O/'original-function.bin').read_bytes())),bound_blob(d,rr,syms)
def cases():
 for flags,mask,actors,groups in itertools.product((0,1,2,3,4,5,6,7,8,0x80,0xff),(0,1,14,15),(-1,0,3),(0,1,7)):
  yield Case(flags=flags,mask=mask,actors=actors,groups=groups,seed=flags+mask,pattern=flags%4)
 for fail in range(1,12):yield Case(fail=fail)
 for mutation,flags in itertools.product(range(1,9),(1,2,4,7)):yield Case(mutation=mutation,flags=flags)
 for phase in (0,8):yield Case(phase=phase,seed=21)
def main():
 target_packet.prepare()
 label=sys.argv[1]if len(sys.argv)>1 else 'shape9';ws=streams(label);count=0;faults=0;visits=set()
 for c in cases():
  expected=Semantics(fixture(c),c)
  try:expected.run();wanted=None
  except MemoryBoundary as e:wanted=e.args
  for w in ws:
   m=Oracle(w,c);failure=finish(m)
   assert public(m.memory)==public(expected.m),(label,c,'memory',[(hex(p),v,expected.m.get(p))for p,v in public(m.memory).items()if v!=expected.m.get(p)][:12])
   assert (m.calls,failure)==(expected.calls,wanted),(label,c,'calls/fault',m.calls,expected.calls,failure,wanted)
   if failure is None:assert all(m.r[i]==m.initial_gpr[i]for i in (*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
   visits.update(set(m.visits)&set(range(ENTRY,ENTRY+4*len(w),4)))
  count+=1;faults+=int(wanted is not None)
 q=dict(candidate=label,cases=count,executions=2*count,fault_cases=faults,union_reachable_target_words=len(visits),independent_ordered_RGB_and_allocation_model=True,public_memory_and_ordered_calls_equal=True,all_saved_registers_restored_on_normal_returns=True,ABI='void(void)',source_installed=target_packet.installed(),matching_credit=0)
 (O/('replay-'+label+'-guest.json')).write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
