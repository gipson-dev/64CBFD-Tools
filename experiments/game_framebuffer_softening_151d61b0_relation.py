"""Dependency-preserving schedules and inductive GPR equality, not a raw patch table.

Reuse the frozen N211 integer equality transfer in an isolated AST namespace.
Quiet mapped RAM, immutable instructions and no code-byte/PC introspection
are the normal-execution scope. Data buffers do not read the differing code.
Raw fault order/PC/volatile-register equality is deliberately not asserted.
"""
import ast,collections,hashlib,json,struct
from tools.experiments import game_framebuffer_softening_151d61b0_match as p
U=lambda n:n&0xffffffff
SI=lambda w:((w&65535)^32768)-32768
BASE='tools/experiments/game_sequence_time_bracket_15023de0_relation.py'
blob=(p.R/BASE).read_bytes();BASE_SHA=hashlib.sha256(blob).hexdigest()
assert BASE_SHA==json.loads((p.B/'fingerprints.json').read_bytes())['inputs'][BASE]
tree=ast.parse(blob);ns={};defs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('decode','copy_source','transfer')]
assert len(defs)==3;exec(compile(ast.Module(body=defs,type_ignores=[]),BASE,'exec'),ns)
old_decode=ns['decode']
def decode(w):
 if w>>26 in (6,7):return ('branch',w>>26),(w>>21&31,),None
 return old_decode(w)
ns['decode']=decode;transfer=ns['transfer']
def words(b):return [w[0] for w in struct.iter_unpack('>I',b)]
def field_mask(w):
 d,reads,write=decode(w)
 shifts={'shift':(16,11),'binary':(21,16,11),'return':(21,),'lui':(16,)}.get(d[0],(21,) if d[0]=='branch' and w>>26 in (6,7) else (21,16))
 mask=sum(31<<shift for shift in shifts)
 if d[0]=='branch':mask|=65535
 return U(mask)
def signature(w,ref):return decode(w)[0],w&U(~field_mask(w)),tuple(ref or ())
def reads_write(w):
 d,reads,write=decode(w);return set(reads),set() if write in (None,0) else {write}
def memory(w):
 d,reads,write=decode(w)
 if d[0] not in ('load','store'):return None
 size={32:1,33:2,35:4,36:1,37:2,40:1,41:2,43:4}[w>>26]
 return dict(kind=d[0],base=w>>21&31,offset=SI(w),size=size)
def commute(x,y):
 xr,xw=reads_write(x);yr,yw=reads_write(y)
 if xw&(yr|yw) or yw&(xr|xw):return False,'register dependency'
 dx,dy=decode(x)[0][0],decode(y)[0][0]
 if dx in ('branch','return') or dy in ('branch','return'):return False,'control barrier'
 a,b=memory(x),memory(y)
 if a and b and 'store' in (a['kind'],b['kind']):
  if a['base']!=b['base']:return False,'unknown RAM alias'
  left={U(a['offset']+i) for i in range(a['size'])};right={U(b['offset']+i) for i in range(b['size'])}
  if left&right:return False,'overlapping RAM bytes'
  return True,'same-base disjoint byte offsets modulo32'
 return True,'independent nontrapping integer/RAM operations'
def read_relation(e,x,y):
 dx,rx,wx=decode(x);dy,ry,wy=decode(y)
 if len(rx)!=len(ry):return None
 if all((u,v) in e for u,v in zip(rx,ry)):return False
 if dx[0]=='binary' and dx[1] in (33,36,37,38) and all((u,v) in e for u,v in zip(rx,ry[::-1])):return True
 return None
def raw_copy(e,w):
 assert w==0x00601025,'Only the observed pure V1-to-V0 return copy is omitted'
 return {(u,v) for u,v in e if u!=2}|{(2,v) for u,v in e if u==3}
def blocks(a,b):
 assert len(a)==155 and len(b)==154 and a[149]==0x00601025
 leaders={0,149};control={}
 for j,w in enumerate(b):
  d,reads,write=decode(w)
  if d[0]=='branch':
   assert w>>26 in (4,5,6,7),'Branch-likely annulment is outside this checker'
   assert j<149 and decode(a[j])[0]==d
   dest=j+1+SI(w);assert j+1+SI(a[j])==dest
   assert 0<=dest<154 and j+2<154
   leaders.update((dest,j+2));control[j]=('branch',[dest,j+2])
  elif d[0]=='return':
   assert j==152 and a[153]>>21&31==w>>21&31==31;control[j]=('return',[])
 order=sorted(leaders);result={}
 for n,start in enumerate(order):
  end=order[n+1] if n+1<len(order) else 154;ids=list(range(start,end));branches=[i for i in ids if i in control]
  assert len(branches)<=1 and (not branches or branches[0]==end-2),(start,end,branches)
  term=branches[0] if branches else None;kind,successors=control[term] if branches else ('fallthrough',[end]);raw=list(range(start,end)) if start<149 else list(range(150,155))
  assert len(raw)==len(ids)
  result[start]=dict(target=ids,raw=raw,term=term,kind=kind,next=successors)
 assert all(dest in result for row in result.values() for dest in row['next'])
 return result
