"""Closed opcode proof and inductive arbitrary-length first-opcode scan.

Ordered arbitrary public reads/stores and FP operators are compared literally.
Each loop transition quantifies a fresh byte and arbitrary scan index. Scratch
GPRs outside the invariant receive independent universal values in each stream.
This is scoped to an unexposed private frame disjoint from public object views;
literal scratch-GPR/EPC fault states and native C on invalid states are excluded.
"""
from pathlib import Path
from tools.experiments import game_state_command_update_150f5a54_packet as target_packet
from collections import deque
import copy,hashlib,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_paired_ground_constructor_match import payload
U=lambda v:v&0xffffffff
PRESERVED=(*range(16,24),26,27,28,29,30,31)
class NeedChoice(Exception):
 def __init__(self,predicate):self.predicate=predicate
def add(a,b):
 if isinstance(a,int)and isinstance(b,int):return U(a+b)
 if b==0:return a
 if a==0:return b
 if isinstance(a,tuple)and a[0]=='+'and isinstance(b,int)and isinstance(a[2],int):return add(a[1],U(a[2]+b))
 if isinstance(a,int):a,b=b,a
 return('+',a,b)
def band(a,b):return a&b if isinstance(a,int)else('and',a,b)
def bor(a,b):
 if isinstance(a,int)and isinstance(b,int):return a|b
 if a==0:return b
 if b==0:return a
 return('or',*sorted((a,b),key=repr))
def shl(a,b):return U(a<<b)if isinstance(a,int)else('shl32',a,b)
def eq(a,b):
 if a==b:return True
 if isinstance(a,int)and isinstance(b,int):return False
 return('eq',*sorted((a,b),key=repr))
def neg(p):return not p if isinstance(p,bool)else('not',p)
class Machine:
 def __init__(self,words,choices,phase=0):
  self.words=words;self.pc=0;self.choices=list(choices);self.ci=0;self.steps=0;self.events=[];self.predicates=[];self.loads=0;self.visits=set();self.h=0x1000000+phase
  self.r=[('initial-GPR',i)for i in range(32)];self.r[0]=0;self.r[4]=('node',);self.r[5]=('actor',);self.r[29]=self.h;self.before=self.r[:]
  self.f=[('initial-FPR',i)for i in range(32)];self.fcsr=('initial-FCSR',);self.condition=('initial-CC',);self.hi=('initial-HI',);self.lo=('initial-LO',)
  self.memory={self.h+i:('private-initial',i)for i in range(-24,16,4)}
 def private(self,p):return isinstance(p,int)and self.h-24<=p<self.h+16
 def load(self,p,n):
  if self.private(p):assert n==4 and p%4==0;v=self.memory[p]
  else:v=('public-load',self.loads,n);self.loads+=1
  self.events.append(('R',p,n,v));return v
 def store(self,p,n,v):
  if isinstance(v,int):v&=(1<<(8*n))-1
  self.events.append(('W',p,n,v))
  if self.private(p):assert n==4 and p%4==0;self.memory[p]=v
 def execute(self,i):
  self.visits.add(i);w=self.words[i];op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=((w&65535)^32768)-32768
  if w==0:pass
  elif op==9:self.r[rt]=add(self.r[rs],imm)
  elif op==15:self.r[rt]=(w&65535)<<16
  elif op==12:self.r[rt]=band(self.r[rs],w&65535)
  elif op==13:self.r[rt]=bor(self.r[rs],w&65535)
  elif op==0 and fn==0:self.r[rd]=shl(self.r[rt],fd)
  elif op==0 and fn==33:self.r[rd]=add(self.r[rs],self.r[rt])
  elif op==0 and fn==37:self.r[rd]=bor(self.r[rs],self.r[rt])
  elif op in(32,35,37):
   n={32:1,35:4,37:2}[op];v=self.load(add(self.r[rs],imm),n);self.r[rt]=('sign8',v)if op==32 else v
  elif op==43:self.store(add(self.r[rs],imm),4,self.r[rt])
  elif op==49:self.f[rt]=self.load(add(self.r[rs],imm),4)
  elif op==57:self.store(add(self.r[rs],imm),4,self.f[rt])
  elif op==17 and rs==4:self.f[rd]=self.r[rt]
  elif op==17 and rs==0:self.r[rt]=self.f[rd]
  elif op==17 and rs==16 and fn in(0,1,2,3,13,60):
   args=(self.f[rd],)if fn==13 else(self.f[rd],self.f[rt]);self.events.append(('FP',fn,args));self.fcsr=('FCSR',self.fcsr,fn,args)
   if fn==60:self.condition=('LT',*args)
   else:self.f[fd]=('TRUNC.W.S',*args)if fn==13 else('FP-result',fn,*args)
  else:raise AssertionError(('Unsupported opcode',i,hex(w)))
  self.r[0]=0
 def choose(self,p):
  if isinstance(p,bool):return p
  self.predicates.append(p)
  if self.ci==len(self.choices):raise NeedChoice(p)
  take=self.choices[self.ci];self.ci+=1;return take
 def run(self,stops=()):
  while self.pc is not None and self.pc not in stops:
   self.steps+=1;assert self.steps<1024,'Unbounded execution outside proved scan block'
   i=self.pc;self.visits.add(i);w=self.words[i];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63;imm=((w&65535)^32768)-32768
   if op in(4,5,20,21)or(op==17 and rs==8):
    if op==17:p=self.condition if rt&1 else neg(self.condition);likely=bool(rt&2)
    else:p=eq(self.r[rs],self.r[rt]);p=neg(p)if op in(5,21)else p;likely=op in(20,21)
    take=self.choose(p)
    if take or not likely:self.execute(i+1)
    self.pc=i+1+imm if take else i+2
   elif op==0 and fn==8:
    assert rs==31 and self.r[31]==self.before[31];self.execute(i+1);self.pc=None
   else:self.execute(i);self.pc=i+1
  return self
 def observation(self):return self.events,self.memory,self.f,self.fcsr,self.condition,self.hi,self.lo,tuple(self.r[j]for j in PRESERVED)
