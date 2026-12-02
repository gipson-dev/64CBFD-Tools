"""All-path loop-step proof with exact escaped byte spans and preserved o32 state.

Scope is ordinary valid disjoint objects and nontrapping FP with immutable
retail literals. Every helper may rewrite all previously escaped descriptor
and payload bytes. FP operand order and operations between calls are retained.
Internal caller link PCs and unobserved caller-saved temporaries are not API
outputs. No asynchronous-memory, MMIO or enabled-trap/fault-prefix claim.
"""
from collections import Counter
import itertools,json,struct,subprocess
from tools.experiments import game_ten_effect_burst_1515b674_compile as r
from tools.experiments import game_ten_effect_burst_1515b674_packet as target_packet
from tools.experiments.game_ground_ring_spawner_1515af90_semantics import Ground
from tools.experiments.game_timed_point_effect_15156b54_block import Symbolic,add,eq,s32,mask
from tools.experiments.game_registered_model_renderer_15157420_block import bit_or
from tools.experiments.game_actor_classifier_candidates import sections
RNG,RF,SELECT,FACTORY,COPY=0x150ADA20,0x150ADA68,0x151D8E20,0x1515548C,0x10022EC0
TABLE=0x8008FD04;DESC=('S',-92);PAYLOAD=('S',-120)
LITERALS=bytes.fromhex('44C560003C23D70A3A83126F43F4800043968000');POOL=LITERALS+bytes(12)
CONSTANTS={0x800A6458+4*i:int.from_bytes(LITERALS[i*4:i*4+4],'big')for i in range(5)}
class Burst(Ground):
 def __init__(self,words,choices,loop_start,loop_branch):
  super().__init__(words,choices);self.start=loop_start;self.end=loop_branch;self.escaped={}
 def get(self,p,n,record=True):
  if p in CONSTANTS:
   assert n==4;self.literal_reads.append((p,4));return CONSTANTS[p]
  return super().get(p,n,record)
 def instruction(self,w):
  op,rs,rt=w>>26,w>>21&31,w>>16&31;imm=((w&65535)^32768)-32768
  if op==37:self.r[rt]=self.get(add(self.r[rs],imm),2)
  elif op==61:
   p=add(self.r[rs],imm);assert rt%2==0;self.put(p,self.f[rt+1],4);self.put(add(p,4),self.f[rt],4)
  elif op==53:
   p=add(self.r[rs],imm);assert rt%2==0;self.f[rt+1]=self.get(p,4);self.f[rt]=self.get(add(p,4),4)
  else:super().instruction(w)
  self.r[0]=0
 def call(self,target,callback=False):
  n=0 if callback else{RNG:0,RF:0,SELECT:0,FACTORY:7,COPY:3}[target]
  args=tuple(self.r[4+i]if i<4 else self.get(add(self.r[29],4*i),4,False)for i in range(n))
  if target==FACTORY:
   assert args==(DESC,2,0,0,24,255,1);self.escaped[DESC]=88
  elif target==COPY:
   assert args[1:]==(PAYLOAD,24);self.escaped[PAYLOAD]=24
  self.flush();observed=tuple((p,n,self.get(p,n,False))for p,n in sorted(self.escaped.items(),key=repr))
  self.events.append(('CALL','callback'if callback else target,target,args,observed));self.calls+=1
  for p,n in self.escaped.items():self.put(p,('ESCAPED',self.calls,p),n,False)
  self.epoch+=1;self.public={}
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=('CLOBBER',self.calls,i)
  self.f[:20]=[('CLOBBER_F',self.calls,i)for i in range(20)];self.hi=self.lo=('CLOBBER_HILO',self.calls)
  self.r[2]=('RNG',self.calls)if target==RNG else('RETURN',self.calls)
  if target==RF:self.f[0]=('RESULT_F',RF,self.calls)
  for i in range(4):self.put(add(self.r[29],4*i),('HOME',self.calls,i),4,False)
 def run_until(self,stop):
  steps=0
  while self.pc<len(self.words):
   i=self.pc
   if i==stop:return
   steps+=1;assert steps<300
   w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
   if op==3 or op==0 and w&63==9:
    callback=op==0;target=self.r[rs]if callback else 0x10000000|((w&0x3FFFFFF)<<2)
    self.r[31]=('LINK',i+2);self.instruction(self.words[i+1]);self.call(target,callback);self.pc=i+2
   elif op==0 and w&63==8:
    self.instruction(self.words[i+1]);assert self.r[rs]==self.initial[31]
    assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30))and self.f[20:]==self.initial_f[20:]
    self.flush();return 'RETURN'
   elif op in(4,5):
    a,b=self.r[rs],self.r[rt]
    if a==b or isinstance(a,int)and isinstance(b,int):taken=a==b if op==4 else a!=b
    else:
     pred=('EQ'if op==4 else'NE',tuple(sorted((a,b),key=repr)));taken=next(self.choices);self.path.append((pred,taken))
    self.instruction(self.words[i+1]);self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
   elif op==0 and w&63==13:raise AssertionError('Retail BREAK unexpectedly reachable')
   else:self.instruction(w);self.pc=i+1
  raise AssertionError('No boundary')
 def prefix(self):
  self.run_until(self.start);self.flush()
  return tuple(self.events),dict(self.stack),tuple(self.r[i]for i in(*range(16,24),28,29,30)),tuple(self.f[20:])
 def iteration(self,arbitrary):
  self.run_until(self.start)
  if arbitrary:
   self.r[16]=('SIGNED',16,('ARBITRARY_COUNTER',))
   for p,n in((DESC,88),(PAYLOAD,24)):self.put(p,('INVARIANT',p),n,False)
   self.escaped={DESC:88,PAYLOAD:24}
  self.events=[];self.fp=[];self.read_events=[];self.literal_reads=[];old=self.r[16]
  self.run_until(self.end);w=self.words[self.end];assert w>>26==5 and w>>21&31==2 and w>>16&31==0
  pred=('NE',eq(self.r[2],0)[1]);self.instruction(self.words[self.end+1]);self.flush();self.pc=self.end+2
  assert self.r[2]==old
  state=(tuple(self.path),tuple(self.events),pred,self.r[16],dict(self.stack),tuple(self.r[i]for i in(*range(17,24),28,29,30)),tuple(self.f[20:]))
  assert self.run_until(None)=='RETURN'
  return state

