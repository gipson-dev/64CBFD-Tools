"""Dependency schedules with HI/LO equality and separate branch-likely edges.

No lookup of expected patch rows is used. Every scheduled instruction retains
its operation/immediate/width/binding and dependencies. Every read, branch,
store and preserved return value follows an inductive cross-register relation.
Scope is quiet mapped RAM and immutable code, without code-byte/PC observation.
Raw fault/access order and volatile return-register parity are not assumed.
"""
import ast,collections,hashlib,json,struct
from tools.experiments import game_vertex_colour_blend_151739b0_match as p
U=lambda n:n&0xffffffff
SI=lambda w:((w&65535)^32768)-32768
BASE='tools/experiments/game_sequence_time_bracket_15023de0_relation.py'
blob=(p.R/BASE).read_bytes();BASE_SHA=hashlib.sha256(blob).hexdigest();assert BASE_SHA==json.loads((p.B/'fingerprints.json').read_bytes())['inputs'][BASE]
tree=ast.parse(blob);ns={};defs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('decode','copy_source','transfer')]
assert len(defs)==3;exec(compile(ast.Module(body=defs,type_ignores=[]),BASE,'exec'),ns);old_decode=ns['decode'];old_transfer=ns['transfer']
def decode(w):
 if w>>26==0:
  if w&63==25:return ('multiply_unsigned',),(w>>21&31,w>>16&31),32
  if w&63 in (16,18):return ('from_product',w&63),(32 if w&63==16 else 33,),w>>11&31
 if w>>26 in (6,7):return ('branch',w>>26),(w>>21&31,),None
 return old_decode(w)
ns['decode']=decode
def transfer(e,x,y):
 d,reads,write=decode(x);dy,ry,wy=decode(y)
 if d[0]=='multiply_unsigned':return {(u,v) for u,v in e if u not in (32,33) and v not in (32,33)}|{(32,32),(33,33)}
 if d[0]=='from_product':
  if write==0:return e
  out={(u,v) for u,v in e if u!=write and v!=wy};out.add((write,wy));out.update((write,v) for u,v in e if u==reads[0] and v!=wy);out.update((u,wy) for u,v in e if v==ry[0] and u!=write);return out
 return old_transfer(e,x,y)
def words(blob):return [w[0] for w in struct.iter_unpack('>I',blob)]
def field_mask(w):
 d,reads,write=decode(w)
 shifts={'shift':(16,11),'binary':(21,16,11),'return':(21,),'lui':(16,),'multiply_unsigned':(21,16),'from_product':(11,)}.get(d[0],(21,) if d[0]=='branch' and w>>26 in (6,7) else (21,16))
 mask=sum(31<<shift for shift in shifts)
 if d[0]=='branch':mask|=65535
 return U(mask)
def signature(w,refs):return decode(w)[0],w&U(~field_mask(w)),tuple(refs or ())
def reads_write(w):
 d,reads,write=decode(w)
 return set(reads),{32,33} if d[0]=='multiply_unsigned' else set() if write in (None,0) else {write}
def memory(w):
 d,reads,write=decode(w)
 if d[0] not in ('load','store'):return None
 return dict(kind=d[0],base=w>>21&31,offset=SI(w),size={32:1,33:2,35:4,36:1,37:2,40:1,41:2,43:4}[w>>26])
def commute(x,y):
 xr,xw=reads_write(x);yr,yw=reads_write(y)
 if xw&(yr|yw) or yw&(xr|xw):return False,'GPR or HI/LO dependency'
 if decode(x)[0][0] in ('branch','return') or decode(y)[0][0] in ('branch','return'):return False,'control barrier'
 a,b=memory(x),memory(y)
 if a and b and 'store' in (a['kind'],b['kind']):
  if a['base']!=b['base']:return False,'unknown RAM alias'
  if {U(a['offset']+i) for i in range(a['size'])}&{U(b['offset']+i) for i in range(b['size'])}:return False,'overlapping RAM bytes'
  return True,'same-base disjoint bytes modulo32'
 return True,'independent nontrapping integer/quiet RAM operations'
def read_relation(e,x,y):
 dx,rx,wx=decode(x);dy,ry,wy=decode(y)
 if len(rx)!=len(ry):return None
 if all((u,v) in e for u,v in zip(rx,ry)):return False
 if (dx[0]=='binary' and dx[1] in (33,36,37,38) or dx[0]=='multiply_unsigned') and all((u,v) in e for u,v in zip(rx,ry[::-1])):return True
 return None
