"""Closed pure scheduling, field aliases and paired def-use proof; private only."""
from collections import defaultdict
import json,struct
from tools.experiments import game_resource_slot_activity_1517de5c_compile as q

# Each moved operation is an independent integer address/constant definition.
PERM={46:49,47:59,49:60,59:62,60:72,62:73,72:46,73:47}
VOL={1,2,3,*range(4,16),24,25,*range(32,52),64,65}
ALIAS={
 'D_800DD478':('destinations',0),'D_800DD4E0':('destinations',104),
 'D_800DD548':('destinations',208),'D_800DD5B0':('destinations',312),
 'D_800DDA90':('slots',0),'D_800DDA98':('slots',8),'D_800DDA9C':('slots',12),
 'D_800DDAA8':('slots',24),'D_800DDAAC':('slots',28),
 'D_800DDAB8':('slots',40),'D_800DDABC':('slots',44),'D_800DDB80':('slots',240)}

def operands(w):
 op,fn,rs,rt,rd=w>>26,w&63,w>>21&31,w>>16&31,w>>11&31
 if op==0:
  if fn in (0,2,3):return [rt],[rd],(16,11)
  if fn in (33,35,37,42,43):return [rs,rt],[rd],(21,16,11)
  if fn==8:return [rs],[],(21,)
  raise AssertionError(hex(w))
 if op==17:
  if rs==0:return [32+rd],[rt],(16,11)
  assert rs==16 and fn==13
  return [32+rd],[32+(w>>6&31)],(11,6)
 if op==3:return [],[31],()
 if op in (4,5,20,21):return [rs,rt],[],(21,16)
 if op==15:return [],[rt],(16,)
 if op in (9,12,13):return [rs],[rt],(21,16)
 if op in (35,36):return [rs],[rt],(21,16)
 if op==49:return [rs],[32+rt],(21,16)
 if op in (40,43):return [rs,rt],[],(21,16)
 if op==57:return [rs,32+rt],[],(21,16)
 raise AssertionError(hex(w))

def cfg(words):
 edges={};todo=[(0,None)]
 while todo:
  node=todo.pop()
  if node in edges:continue
  i,pending=node
  if i=='exit':edges[node]=[];continue
  if i=='call':nxt=[(pending+2,None)]
  elif pending is not None:
   nxt=[('call',pending[1])] if pending[0]=='call' else [('exit',0)] if pending[0]=='return' else [(pending[1],None)]
  else:
   w=words[i];op,fn=w>>26,w&63
   if op==3:nxt=[(i+1,('call',i))]
   elif op==0 and fn==8:nxt=[(i+1,('return',0))]
   elif op in (4,5,20,21):
    d=((w&65535)^32768)-32768;target=i+1+d;assert 0<=target<len(words)
    nxt=[(i+1,('branch',target)),(i+2,None) if op in (20,21) else (i+1,('branch',i+2))]
   else:nxt=[(i+1,None)]
  edges[node]=nxt;todo+=nxt
 return edges

def reaching(words,labels):
 edges=cfg(words);pred=defaultdict(list)
 for n,children in edges.items():
  for child in children:pred[child].append(n)
 seed={r:frozenset({('entry',r)}) for r in range(66)}
 incoming={n:{} for n in edges};outgoing={n:{} for n in edges}
 changed=True
 while changed:
  changed=False
  for n in edges:
   inc=dict(seed) if n==(0,None) else {}
   for parent in pred[n]:
    for r,defs in outgoing[parent].items():inc[r]=inc.get(r,frozenset())|defs
   out=dict(inc)
   if n[0]=='call':
    for r in VOL:out[r]=frozenset({('call',n[1],r)})
   elif isinstance(n[0],int):
    for r in operands(words[n[0]])[1]:
     if r:out[r]=frozenset({('definition',labels[n[0]],'F' if r>=32 else 'G')})
   if inc!=incoming[n] or out!=outgoing[n]:incoming[n]=inc;outgoing[n]=out;changed=True
 return edges,incoming,outgoing

def use_signatures(words,labels,result,contexts=True):
 edges,inc,out=result;signatures={}
 for n in edges:
  if n[0]=='call':uses=[4,5,6,7,29];key=('call',n[1])
  elif n[0]=='exit':uses=[*range(16,24),28,29,30,31,*range(52,64)];key=('exit',n[1])
  elif isinstance(n[0],int):uses=operands(words[n[0]])[0];key=(labels[n[0]],n[1]) if contexts else labels[n[0]]
  else:continue
  values=signatures.setdefault(key,[set() for _ in uses]);assert len(values)==len(uses)
  for dst,r in zip(values,uses):dst.update(inc[n][r])
 return signatures

