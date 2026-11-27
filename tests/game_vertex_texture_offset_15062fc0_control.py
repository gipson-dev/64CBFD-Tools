"""All-value paired SSA proof of closed GPR roles and integer ADDU order."""
from collections import deque
MASK=0xffffffff
signed=lambda n:((n&65535)^32768)-32768
def expression(op,*args):
 if op=='add':
  if all(isinstance(v,int)for v in args):return sum(args)&MASK
  if args[0]==0:return args[1]
  if args[1]==0:return args[0]
  args=tuple(sorted(args,key=repr))
 if op=='shl':
  if args[0]==0:return 0
  if args[1]==0:return args[0]
  if isinstance(args[0],int):return args[0]<<args[1]&MASK
 return(op,*args)
def roles(w):
 op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
 if op==0:
  if fn==8:return{rs},set()
  if fn in(0,2,3):return{rt},{rd}
  assert fn in(33,35,36,37,42),hex(w);return{rs,rt},{rd}
 if op in(4,5,20,21):return{rs,rt},set()
 if op in(1,6,7,22,23):return{rs},set()
 if op==15:return set(),{rt}
 if op in(9,11,12,13,32,33,35,36,37):return{rs},{rt}
 if op in(40,41,43):return{rs,rt},set()
 raise AssertionError(('Unqualified instruction',hex(w)))
def branch(w):return w>>26 in(1,4,5,6,7,20,21,22,23)or(w>>26==0 and w&63==8)
def edges(words,state):
 i,pending=state;w=words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
 if pending is not None:
  assert not branch(w),'Control in delay slot'
  return[(-1,None)]if pending==-1 else[(pending,None)]
 if op==0 and w&63==8:
  assert rs==31;return[(i+1,-1)]
 if not branch(w):return[(i+1,None)]
 target=i+1+signed(w);fall=i+2;likely=op in(20,21,22,23)or(op==1 and rt in(2,3))
 if op in(4,20)and rs==rt:return[(i+1,target)]
 if op in(5,21)and rs==rt:return[(fall,None)]if likely else[(i+1,fall)]
 return[(i+1,target),(fall,None)]if likely else[(i+1,target),(i+1,fall)]
def live_sets(words):
 todo=[(0,None)];nodes={}
 while todo:
  state=todo.pop()
  if state in nodes or state[0]==-1:continue
  assert 0<=state[0]<len(words),state
  successors=edges(words,state);reads,writes=roles(words[state[0]]);nodes[state]=(reads-{0},writes-{0},successors);todo+=successors
 final={2,*range(16,24),28,29,30,31};live={state:set()for state in nodes};live[(-1,None)]=final
 changed=True
 while changed:
  changed=False
  for state,(reads,writes,successors)in nodes.items():
   value=reads|(set().union(*(live[s]for s in successors))-writes)
   if value!=live[state]:live[state]=value;changed=True
 return live,nodes
def operation(w,regs,load):
 op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
 if branch(w):return
 if op in(35,36):
  address=expression('add',regs[rs],signed(w)&MASK);regs[rt]=load(address,4 if op==35 else 1);return
 if op==43:return('W',expression('add',regs[rs],signed(w)&MASK),4,regs[rt])
 if op==15:regs[rt]=(w&65535)<<16;return
 if op==9:regs[rt]=expression('add',regs[rs],signed(w)&MASK);return
 if op==11:regs[rt]=expression('ult',regs[rs],signed(w)&MASK);return
 if op==0:
  if fn==0:regs[rd]=expression('shl',regs[rt],sa)
  elif fn==33:regs[rd]=expression('add',regs[rs],regs[rt])
  else:raise AssertionError(('Unexpected opening operation',hex(w)))
 else:raise AssertionError(('Unexpected opening opcode',hex(w)))
 regs[0]=0
def predicate(w,regs):
 rs,rt=w>>21&31,w>>16&31
 assert w>>26 in(4,20),hex(w)
 return expression('eq',regs[rs],regs[rt])