def blocks(a,b):
 assert len(a)==len(b)==172
 leaders={0};control={}
 for i,w in enumerate(b):
  d,reads,write=decode(w)
  if d[0]=='branch':
   assert decode(a[i])[0]==d and SI(a[i])==SI(w)
   dest=i+1+SI(w);assert 0<=dest<172 and i+2<172;leaders.update((dest,i+2))
   op=w>>26;nexts=[dict(dest=dest,delay=True),dict(dest=i+2,delay=op not in (20,21))]
   if len(reads)==2 and reads[0]==reads[1]:nexts=nexts[:1] if op in (4,20) else nexts[1:]
   control[i]=('branch',nexts)
  elif d[0]=='return':
   assert i==170 and a[i]>>21&31==w>>21&31==31;control[i]=('return',[])
 order=sorted(leaders);rows={}
 for n,start in enumerate(order):
  end=order[n+1] if n+1<len(order) else 172;ids=list(range(start,end));terms=[i for i in ids if i in control]
  # A retail jump can enter another branch's delay word as ordinary code.
  # The pending-branch block still includes its delay; the ordinary-entry
  # block starts at that same word and has its own incoming relation.
  if len(terms)==1 and terms[0]==end-1:end+=1;ids=list(range(start,end))
  assert len(terms)<=1 and (not terms or terms[0]==end-2),(start,end,terms)
  term=terms[0] if terms else None;kind,nexts=control[term] if terms else ('fallthrough',[dict(dest=end,delay=True)])
  rows[start]=dict(ids=ids,term=term,kind=kind,next=nexts)
 assert all(e['dest'] in rows for r in rows.values() for e in r['next'])
 reachable=set();todo=[0]
 while todo:
  i=todo.pop()
  if i in reachable:continue
  reachable.add(i);todo.extend(e['dest'] for e in rows[i]['next'])
 return rows,reachable
def schedule(row,a,b,refs,tr,e):
 src=dst=row['ids'];assert collections.Counter(signature(a[i],refs.get(i*4)) for i in src)==collections.Counter(signature(b[i],tr.get(i*4)) for i in dst),('Block operation/immediate/binding multiset',dst[0])
 branch,delay=src[-2:] if row['kind']!='fallthrough' else (None,None)
 def dependencies(program):
  result={i:{k for k in src[:pos] if not commute(program[k],program[i])[0]} for pos,i in enumerate(src)}
  if branch is not None:
   result[branch].update(src[:-2]);result[delay].add(branch)
  return result
 pa,pb=dependencies(a),dependencies(b);attempts=0
 def ready(ids,preds,done,pos):
  return [i for i in ids if i not in done and preds[i]<=done and (branch is None or (i not in (branch,delay) if pos<len(dst)-2 else i==(branch if pos==len(dst)-2 else delay)))]
 def search(pos,da,db,current,ca,cb,reversed_pairs,before_delay):
  nonlocal attempts
  attempts+=1;assert attempts<100000,'Bounded dependency-pair search exhausted'
  if pos==len(dst):return current,before_delay,ca,cb,reversed_pairs
  if branch is not None and pos==len(dst)-1:before_delay=current
  ra,rb=ready(src,pa,da,pos),ready(dst,pb,db,pos)
  for j in rb:
   for i in ra:
    if signature(a[i],refs.get(i*4))!=signature(b[j],tr.get(j*4)):continue
    reverse=read_relation(current,a[i],b[j])
    if reverse is None:continue
    out=transfer(current,a[i],b[j]);answer=search(pos+1,da|{i},db|{j},out,ca+[i],cb+[j],reversed_pairs+([dict(source=i,target=j)] if reverse else []),before_delay)
    if answer is not None:return answer
  return None
 answer=search(0,set(),set(),e,[],[],[],None);assert answer is not None,('No dependent value-preserving schedule',dst[0],len(e))
 out,before_delay,chosen,target_chosen,reversed_pairs=answer;swaps=[]
 for stream,program,permutation in (('raw',a,chosen),('retail',b,target_chosen)):
  order=list(src)
  for pos,wanted in enumerate(permutation):
   at=order.index(wanted)
   while at>pos:
    left,right=order[at-1:at+1];ok,reason=commute(program[left],program[right]);assert ok
    swaps.append(dict(stream=stream,left=left,right=right,reason=reason));order[at-1:at+1]=[right,left];at-=1
  assert order==permutation
 edges={edge['dest']:out if edge['delay'] else before_delay for edge in row['next']};assert all(v is not None for v in edges.values())
 return out,edges,list(zip(target_chosen,chosen)),swaps,reversed_pairs