def low_atoms(words,refs,result):
 edges,inc,_=result;atoms={};highs={};base_atoms={}
 for offset,bindings in refs.items():
  assert len(bindings)==1;kind,name=bindings[0];i=offset//4
  if kind!='R_MIPS_LO16':continue
  parent,add=ALIAS.get(name,(name,0));imm=((words[i]&65535)^32768)-32768
  bases=set()
  for n in edges:
   if n[0]==i:bases.update(inc[n][words[i]>>21&31])
  assert len(bases)==1,(i,bases);definition=next(iter(bases))
  assert definition[0]=='definition';hi=definition[1]
  # This call uses identity labels, so its definition token gives the HI PC.
  assert refs.get(hi*4)==[('R_MIPS_HI16',name)] and words[hi]>>26==15,(i,hi,name)
  total=add+((words[hi]&65535)<<16)+imm;atom=(parent,total)
  assert hi not in highs or highs[hi]==atom;highs[hi]=atom;atoms[i]=atom;base_atoms[hi]=atom
 for offset,bindings in refs.items():
  kind,name=bindings[0]
  if kind=='R_MIPS_HI16':assert offset//4 in highs;atoms[offset//4]=highs[offset//4]
  elif kind=='R_MIPS_26':atoms[offset//4]=(name,0)
 # Validate the real ELF relocation order, not just instruction-address order.
 pending=defaultdict(list)
 for offset,bindings in refs.items():
  kind,name=bindings[0];i=offset//4
  if kind=='R_MIPS_HI16':pending[name].append(i)
  elif kind=='R_MIPS_LO16':
   for hi in pending.pop(name,[]):assert highs[hi]==atoms[i],('HI/LO addend mismatch',hi,i,name,highs[hi],atoms[i])
 assert not pending,pending
 return atoms

def erase(w,bits,immediate=False):
 for shift in bits:w&=~(31<<shift)
 if immediate:w&=~65535
 return w

def prove(raw,refs,retail,trefs):
 labels=list(range(128));permuted=tuple(raw[PERM.get(i,i)] for i in labels);p_labels=[PERM.get(i,i) for i in labels]
 assert sorted(p_labels)==labels
 for i in PERM:assert raw[i]>>26 in (9,15) and (raw[i]>>16&31) in VOL
 before=reaching(raw,labels);after=reaching(permuted,p_labels)
 assert before[0]==after[0]
 assert use_signatures(raw,labels,before,False)==use_signatures(permuted,p_labels,after,False),'Pure moves changed an operand definition'
 raw_atoms=low_atoms(raw,refs,before);ret_atoms=low_atoms(retail,trefs,reaching(retail,labels))
 p_refs={i*4:refs[src*4] for i,src in enumerate(p_labels) if src*4 in refs}
 for i,(a,b) in enumerate(zip(permuted,retail)):
  uses,defs,bits=operands(a);u,d,other=operands(b);assert bits==other and len(uses)==len(u) and len(defs)==len(d),(i,'instruction classes')
  aa=p_refs.get(i*4,[]);bb=trefs.get(i*4,[]);assert len(aa)==len(bb),(i,aa,bb)
  if aa:assert aa[0][0]==bb[0][0] and raw_atoms[p_labels[i]]==ret_atoms[i],(i,aa,bb,raw_atoms.get(p_labels[i]),ret_atoms.get(i))
  assert erase(a,bits,bool(aa and aa[0][0]!='R_MIPS_26'))==erase(b,bits,bool(bb and bb[0][0]!='R_MIPS_26')),(i,hex(a),hex(b),'not only registers/qualified aliases')
 pair_raw=reaching(permuted,labels);pair_retail=reaching(retail,labels)
 assert pair_raw[0]==pair_retail[0]
 assert use_signatures(permuted,labels,pair_raw)==use_signatures(retail,labels,pair_retail),'Register roles changed a live value'
 return before

def main():
 source=(q.B/'conker/asm/1A89B0.s').read_text();a=source.index('glabel '+q.FN);b=source.index('endlabel '+q.FN,a)+len('endlabel '+q.FN)
 asm=q.O/'original-target.s';expected='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type '+q.FN+',@function\n'+source[a:b].replace('endlabel '+q.FN,'.size '+q.FN+',.-'+q.FN)+'\n'
 if asm.exists():assert asm.read_text()==expected
 else:asm.write_text(expected)
 obj=asm.with_suffix('.o')
 if not obj.exists():q.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(asm)],q.R,'original-target-as.log')
 data,refs=q.payload(q.O/'selected-owner.o',q.FN);truth,trefs=q.payload(obj,q.FN);raw=struct.unpack('>128I',data);retail=struct.unpack('>128I',truth)
 labels=list(range(128));before=prove(raw,refs,retail,trefs);controls=[]
 for name,i,xor in [('wrong-frame',0,8),('wrong-clear-stride',9,1),('wrong-call-radius',26,1),('wrong-float-source',20,4),('wrong-branch',48,1),('wrong-slot-state',51,1),('wrong-pending-store',57,4),('wrong-loop-limit',73,1),('live-register-collision',46,1<<16)]:
  bad=list(raw);bad[i]^=xor
  try:prove(tuple(bad),refs,retail,trefs)
  except (AssertionError,KeyError,IndexError):controls.append(name)
  else:raise AssertionError(('Corruption accepted',name))
 symbols={n:f[1] for _,n,f,_ in q.symbol_rows((q.B/'conker/build/conker.us.elf').read_bytes()) if n}
 parents={'destinations':symbols['D_800DD478'],'slots':symbols['D_800DDA90']}
 for name,(parent,add) in ALIAS.items():assert symbols[name]==parents[parent]+add,(name,'Frozen field layout changed')
 assert struct.pack('>128I',*q.bound_blob(truth,trefs,symbols))==(q.O/'original-func_1517DE5C.bin').read_bytes()
 changes=[i for i in labels if raw[i]!=retail[i] or refs.get(i*4,[])!=trefs.get(i*4,[])]
 report=dict(function=q.FN,raw_words=128,retail_words=128,frame=40,pure_integer_permutation_destination_to_source=PERM,
  moved_operations_nontrapping_and_operand_reaching_definitions_preserved=True,all_live_register_value_definitions_preserved=True,
  all_other_opcodes_immediates_call_branch_positions_preserved=True,field_aliases=ALIAS,real_ELF_HI_LO_pair_order_verified=True,
  symbolic_CFG_nodes=len(before[0]),changed_word_or_binding_rows=len(changes),insertions=0,omissions=0,negative_controls=controls,
  proof_scope='Accessible ordinary storage, fixed typed field aliases, ABI provider with eight words and no caller-PC inspection. Requires padder, guest/native, rebases and image gates before adoption.',
  source_installed=False,matching_credit=0)
 (q.O/'dataflow-proof-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
