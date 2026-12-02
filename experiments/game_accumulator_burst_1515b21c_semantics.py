"""All-path accumulator-loop induction with exact escaped spans and o32 saves.

Scope is ordinary valid disjoint objects and nontrapping FP, with verified
immutable retail literals. Literal loads may be hoisted or coalesced; every
effective FP operand, operation between helpers, mutable read and public write
is retained. Helpers may rewrite every public value and previously escaped
descriptor byte. The private payload is only read by the verified original
memcpy; that helper writes its destination and retains no source pointer.
The factory sees exactly the separate 112-byte descriptor. Raw F20 is dead
on each loop entry and overwritten before use; it is not a loop invariant. No asynchronous-memory, MMIO, enabled-trap, portable
fault-prefix or unconditional-termination claim is made.
"""
from collections import Counter
import itertools,json,struct,subprocess
from tools.experiments import game_accumulator_burst_1515b21c_compile as r
from tools.experiments import game_accumulator_burst_1515b21c_packet as target_packet
from tools.experiments.game_ground_ring_spawner_1515af90_semantics import Ground
from tools.experiments.game_timed_point_effect_15156b54_block import add,eq
from tools.experiments.game_actor_classifier_candidates import sections
RNG,RF,FACTORY,COPY=0x150ADA20,0x150ADA68,0x151303BC,0x10022EC0
DESC,PAYLOAD=('S',-116),('S',-156)
CONSTANTS=dict(zip(range(0x800A6438,0x800A6458,4),(0x3F99999A,0x3F555555,0x3D75C28F,0x3D8F5C29,0x3E19999A,0x3DCCCCCD,0x447B4000,0x3A83126F)))
POOL_BASE=0x800A6438
def loop_edges(words):
 back=[i for i,w in enumerate(words)if w>>26==17 and w>>21&31==8 and w&0x8000];assert len(back)==1
 end=back[0];start=end+1+(((words[end]&65535)^32768)-32768);assert words[start]>>26==3 and (0x10000000|((words[start]&0x3FFFFFF)<<2))==RF
 return start,end