def inputs():
 obj=r.O/'replay-original-target.o';q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(r.O/'original-func_1515B674.s')],cwd=r.R,capture_output=True,text=True)
 assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN);pool=sections(r.O/'selected-owner.o')['.rodata'][1];assert pool==POOL
 syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};syms['.rodata']=0x800A6458
 a=tuple(r.bound_blob(rb,rr,syms));b=tuple(r.bound_blob(ob,orr,syms));assert len(a)==196 and len(b)==200 and struct.pack('>200I',*b)==(r.O/'original-func_1515B674.bin').read_bytes()
 return a,b,rb,rr,ob,orr

def compare(a,b):
 assert Burst(a,(),79,179).prefix()==Burst(b,(),83,183).prefix(),'Prefix'
 n=0
 for arbitrary in(False,True):
  for choices in itertools.product((False,True),repeat=3):
   aa=Burst(a,choices,79,179).iteration(arbitrary);bb=Burst(b,choices,83,183).iteration(arbitrary)
   for label,x,y in zip(('branches','observations','backedge predicate','counter','private bytes','saved GPRs','saved FPRs'),aa,bb):
    if x!=y:
     if label in('private bytes',):
      keys=[p for p in set(x)|set(y)if x.get(p)!=y.get(p)];detail=repr([(p,x.get(p),y.get(p))for p in sorted(keys,key=repr)[:3]])
     else:detail=repr((x,y))[:3000]
     raise AssertionError((label,arbitrary,choices,detail))
   n+=1
 return n