def schedule(row,a,b,refs,tr,e):
 initial=set(e)
 if row['target'][0]==149:e=raw_copy(e,a[149])
 src=row['raw'];dst=row['target'];assert collections.Counter(signature(a[i],refs.get(i*4)) for i in src)==collections.Counter(signature(b[j],tr.get(j*4)) for j in dst),'Different operation/immediate/binding multiset'
 # Every conflicting pair retains its source order. Branch and its delay word
 # are fixed at the end; no incoming edge enters a moved packet interior.
 preds={i:set() for i in src}
 for offset,i in enumerate(src):
  for k in src[:offset]:
   if not commute(a[k],a[i])[0]:preds[i].add(k)
 branch,delay=src[-2:] if row['kind']!='fallthrough' else (None,None)
 if branch is not None:
  assert decode(a[branch])[0][0] in ('branch','return')
  for i in src[:-2]:preds[branch].add(i)
  preds[delay].add(branch)
 def search(position,done,current,chosen,commutative):
  if position==len(dst):return current,chosen,commutative
  j=dst[position];candidates=[]
  for i in src:
   if i in done or not preds[i]<=done:continue
   if branch is not None:
    if position<len(dst)-2 and i in (branch,delay):continue
    if position==len(dst)-2 and i!=branch or position==len(dst)-1 and i!=delay:continue
   if signature(a[i],refs.get(i*4))!=signature(b[j],tr.get(j*4)):continue
   reverse=read_relation(current,a[i],b[j])
   if reverse is not None:candidates.append((i,reverse))
  for i,reverse in candidates:
   # transfer's guaranteed copied-value facts are independent of operand order
   # for the explicitly commutative binary operations listed above.
   out=transfer(current,a[i],b[j]);answer=search(position+1,done|{i},out,chosen+[i],commutative+([dict(source=i,target=j)] if reverse else []))
   if answer is not None:return answer
  return None
 answer=search(0,set(),e,[],[])
 if answer is None:raise AssertionError(('No value-preserving dependent schedule',row['target'][0],len(initial)))
 out,chosen,commutative=answer;order=list(src);swaps=[]
 for position,wanted in enumerate(chosen):
  where=order.index(wanted)
  while where>position:
   left,right=order[where-1:where+1];valid,reason=commute(a[left],a[right]);assert valid,(left,right,reason)
   swaps.append(dict(left=left,right=right,reason=reason,memory_left=memory(a[left]),memory_right=memory(a[right])));order[where-1:where+1]=[right,left];where-=1
 assert order==chosen
 return out,chosen,swaps,commutative
def prove(raw,refs,truth,tr):
 a,b=words(raw),words(truth);rows=blocks(a,b);assert 149*4 not in refs
 predecessors=collections.defaultdict(list)
 for start,row in rows.items():
  for dest in row['next']:predecessors[dest].append(start)
 incoming={};outgoing={};details={};rounds=0
 while True:
  rounds+=1;assert rounds<100,'Equality worklist did not close';changed=False
  for start,row in rows.items():
   values=[outgoing[n] for n in predecessors[start] if n in outgoing]
   if start==0:values.append({(i,i) for i in range(32)})
   if not values:continue
   e=set.intersection(*values)
   if incoming.get(start)==e:continue
   out,chosen,swaps,commutative=schedule(row,a,b,refs,tr,e)
   if start in outgoing:out&=outgoing[start]
   incoming[start]=e;outgoing[start]=out;details[start]=(chosen,swaps,commutative);changed=True
  if not changed:break
 assert set(incoming)==set(rows)
 origins=[];all_swaps=[];all_commutative=[]
 for start,row in rows.items():
  # A separate inductive postcheck certifies the final invariant on every edge.
  assert all(incoming[start]<=outgoing[n] for n in predecessors[start])
  if start==0:assert incoming[start]<={(i,i) for i in range(32)}
  out,chosen,swaps,commutative=schedule(row,a,b,refs,tr,incoming[start]);assert outgoing[start]<=out
  if row['kind']=='return':assert all((i,i) in out for i in (0,2,*range(16,24),28,29,30,31)),'Return value or preserved state is not equal'
  origins.extend(chosen);all_swaps.extend(swaps);all_commutative.extend(commutative)
 assert len(origins)==154 and sorted(origins)==[i for i in range(155) if i!=149]
 outrefs={j*4:refs[i*4] for j,i in enumerate(origins) if i*4 in refs};assert outrefs==tr
 report=dict(function=p.FN,raw_words=155,retail_words=154,frame=16,raw_payload_SHA256=hashlib.sha256(raw).hexdigest(),retail_payload_SHA256=hashlib.sha256(truth).hexdigest(),qualified_equality_core_SHA256=BASE_SHA,CFG_blocks=len(rows),fixed_point_rounds=rounds,inductive_every_edge_and_return_postcheck=True,all154_reordered_instruction_operations_constants_bindings_fixed=True,origins=origins,adjacent_dependency_preserving_swaps=all_swaps,commutative_binary_operand_pairs=all_commutative,return_copy_omission_source_index=149,raw_V1_and_literal_V0_width_result_proved_equal=True,all_GPR_side_effects_preserved_by_each_schedule=True,all_RAM_side_effects_preserved_under_quiet_mapped_memory=True,raw_fault_order_or_fault_register_parity_claimed=False,immutable_instruction_memory_scope=True,code_bytes_or_instruction_PC_observation_excluded=True,branch_likely_explicitly_excluded=True,insertions=0,omissions=1,guards=sum(a[i]!=b[j] for j,i in enumerate([n for n in range(155) if n!=149]))+1,source_installed=False,matching_credit=0)
 return report
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);report=prove(raw,refs,truth,tr)
 (p.O/'allocation-schedule-proof.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in report.items() if k not in ('origins','adjacent_dependency_preserving_swaps','commutative_binary_operand_pairs')}),flush=True)
if __name__=='__main__':main()