class Accumulator(Ground):
 def __init__(self,words,choices,constants,temporary_fp=()):
  super().__init__(words,choices);self.r[4]=('OWNER',);self.initial=self.r[:];self.constants=constants;self.start,self.end=loop_edges(words);self.literal_bindings=[];self.temporary_fp=temporary_fp
 def get(self,p,n,record=True):
  if p in self.constants:
   assert n==4;value=self.constants[p];self.literal_bindings.append((p,value));self.literal_reads.append((p,4));return value
  return super().get(p,n,record)
 def instruction(self,w):
  op,rs,rt=w>>26,w>>21&31,w>>16&31;offset=((w&65535)^32768)-32768
  if op==37:self.r[rt]=self.get(add(self.r[rs],offset),2)
  elif op==61:
   p=add(self.r[rs],offset);assert rt%2==0;self.put(p,self.f[rt+1],4);self.put(add(p,4),self.f[rt],4)
  elif op==53:
   p=add(self.r[rs],offset);assert rt%2==0;self.f[rt+1]=self.get(p,4);self.f[rt]=self.get(add(p,4),4)
  elif op==17 and rs==16 and w&63==60:
   self.condition=('LT_S',self.f[w>>11&31],self.f[rt]);self.fp.append(self.condition)
  elif op==17 and rs==16 and w&63==6:self.f[w>>6&31]=self.f[w>>11&31]
  else:super().instruction(w)
  self.r[0]=0
 def call(self,target):
  assert target in(RNG,RF,FACTORY,COPY),hex(target);n=3 if target in(FACTORY,COPY)else 0
  args=tuple(self.r[4+i]for i in range(n))
  if target==FACTORY:assert args==(DESC,2,40);self.escaped[DESC]=112
  if target==COPY:assert args[1:]==(PAYLOAD,40)
  self.flush();observed=tuple((p,n,self.get(p,n,False))for p,n in sorted(self.escaped.items(),key=repr))
  payload=self.get(PAYLOAD,40,False)if target==COPY else None
  self.events.append(('CALL',target,args,observed,payload));self.calls+=1
  for p,n in self.escaped.items():self.put(p,('ESCAPED',self.calls,p),n,False)
  self.epoch+=1;self.public={}
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=('CLOBBER',self.calls,j)
  self.f[:20]=[('CLOBBER_F',self.calls,j)for j in range(20)];self.hi=self.lo=('CLOBBER_HILO',self.calls);self.r[2]=('RNG',self.calls)if target==RNG else('RETURN',self.calls)
  if target==RF:self.f[0]=('RESULT_F',RF,self.calls)
  for j in range(4):self.put(add(self.r[29],4*j),('HOME',self.calls,j),4,False)
 def run_until(self,stop=None):
  steps=0
  while self.pc<len(self.words):
   i=self.pc
   if i==stop:return 'STOP'
   steps+=1;assert steps<400
   w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
   if op==3:
    self.r[31]=('LINK',i+2);self.instruction(self.words[i+1]);self.call(0x10000000|((w&0x3FFFFFF)<<2));self.pc=i+2
   elif op==0 and w&63==8:
    target=self.r[rs];self.instruction(self.words[i+1]);assert target==self.initial[31]
    assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30))and self.f[20:]==self.initial_f[20:]
    self.flush();return 'RETURN'
   elif op in(4,5):
    a,b=self.r[rs],self.r[rt]
    if a==b or isinstance(a,int)and isinstance(b,int):equal=a==b
    else:equal=next(self.choices);self.path.append((eq(a,b),equal))
    taken=equal if op==4 else not equal;self.instruction(self.words[i+1]);self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
   elif op==17 and rs==8:
    value=next(self.choices);self.path.append((self.condition,value));taken=value==bool(rt&1)
    if taken or not rt&2:self.instruction(self.words[i+1])
    self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
   elif op==0 and w&63==13:raise AssertionError('Nonzero constant divisor reached BREAK')
   else:self.instruction(w);self.pc=i+1
  raise AssertionError('No boundary')
 def prefix(self):
  result=self.run_until(self.start);self.flush();buffers=(self.get(DESC,112,False),self.get(PAYLOAD,40,False))if result=='STOP'else None
  return result,tuple(self.path),tuple(self.events),buffers
 def iteration(self,arbitrary,previous_payload_escape):
  assert self.run_until(self.start)=='STOP'
  if arbitrary:
   for p,n in((DESC,112),(PAYLOAD,40)):self.put(p,('LOOP_INVARIANT',p),n,False)
   self.escaped={DESC:112}
   assert not previous_payload_escape,'The original byte-copy helper cannot retain its source'
   for j in self.temporary_fp:self.f[j]=('ARBITRARY_DEAD_LOOP_FP',j)
  saved_gpr=self.r[16:24];saved_fp=self.f[20:];self.events=[];self.fp=[];self.read_events=[];self.literal_reads=[];self.path=[]
  assert self.run_until(self.end)=='STOP';self.flush();assert self.r[16:24]==saved_gpr and all(self.f[j]==saved_fp[j-20]for j in range(20,32)if j not in self.temporary_fp),'Loop-carried register lifetime'
  state=(tuple(self.path),tuple(self.events),self.condition,self.get(DESC,112,False),self.get(PAYLOAD,40,False),dict(self.public))
  self.instruction(self.words[self.end+1]);self.pc=self.end+2;assert self.run_until()=='RETURN'
  return state
def inputs():
 obj=r.O/'replay-original-target.o';q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(r.O/'original-func_1515B21C.s')],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN);syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};syms['.rodata']=POOL_BASE
 raw=tuple(r.bound_blob(rb,rr,syms));truth=tuple(r.bound_blob(ob,orr,syms));assert len(raw)==len(truth)==246 and struct.pack('>246I',*truth)==(r.O/'original-func_1515B21C.bin').read_bytes()
 pool=sections(r.O/'selected-owner.o')['.rodata'][1];constants={POOL_BASE+i:int.from_bytes(pool[i:i+4],'big')for i in range(0,len(pool),4)}
 return raw,truth,constants,rb,rr,ob,orr
def compare(raw,truth,constants):
 cases=0
 # False threshold returns without any helper; true threshold initializes once.
 for choices in((False,),*((True,a,b)for a,b in itertools.product((False,True),repeat=2))):
  a=Accumulator(raw,choices,constants).prefix();b=Accumulator(truth,choices,CONSTANTS).prefix();assert a==b,('Prefix',choices,a,b);cases+=1
 for arbitrary,escaped in((False,False),(True,False)):
  for flags in itertools.product((False,True),repeat=2):
   for null in(False,True):
    choices=(True,*flags,null)
    a=Accumulator(raw,choices,constants,(20,)).iteration(arbitrary,escaped);b=Accumulator(truth,choices,CONSTANTS).iteration(arbitrary,escaped)
    for label,x,y in zip(('branches','observations','backedge condition','descriptor','payload','public state'),a,b):
     assert x==y,(label,arbitrary,escaped,flags,null,repr(x)[:2000],repr(y)[:2000])
    cases+=1
 return cases
