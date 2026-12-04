"""Check a closed register-allocation relation, entry algebra and delay-slot CFG.

This does not authorize arbitrary retail word substitutions. Ordinary pairs
must have the same operation, immediate, shift, access width and relocation;
only register fields may differ. A fixed-point relation proves every read,
store address/value and branch predicate equal. The two exceptional opening
computations and one omitted cursor computation are checked independently
using modular affine expressions over arbitrary entry registers/load values.
"""
import collections,hashlib,json,struct
from tools.experiments import game_sequence_time_bracket_15023de0_match as p
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
def words(blob):return [v[0] for v in struct.iter_unpack('>I',blob)]
def si(w):return ((w&65535)^32768)-32768
def ri(j):return j+(j>=46)
def target(i,w):return i+1+si(w)

def decode(w):
 op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;fn=w&63
 if op==0:
  if fn in (0,2,3):return ('shift',fn,w>>6&31),(rt,),rd
  if fn in (33,35,36,37,38,39,42,43):return ('binary',fn),(rs,rt),rd
  if fn==8:return ('return',),(rs,),None
 elif op in (4,5,20,21):return ('branch',op),(rs,rt),None
 elif op==15:return ('lui',w&65535),(),rt
 elif op in (9,10,11,12,13,14):return ('immediate',op,w&65535),(rs,),rt
 elif op in (32,33,35,36,37):return ('load',op,w&65535),(rs,),rt
 elif op in (40,41,43):return ('store',op,w&65535),(rs,rt),None
 raise AssertionError(('Unproved instruction',hex(w)))

def check_shapes(a,b,refs,tr):
 assert len(a)==213 and len(b)==212
 assert (a[40],a[43],a[46])==(0x016b6823,0x25a30020,0x25620020)
 assert (b[40],b[43])==(0x25820020,0x004c1823)
 branches=[]
 for j,y in enumerate(b):
  i=ri(j);x=a[i]
  if j in (40,43):continue
  dx,rx,wx=decode(x);dy,ry,wy=decode(y)
  assert dx==dy,(i,j,'operation/immediate change',dx,dy)
  if dx[0]=='shift':fields=(16,11)
  elif dx[0]=='binary':fields=(21,16,11)
  elif dx[0]=='return':fields=(21,)
  elif dx[0]=='lui':fields=(16,)
  else:fields=(21,16)
  variable=sum(31<<shift for shift in fields)
  if dx[0]=='branch':variable|=65535
  assert x&U(~variable)==y&U(~variable),(i,j,'Non-register encoding changed')
  assert len(rx)==len(ry) and (wx is None)==(wy is None)
  if dx[0]=='branch':
   actual=target(i,x);expected=target(j,y)
   assert actual==ri(expected) and expected!=46,(i,j,actual,expected)
   assert i+1!=46 and actual!=46
   branches.append((i,j,actual,expected))
 assert 46*4 not in refs
 mapped={j*4:refs[ri(j)*4] for j in range(212) if ri(j)*4 in refs}
 assert mapped==tr
 return branches

# Expressions are affine combinations modulo2^32. Opaque shifts/comparisons
# and equal paired loads are fresh atoms; no guessed arithmetic identities.
def expr(const=0,**terms):return tuple(sorted((k,U(v)) for k,v in dict(terms,**{'':const}).items() if U(v)))
def add(a,b,factor=1):
 d=dict(a)
 for k,v in b:d[k]=U(d.get(k,0)+factor*v)
 return tuple(sorted((k,v) for k,v in d.items() if v))
def scale(a,n):return tuple((k,U(v*n)) for k,v in a if U(v*n))
def const(a):return dict(a).get('',0) if all(k=='' for k,v in a) else None
def opaque(op,*args):return expr(**{repr((op,args)):1})
ZERO=expr()
def immexpr(w,ref):
 if not ref:return expr(si(w))
 assert len(ref)==1 and ref[0][0]=='R_MIPS_LO16'
 return expr(**{'signed-LO16:'+ref[0][1]:1})
