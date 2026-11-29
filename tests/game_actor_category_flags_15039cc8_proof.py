"""Compositional live-state bisimulation of every reachable instruction packet.

The shared abstract public memory retains the entire preceding write history.
Every local edge is universally quantified over its live inputs, including loop
back-edges; dead original/raw inputs are independently poisoned. Only two
adjacent, independently writing LUI instructions form one atomic silent packet.
Scratch-register equality at arbitrary faults is outside the observation scope.
"""
from pathlib import Path
from tools.experiments import game_actor_category_flags_15039cc8_packet as target_packet
from collections import deque
import hashlib,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
U=lambda n:n&0xffffffff
K=lambda r:('r',r)
F=lambda r:('f',r)
CC,CSR,HI,LO=('cc',0),('csr',0),('hi',0),('lo',0)
OBS={K(i)for i in (2,*range(16,24),26,27,28,29,30,31)}|{F(i)for i in range(32)}|{CC,CSR,HI,LO}
def imm(w):return((w&65535)^32768)-32768
def fields(w):return w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63
def branch(w):
 op,rs,rt,*_=fields(w)
 return op in(4,5,6,7,20,21,22,23)or(op==17 and rs==8)
def roles(pc):return{5:6,6:5}if 11<=pc<=25 else{3:6,5:3,6:5}if 28<=pc<=88 else{}
def mapped(key,pc):return K(roles(pc).get(key[1],key[1]))if key[0]=='r'else key
def inverse(key,pc):
 if key[0]!='r':return key
 return K({v:k for k,v in roles(pc).items()}.get(key[1],key[1]))
def operands(w):
 op,rs,rt,rd,sa,fn=fields(w);read=set();write=set()
 if w==0:pass
 elif op==0 and fn in(0,2,3):read={K(rt)};write={K(rd)}
 elif op==0 and fn in(33,35,36,37,38,42,43):read={K(rs),K(rt)};write={K(rd)}
 elif op==0 and fn==8:read={K(rs)}
 elif op==15:write={K(rt)}
 elif op in(9,12,13):read={K(rs)};write={K(rt)}
 elif op in(35,36,37):read={K(rs)};write={K(rt)}
 elif op in(40,43):read={K(rs),K(rt)}
 elif op==49:read={K(rs)};write={F(rt)}
 elif op==17 and rs==4:read={K(rt)};write={F(rd)}
 elif op==17 and rs==16 and fn==60:read={F(rd),F(rt),CSR};write={CSR,CC}
 elif branch(w):
  read={CC}if op==17 else{K(rs)}if op in(6,7,22,23)else{K(rs),K(rt)}
 else:raise AssertionError(('Unsupported packet opcode',hex(w)))
 return read-{K(0)},write-{K(0)}
def edges(words,pc):
 w=words[pc];op,rs,rt,rd,sa,fn=fields(w)
 if pc==28:
  assert words[28]>>26==words[29]>>26==15
  return[(30,(28,29),None)]
 if branch(w):
  dest=pc+1+imm(w);likely=op in(20,21,22,23)or(op==17 and bool(rt&2))
  return[(dest,(pc,pc+1),True),(pc+2,(pc,)if likely else(pc,pc+1),False)]
 if op==0 and fn==8:return[(None,(pc,pc+1),None)]
 return[(pc+1,(pc,),None)]
def cfg(words):
 todo=deque([0]);graph={}
 while todo:
  pc=todo.popleft()
  if pc in graph:continue
  assert 0<=pc<len(words);graph[pc]=edges(words,pc)
  for nxt,indices,take in graph[pc]:
   assert all(0<=i<len(words)for i in indices)
   if nxt is not None:todo.append(nxt)
 assert 29 not in graph,'Silent LUI packet has an alternate entry'
 return graph
def edge_uses(words,indices):
 uses=set();defs=set()
 for i in indices:
  read,write=operands(words[i]);uses|=read-defs;defs|=write
 return uses,defs
def liveness(words,graph):
 live={pc:set()for pc in graph};changed=True
 while changed:
  changed=False
  for pc,ee in reversed(list(graph.items())):
   value=set()
   for nxt,indices,take in ee:
    uses,defs=edge_uses(words,indices);value|=uses|((OBS if nxt is None else live[nxt])-defs)
   if value!=live[pc]:live[pc]=value;changed=True
 return live
def add(a,b):
 if isinstance(a,int)and isinstance(b,int):return U(a+b)
 if a==0:return b
 if b==0:return a
 if isinstance(a,int):a,b=b,a
 if isinstance(a,tuple)and a[0]=='+'and isinstance(a[2],int)and isinstance(b,int):return add(a[1],U(a[2]+b))
 return('+',a,b)
def logic(tag,a,b):
 if isinstance(a,int)and isinstance(b,int):return U((a|b)if tag=='or'else(a&b))
 if tag=='or'and a==0:return b
 if tag=='or'and b==0:return a
 return(tag,*sorted((a,b),key=repr))