def prove(raw,retail):
 assert len(raw)==len(retail)==106
 different=[i for i,(a,b)in enumerate(zip(raw,retail))if a!=b]
 assert all(i<0x74//4 or i==0xd0//4 for i in different)
 # Every remaining word is literally the same. The single later guard is
 # a commutative, non-trapping integer ADDU; it changes no operand value.
 a,b=raw[0xd0//4],retail[0xd0//4]
 assert a>>26==b>>26==0 and a&63==b&63==33 and a>>11&31==b>>11&31
 assert sorted((a>>21&31,a>>16&31))==sorted((b>>21&31,b>>16&31))
 live,nodes=live_sets(retail);initial=[0]+[('incoming',i)for i in range(1,32)]
 work=deque([(0,initial[:],initial[:],0,[])]);frontiers=[];branches=0;loads=0;stores=0
 while work:
  i,rr,tr,serial,path=work.popleft()
  if i>=0x74//4:
   for reg in live[(i,None)]:assert rr[reg]==tr[reg],('Live role mismatch',i,reg,rr[reg],tr[reg])
   frontiers.append(dict(index=i,path=path,live_GPRs=sorted(live[(i,None)])));continue
  wa,wb=raw[i],retail[i]
  if branch(wb):
   assert wa>>26==wb>>26 and signed(wa)==signed(wb)
   assert predicate(wa,rr)==predicate(wb,tr),('Different predicate',i)
   branches+=1;target=i+1+signed(wb);likely=wb>>26==20
   for taken in(True,False):
    ar,br=rr[:],tr[:];count=serial
    if taken or not likely:
     accesses=[]
     for w,regs in [(raw[i+1],ar),(retail[i+1],br)]:
      local=[]
      def load(addr,n):local.append(('R',addr,n));return('memory',count,n)
      result=operation(w,regs,load);local+=[]if result is None else[result];accesses.append(local)
     assert accesses[0]==accesses[1],('Delay access changed',i,accesses)
     loads+=sum(v[0]=='R'for v in accesses[0]);stores+=sum(v[0]=='W'for v in accesses[0]);count+=len(accesses[0])
    work.append((target if taken else i+2,ar,br,count,path+[(i,taken)]))
   continue
  accesses=[]
  for w,regs in[(wa,rr),(wb,tr)]:
   local=[]
   def load(addr,n):local.append(('R',addr,n));return('memory',serial,n)
   result=operation(w,regs,load);local+=[]if result is None else[result];accesses.append(local)
  assert accesses[0]==accesses[1],('Access changed',i,accesses)
  loads+=sum(v[0]=='R'for v in accesses[0]);stores+=sum(v[0]=='W'for v in accesses[0]);work.append((i+1,rr,tr,serial+len(accesses[0]),path))
 assert len(frontiers)==3 and branches==2
 return dict(all_value_SSA=True,opening_guard_words=20,integer_ADDU_operand_words=1,frontiers=frontiers,paired_symbolic_loads=loads,paired_symbolic_stores=stores,suffix_CFG_states=len(nodes),all_suffix_live_roles_equal=True,load_values_independently_unconstrained=True,aliasing_memory_accesses_inductively_equal=True,return_V0_and_callee_saved_roles_preserved=True,raw_literal_scratch_register_fault_parity_claimed=False,insertions=0,omissions=0)
def certify(raw,retail):
 assert sum(a!=b for a,b in zip(raw,retail))==21
 q=prove(raw,retail);controls=[]
 for name,index,value in [('wrong-current-bank-shift',4,raw[4]^(1<<6)),('wrong-inverse-bank-test',9,raw[9]^1),('wrong-live-period-register',3,(raw[3]&~(31<<16))|(7<<16)),('subtract-later-offset',0xd0//4,(raw[0xd0//4]&~63)|35)]:
  mutant=list(raw);mutant[index]=value
  try:prove(mutant,retail)
  except AssertionError:controls.append(name)
  else:raise AssertionError(('Ineffective proof control',name))
 q['effective_controls']=controls;return q