def sym(w,r,load=None,ref=None):
 op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;fn=w&63;v=None;dst=None
 if op==0:
  dst=rd
  if fn==0:v=scale(r[rt],1<<(w>>6&31))
  elif fn in (2,3):
   c=const(r[rt]);shift=w>>6&31;v=expr((c if fn==2 else S(c))>>shift) if c is not None else opaque(('shift',fn,shift),r[rt])
  elif fn==33:v=add(r[rs],r[rt])
  elif fn==35:v=add(r[rs],r[rt],-1)
  elif fn==37:v=r[rt] if r[rs]==ZERO else r[rs] if r[rt]==ZERO else opaque('or',r[rs],r[rt])
  elif fn==43:v=opaque('sltu',r[rs],r[rt])
  else:raise AssertionError(('Prefix operation',hex(w)))
 elif op==9:dst=rt;v=add(r[rs],immexpr(w,ref))
 elif op==15:
  dst=rt
  if ref:
   assert len(ref)==1 and ref[0][0]=='R_MIPS_HI16';v=expr(**{'HI16-part:'+ref[0][1]:1})
  else:v=expr((w&65535)<<16)
 elif op in (33,35,37):assert load is not None;dst=rt;v=expr(**{load:1})
 elif op in (4,5,20,21,40,41,43):return r
 else:raise AssertionError(('Prefix opcode',hex(w)))
 out=r[:]
 if dst:out[dst]=v
 return out

def prefix(a,b,refs,tr):
 initial=[expr(**{'r'+str(i):1}) if i else ZERO for i in range(32)]
 work=[(0,initial,initial[:],())];seeds=collections.defaultdict(list);steps=0;paths=0
 def paired(j,left,right,path):
  nonlocal steps
  x,y=a[ri(j)],b[j];dx,rx,wx=decode(x);dy,ry,wy=decode(y);steps+=1
  if dx[0] in ('load','store'):
   assert dx==dy
   assert add(left[rx[0]],immexpr(x,refs.get(ri(j)*4)))==add(right[ry[0]],immexpr(y,tr.get(j*4))),('Prefix address',j)
   if dx[0]=='store':assert left[rx[1]]==right[ry[1]],('Prefix store',j)
  atom='load_'+str(j)+'_'+str(path)
  return sym(x,left,atom,refs.get(ri(j)*4)),sym(y,right,atom,tr.get(j*4))
 while work:
  j,left,right,path=work.pop()
  if j in (48,203):
   seeds[(j,None)].append({(x,y) for x in range(32) for y in range(32) if left[x]==right[y]});paths+=1;continue
  assert 0<=j<48
  if j==46:
   left=sym(a[46],left)
   assert left[2]==right[2] and left[3]==right[3]==expr(32),'Modular cursor-distance identity failed'
  x,y=a[ri(j)],b[j];dx,rx,wx=decode(x);dy,ry,wy=decode(y)
  if dx[0]=='branch':
   assert dy==dx and all(left[u]==right[v] for u,v in zip(rx,ry)),('Prefix predicate',j)
   dest=target(j,y);op=y>>26
   if rx[0]==rx[1]:choices=[op in (4,20)]
   else:choices=[False,True]
   for taken in choices:
    l,r=left[:],right[:]
    if taken or op in (4,5):l,r=paired(j+1,l,r,path+(j,int(taken)))
    work.append((dest if taken else j+2,l,r,path+(j,int(taken))))
  else:
   left,right=paired(j,left,right,path);work.append((j+1,left,right,path))
 return {node:set.intersection(*rows) for node,rows in seeds.items()},dict(symbolic_prefix_paths=paths,symbolic_prefix_steps=steps,all_prefix_memory_addresses_values_and_predicates_equal=True,modular_root_distance_32_proved=True,HI16_and_signed_LO16_parts_are_distinct_symbolic_atoms=True,no_zero_relocation_addresses_assumed=True)

def successors(j,pending,b):
 if pending is not None:return [] if pending==-1 else [(pending,None)]
 w=b[j];d,reads,write=decode(w)
 if d[0]=='branch':
  op=w>>26;dest=target(j,w);taken=(j+1,dest);fall=(j+2,None) if op in (20,21) else (j+1,j+2)
  if reads[0]==reads[1]:return [taken if op in (4,20) else fall]
  return [taken,fall]
 if d[0]=='return':return [(j+1,-1)]
 return [(j+1,None)]