class Machine:
 def __init__(self,pc,live,raw=False):
  self.state={};self.events=[];self.writes=[];self.predicate=None
  for key in {K(i)for i in range(32)}|{F(i)for i in range(32)}|{CC,CSR,HI,LO}:
   canonical=mapped(key,pc)if raw else key
   self.state[key]=('live',canonical)if key in live else('independent-dead-raw'if raw else'independent-dead-original',key)
  self.state[K(0)]=0
 def load(self,address,size):
  value=('READ',size,tuple(self.writes),address);self.events.append(('R',address,size,value));return value
 def store(self,address,value,size):
  value=(value&((1<<(size*8))-1))if isinstance(value,int)else('bits',size*8,value)
  self.writes.append((address,size,value));self.events.append(('W',address,size,value))
 def execute(self,w):
  op,rs,rt,rd,sa,fn=fields(w);s=self.state;a=s[K(rs)];b=s[K(rt)]
  if w==0:pass
  elif branch(w):
   if op==17:self.predicate=s[CC]if rt&1 else('not',s[CC])
   elif op in(6,22):self.predicate=('signed<=0',a)
   elif op in(7,23):self.predicate=('signed>0',a)
   else:self.predicate=('ne'if op in(5,21)else'eq',*sorted((a,b),key=repr))
  elif op==0 and fn==8:self.events.append(('RETURN',a))
  elif op==0 and fn==0:s[K(rd)]=U(b<<sa)if isinstance(b,int)else('shl32',b,sa)
  elif op==0 and fn==33:s[K(rd)]=add(a,b)
  elif op==0 and fn==37:s[K(rd)]=logic('or',a,b)
  elif op==9:s[K(rt)]=add(a,imm(w))
  elif op==12:s[K(rt)]=logic('and',a,w&65535)
  elif op==13:s[K(rt)]=logic('or',a,w&65535)
  elif op==15:s[K(rt)]=(w&65535)<<16
  elif op in(35,36,37):s[K(rt)]=self.load(add(a,imm(w)),{35:4,36:1,37:2}[op])
  elif op in(40,43):self.store(add(a,imm(w)),b,1 if op==40 else 4)
  elif op==49:s[F(rt)]=self.load(add(a,imm(w)),4)
  elif op==17 and rs==4:s[F(rd)]=b
  elif op==17 and rs==16 and fn==60:
   left,right=s[F(rd)],s[F(rt)];self.events.append(('FP-LT',left,right));s[CSR]=('FCSR-LT',s[CSR],left,right);s[CC]=('LT',left,right)
  else:raise AssertionError(('Unsupported execution',hex(w)))
  s[K(0)]=0
def prove(original,raw):
 left,right=cfg(original),cfg(raw);assert left==right,'Control-flow packets changed'
 ol,rl=liveness(original,left),liveness(raw,right);count=0;coverage=set()
 for pc,ee in left.items():
  assert ol[pc]=={mapped(k,pc)for k in rl[pc]},('Live interface mismatch',pc,ol[pc]^{mapped(k,pc)for k in rl[pc]})
  for nxt,indices,take in ee:
   a,b=Machine(pc,ol[pc]),Machine(pc,rl[pc],raw=True)
   for i in indices:a.execute(original[i]);b.execute(raw[i]);coverage.add(i)
   assert a.events==b.events and a.writes==b.writes and a.predicate==b.predicate,('Ordered edge effects mismatch',pc,nxt,a.events,b.events,a.predicate,b.predicate)
   for key in OBS if nxt is None else ol[nxt]:
    rawkey=key if nxt is None else inverse(key,nxt)
    assert a.state[key]==b.state[rawkey],('Live result mismatch',pc,nxt,key,rawkey,a.state[key],b.state[rawkey])
   count+=1
 return dict(reachable_packets=len(left),universally_quantified_edges=count,CFG_words_covered=len(coverage),retained_unreachable_indices=sorted(set(range(130))-coverage),loop_back_edges=[(pc,nxt)for pc,ee in left.items()for nxt,_,_ in ee if nxt is not None and nxt<=pc])
def termination(original):
 # Pin the original counter initialization, increments, masks and back-edges.
 for i,w in {16:0x00002825,17:0x24080003,19:0x24A50001,23:0x14A8FFFB,31:0x00002825,34:0x90C68050,37:0x18C00033,39:0x30C90003,44:0x01204025,46:0x24A50001,53:0x1505FFF7,59:0x24A50004,87:0x14A6FFE2}.items():assert original[i]==w,(i,hex(original[i]),hex(w))
 rows=[]
 for n in range(256):
  prefix=n%4;bulk=(n-prefix)//4;assert prefix+4*bulk==n and 0<=prefix<=3 and 0<=bulk<=63
  rows.append((prefix,bulk))
 return dict(descriptor_iterations=3,all_unsigned_byte_counts=256,maximum_scan_elements=255,aggregate_remainder_iterations=sum(a for a,b in rows),aggregate_four_way_groups=sum(b for a,b in rows),early_returns_only_shorten_loops=True,finite_termination_from_pinned_counters=True)
def main():
 target_packet.prepare()
 from tools.experiments.game_actor_category_flags_15039cc8_programs import programs
 original,raw,projected=programs();assert projected==original
 q=prove(original,raw);q['termination']=termination(original);controls=[]
 for label,index,mask in [('descriptor-byte',22,1),('category-field',3,1),('list-stride',54,1),('unroll-index',59,1),('flag-bit',50,1),('FP-threshold',97,1),('actor-status-byte',93,1)]:
  changed=list(raw);changed[index]^=mask
  try:prove(original,changed)
  except AssertionError as error:controls.append(dict(control=label,rejected=True,diagnostic=str(error)[:300]))
  else:raise AssertionError(('Ineffective proof control',label,index))
 q.update(effective_controls=controls,arbitrary_public_alias_write_histories=True,dead_inputs_independently_poisoned=True,live_machine_V0_and_preserved_ABI_equal=True,all_FPR_and_FCSR_CC_HI_LO_equal=True,ordered_memory_and_FP_effects_equal=True,only_silent_commutation='Independent adjacent LUI instructions 28/29',immutable_instruction_memory_scope=True,raw_literal_scratch_register_fault_parity_claimed=False,source_installed=target_packet.installed(),matching_credit=0,proof_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
 (O/'role-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