def initial(words,choices,phase):return Machine(words,choices,phase).run((69,))
def roles(words):
 assert words[70]>>26==0 and words[70]&63==0 and(words[70]>>16&31)==4
 assert words[73]>>26==9 and(words[73]&65535)==65535
 counter=words[73]>>16&31;sentinel=words[74]>>21&31;flag=words[87]>>21&31
 assert words[74]>>26==4 and words[80]>>26==21 and(words[80]>>21&31)==sentinel
 assert words[82]>>26==4 and(words[82]>>21&31)==counter and words[85]>>26==21 and(words[85]>>21&31)==counter
 return dict(index=4,commands=3,counter=counter,sentinel=sentinel,flag=flag)
def invariant(m,role):return{key:m.r[reg]for key,reg in role.items()}
def poison_loop(m,role,label):
 keep=set(role.values())|set(PRESERVED)|{0};m.r[4]=('arbitrary-index-I',)
 for i in range(32):
  if i not in keep:m.r[i]=('independent-dead-GPR',label,i)
 return m
def pair_observation(a,b):assert a.observation()==b.observation(),('Observation mismatch',a.pc,b.pc)
def terminal(a,b):
 assert a.pc is b.pc is None and a.r[2]==b.r[2]==0
 pair_observation(a,b)
 for m in(a,b):assert all(m.r[j]==m.before[j]for j in PRESERVED)
def suffix_pair(a,b,extra,stops=()):
 aa,bb=copy.deepcopy(a),copy.deepcopy(b)
 for m in(aa,bb):
  m.choices=m.choices[:m.ci]+list(extra)
  if m.pc in stops:
   assert m.pc==77 and m.words[77]>>26==0 and m.words[77]&63==0
   m.execute(77);m.pc=78
  m.run(stops)
 assert aa.predicates==bb.predicates
 return aa,bb