def copy_source(w):
 op=w>>26;rs=w>>21&31;rt=w>>16&31
 if op==0 and w&63 in (33,37):
  if rs==0:return rt
  if rt==0:return rs
 if op==0 and w&63 in (0,2,3) and w>>6&31==0:return rt
 if op==9 and w&65535==0:return rs
 return None

def transfer(e,x,y):
 dx,rx,wx=decode(x);dy,ry,wy=decode(y)
 if wx is None:return e
 assert bool(wx)==bool(wy)
 if not wx:return e
 out={(u,v) for u,v in e if u!=wx and v!=wy};out.add((wx,wy))
 sx,sy=copy_source(x),copy_source(y)
 if sx is not None and sy is not None:
  out.update((wx,v) for u,v in e if u==sx and v!=wy)
  out.update((u,wy) for u,v in e if v==sy and u!=wx)
 return out

def cfg_relation(a,b,seeds):
 nodes=set(seeds);work=list(seeds);edges={}
 while work:
  node=work.pop();j,pending=node;assert 48<=j<212
  nxt=successors(j,pending,b);edges[node]=nxt
  for new in nxt:
   if new not in nodes:nodes.add(new);work.append(new)
 preds=collections.defaultdict(list)
 for node,nxt in edges.items():
  for new in nxt:preds[new].append(node)
 allpairs={(u,v) for u in range(32) for v in range(32)}
 incoming={node:set(allpairs) for node in nodes};outgoing={node:set(allpairs) for node in nodes};rounds=0
 while True:
  rounds+=1;changed=False;assert rounds<1000
  for node in sorted(nodes,key=lambda n:(n[0],-2 if n[1] is None else n[1])):
   j,_=node;values=[outgoing[old] for old in preds[node]]+([seeds[node]] if node in seeds else [])
   assert values;e=set.intersection(*values);out=transfer(e,a[ri(j)],b[j])
   if e!=incoming[node] or out!=outgoing[node]:incoming[node]=e;outgoing[node]=out;changed=True
  if not changed:break
 reads_checked=stores=loads=returns=0
 for node,e in incoming.items():
  j,pending=node;dx,rx,wx=decode(a[ri(j)]);dy,ry,wy=decode(b[j]);assert dx==dy
  for u,v in zip(rx,ry):assert (u,v) in e,('Operand relation not closed',node,u,v,hex(a[ri(j)]),hex(b[j]))
  reads_checked+=len(rx);stores+=dx[0]=='store';loads+=dx[0]=='load'
  if pending==-1:
   end=outgoing[node]
   assert all((i,i) in end for i in (0,*range(16,24),28,29,30,31)),('Return preserved-register relation',node)
   returns+=1
 assert returns
 visited={j for j,pending in nodes}|set(range(48))
 return dict(CFG_states=len(nodes),fixed_point_rounds=rounds,register_reads_proved=reads_checked,memory_load_states_proved=loads,memory_store_states_proved=stores,return_states_proved=returns,all_branch_predicates_and_delay_successors_proved=True,all_memory_reads_writes_equal_inductively=True,callee_preserved_registers_and_stack_equal_at_return=True,void_return_register_not_constrained=True,proved_reachable_words=len(visited),unreachable_original_indices=sorted(set(range(212))-visited))

def prove(raw,refs,truth,tr):
 a,b=words(raw),words(truth);branches=check_shapes(a,b,refs,tr);seeds,opening=prefix(a,b,refs,tr);closure=cfg_relation(a,b,seeds)
 changes=[dict(source=i,target=j,expected=hex(a[i]),replacement=hex(b[j])) for j in range(212) for i in (ri(j),) if a[i]!=b[j]]
 report=dict(function=p.FN,raw_words=213,retail_words=212,raw_payload_SHA256=hashlib.sha256(raw).hexdigest(),retail_payload_SHA256=hashlib.sha256(truth).hexdigest(),replacements=len(changes),omissions=1,omitted_source_index=46,insertions=0,all_other_instruction_operations_immediates_shifts_and_relocations_fixed=True,branch_edges_checked=len(branches),opening=opening,closure=closure,changes=changes,source_installed=False,matching_credit=0)
 return report

def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN)
 report=prove(raw,refs,truth,tr);(p.O/'allocation-proof.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k!='changes'}),flush=True)
if __name__=='__main__':main()