def prove(raw,refs,truth,tr):
 a,b=words(raw),words(truth);rows,reachable=blocks(a,b);covered={i for start in reachable for i in rows[start]['ids']};dead=sorted(set(range(172))-covered);assert dead==[114]
 for i in dead:assert signature(a[i],refs.get(i*4))==signature(b[i],tr.get(i*4)),'Unreachable operation shape or binding changed'
 preds=collections.defaultdict(list)
 for start in reachable:
  for edge in rows[start]['next']:preds[edge['dest']].append(start)
 incoming={};outgoing={};rounds=0
 while True:
  rounds+=1;assert rounds<100;changed=False
  for start in sorted(reachable):
   values=[outgoing[n,start] for n in preds[start] if (n,start) in outgoing]
   if start==0:values.append({(i,i) for i in range(34)})
   if not values:continue
   e=set.intersection(*values)
   if incoming.get(start)==e:continue
   out,edges,chosen,swaps,reverse=schedule(rows[start],a,b,refs,tr,e)
   for dest,value in edges.items():outgoing[start,dest]=value if (start,dest) not in outgoing else value&outgoing[start,dest]
   incoming[start]=e;changed=True
  if not changed:break
 assert set(incoming)==reachable
 all_swaps=[];origins={i:i for i in dead};all_reverse=[];return_v0=[];annulled=[]
 for start in sorted(reachable):
  assert all(incoming[start]<=outgoing[n,start] for n in preds[start])
  if start==0:assert incoming[start]<={(i,i) for i in range(34)}
  out,edges,chosen,swaps,reverse=schedule(rows[start],a,b,refs,tr,incoming[start]);assert all(outgoing[start,dest]<=value for dest,value in edges.items())
  if rows[start]['kind']=='return':
   assert all((i,i) in out for i in (0,*range(16,24),28,29,30,31));return_v0.append((2,2) in out)
  for edge in rows[start]['next']:
   if not edge['delay']:annulled.append(dict(block=start,destination=edge['dest'],before_delay_relation_used=True))
  for j,i in chosen:
   if j in origins:assert origins[j]==i,('Shared ordinary/delay word needs one fixed origin',j,origins[j],i)
   origins[j]=i
  all_swaps.extend(swaps);all_reverse.extend(reverse)
 assert sorted(origins)==list(range(172)) and sorted(origins.values())==list(range(172))
 outrefs={j*4:refs[i*4] for j,i in origins.items() if i*4 in refs};assert outrefs==tr
 return dict(function=p.FN,raw_words=172,retail_words=172,frame=64,raw_payload_SHA256=hashlib.sha256(raw).hexdigest(),retail_payload_SHA256=hashlib.sha256(truth).hexdigest(),qualified_equality_core_SHA256=BASE_SHA,CFG_blocks=len(rows),reachable_CFG_blocks=len(reachable),fixed_point_rounds=rounds,unreachable_indices=dead,inductive_every_edge_and_preserved_return_postcheck=True,multiply_unsigned_full_HI_LO_equality_checked=True,MFLO_propagates_actual_LO_equalities=True,HI_LO_dependencies_prevent_reordering=True,branch_likely_not_taken_edges_use_pre_delay_relation=annulled,all172_operation_constant_width_binding_shapes_fixed=True,origins=[origins[i] for i in range(172)],adjacent_dependency_preserving_swaps=all_swaps,commutative_binary_or_multiply_pairs=all_reverse,observed_return_V0_bits_also_equal=bool(return_v0) and all(return_v0),source_ABI_void_pending_full_original_caller_checks=True,raw_fault_order_or_volatile_fault_state_parity_claimed=False,quiet_mapped_RAM_and_immutable_instructions_no_PC_observation=True,guards=sum(x!=y or refs.get(i*4)!=tr.get(i*4) for i,(x,y) in enumerate(zip(a,b))),insertions=0,omissions=0,source_installed=False,matching_credit=0)
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);report=prove(raw,refs,truth,tr)
 (p.O/'allocation-schedule-proof.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in report.items() if k not in ('origins','adjacent_dependency_preserving_swaps','commutative_binary_or_multiply_pairs')}),flush=True)
if __name__=='__main__':main()