def prove(retail,raw,phase=0):
 assert len(retail)==len(raw)==109;rr,sr=roles(retail),roles(raw);queue=deque([()]);leaves=0;inductive=0;covered=[set(),set()]
 while queue:
  choices=queue.popleft();instances=[];needed=[]
  for words in(retail,raw):
   try:instances.append(initial(words,choices,phase))
   except NeedChoice as e:needed.append(e.predicate)
  if needed:
   assert len(needed)==2 and needed[0]==needed[1]
   queue.extend(((*choices,False),(*choices,True)));continue
  a,b=instances;assert a.predicates==b.predicates
  pair_observation(a,b)
  if a.pc is None:
   terminal(a,b);leaves+=1
   for j,m in enumerate((a,b)):covered[j]|=m.visits
   continue
  assert a.pc==b.pc==69 and a.r[4]==b.r[4]==0
  # First opcode matches: the complete suffix reaches the normal return.
  x,y=suffix_pair(a,b,(True,));terminal(x,y);leaves+=1
  for j,m in enumerate((x,y)):covered[j]|=m.visits
  # First opcode differs: index advances to one and enters the inner scan.
  x,y=suffix_pair(a,b,(False,),(77,));assert x.pc==y.pc==77
  pair_observation(x,y);left,right=invariant(x,rr),invariant(y,sr);assert left==right and left['counter']==0 and left['index']==1 and left['sentinel']==0xfffffff2
  x,y=poison_loop(x,rr,'retail'),poison_loop(y,sr,'raw')
  # Arbitrary many nonmatching bytes: one universally quantified transition
  # preserves the live invariant and increments only the index modulo 2^32.
  xx,yy=suffix_pair(x,y,(True,),(77,));pair_observation(xx,yy)
  expected=dict(invariant(x,rr),index=add(('arbitrary-index-I',),1))
  assert invariant(xx,rr)==invariant(yy,sr)==expected,('Loop invariant',invariant(xx,rr),invariant(yy,sr),expected)
  for j,m in enumerate((xx,yy)):covered[j]|=m.visits
  for before,after in((x,xx),(y,yy)):
   assert after.memory==before.memory and after.f==before.f and after.fcsr==before.fcsr
   new=after.events[len(before.events):];assert len(new)==1 and new[0][0]=='R'and new[0][2]==1
  # A matching byte annuls the increment. All subsequent code is interpreted;
  # independent poisons prove that dead GPRs need no hidden invariant.
  xx,yy=suffix_pair(x,y,(False,));terminal(xx,yy);leaves+=1;inductive+=1
  for j,m in enumerate((xx,yy)):covered[j]|=m.visits
 assert inductive>0
 assert set(range(109))-covered[0]=={7,52,62,84,86}
 assert set(range(109))-covered[1]=={6,52,62,84,86}
 return dict(terminal_structural_cases=leaves,inductive_loop_cases=inductive,original_covered_indices=sorted(covered[0]),raw_covered_indices=sorted(covered[1]))
def main():
 target_packet.prepare()
 retail=list(struct.unpack('>109I',(O/'original-function.bin').read_bytes()));blob,refs=payload(O/'selected-owner.o','func_150F5A54');assert not refs;raw=list(struct.unpack('>109I',blob));q=prove(retail,raw);phase8=prove(retail,raw,8);assert q==phase8;controls=[]
 mutations=[('wrong-coordinate-scale',next(i for i,w in enumerate(raw)if w==0x3c014268),0x3c014264),('wrong-state-offset',next(i for i,w in enumerate(raw)if w>>26==35 and w&65535==0x38),None),('wrong-frame',0,0x27bdfff0),('wrong-loop-count',69,0x24020002)]
 i=next(i for i,w in enumerate(raw)if w>>26==17 and w>>21&31==16 and w&63==3);w=raw[i];mutations.append(('reversed-FP-division',i,(w&~((31<<11)|(31<<16)))|((w>>11&31)<<16)|((w>>16&31)<<11)))
 mutations.append(('wrong-loop-delay-increment',81,(raw[81]&0xffff0000)|2))
 for label,i,value in mutations:
  bad=raw[:];bad[i]=bad[i]^4 if value is None else value
  try:prove(retail,bad)
  except (AssertionError,NeedChoice):controls.append(label)
  else:raise AssertionError(('Ineffective proof control',label))
 q.update(stack_phases=2,total_terminal_structural_cases=q['terminal_structural_cases']*2,total_inductive_loop_cases=q['inductive_loop_cases']*2,raw_words=109,retail_words=109,frame=24,all104_CFG_reachable_words_proved=True,retail_retained_unreachable_indices=[7,52,62,84,86],arbitrary_public_loads_and_public_alias_histories=True,ordered_public_private_memory_and_FP_operators_equal=True,all_terminal_FPRs_FCSR_CC_HI_LO_and_preserved_GPRs_equal=True,arbitrary_length_scan_induction=True,loop_entry_dead_GPRs_independently_universal=True,private_frame_disjoint_ABI_scope=True,literal_scratch_GPR_EPC_fault_parity_claimed=False,native_invalid_state_definedness_claimed=False,effective_controls=controls,proof_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'cfg-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
