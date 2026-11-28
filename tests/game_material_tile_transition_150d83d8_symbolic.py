"""Inductive certificate for register-only normalization, including all branches.

Public RAM aliases are admitted. Read/write order and width are exact; there
is no memory-commutation or floating-algebra axiom. Normal completion only,
with mapped code/data, bounded sentinel storage, and ordinary nonvolatile RAM.
"""
from pathlib import Path
from tools.experiments import game_material_tile_transition_150d83d8_packet as target_packet
from collections import Counter
from copy import deepcopy
import json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_record_initializer_150169a0_proof as e
from tools.tests.game_perpendicular_offset_1519ef90_proof import Terms
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x150d83d8;CUTS={74:'common',87:'scan',92:'finish',-1:'returned'}

class State(e.State):
 def __deepcopy__(self,memo):
  memo[id(self.terms)]=self.terms
  answer=type(self).__new__(type(self));memo[id(self)]=answer
  answer.__dict__=deepcopy(self.__dict__,memo);return answer
 def __init__(self,phase,terms):
  super().__init__('common',phase);self.phase=phase;self.terms=terms
  for reg in (*range(16,24),28,30):self.r[reg]=('ENTRY',reg)
  self.r[29]=('STACK',0);self.r[31]=('RETURN',);self.r[4]=('MATERIAL',);self.r[5]=('ACTOR',)
  self.mem={};self.epoch=0;self.trace=[];self.fp=[]
  self.fp_condition=('CONDITION',phase);self.controls=('NUMERIC_CONTROLS',phase)
  if phase=='common':self.r[2]=('COUNTER',)
  elif phase in ('scan','finish'):
   self.r[3]=('COMMANDS',);self.r[5]=('INDEX',);self.r[6]=0xfffffff2
   self.f[0]=('FRACTION',)
 def load(self,address,size,pool):
  e.plain(address);assert not e.has_tag(address,'DEAD')
  value=self.terms.term('READ',self.epoch,address,size)
  self.trace.append(('READ',address,size,value));return value
 def store(self,address,size,value):
  e.plain(address);e.plain(value);assert not e.has_tag(value,'DEAD')
  self.trace.append(('WRITE',address,size,e.bitop('AND',value,(1<<(size*8))-1)));self.epoch+=1

class Program(e.Program):
 def __init__(self,words):super().__init__(words,b'',ENTRY)
 def step(self,s,w):
  op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
  if op==17 and rs==4:s.f[rd]=s.r[rt]
  elif op==17 and ((rs==16 and fn in (0,2,13,62))or(rs==20 and fn==32)):
   args=(s.f[rd],)if rs==20 or fn==13 else(s.f[rd],s.f[rt])
   assert not e.has_tag(args,'DEAD_FP')
   event=(rs,fn,args,s.controls);s.fp.append(event)
   value=s.terms.term('FP_VALUE',*event);s.controls=s.terms.term('FP_CONTROLS_AFTER',*event)
   if fn==62:s.fp_condition=value
   else:s.f[sa]=value
  else:super().step(s,w)
 def paths(self,start,state):
  active=[(start,state)];answers={};work=0
  while active:
   pc,s=active.pop();work+=1;s.steps+=1;assert work<5000 and s.steps<150,(start,pc)
   if s.steps>1 and pc in CUTS:
    key=(CUTS[pc],tuple(sorted(s.facts.items(),key=repr)));assert key not in answers
    answers[key]=s;continue
   w=self.instruction(pc*4);op,rs,rt=w>>26,w>>21&31,w>>16&31;fp=op==17 and rs==8
   if fp or op in(4,5,7,20,21):
    if fp:condition=s.fp_condition;likely=bool(rt&2)
    elif op==7:condition=e.pred('SLT',0,s.r[rs]);likely=False
    else:condition=e.pred('EQ',s.r[rs],s.r[rt]);likely=op in(20,21)
    if(fp and not rt&1)or op in(5,21):condition=e.negate(condition)
    assert not e.has_tag(condition,'DEAD')and not e.has_tag(condition,'DEAD_FP')
    for taken in e.choices(s,condition):
     n=deepcopy(s);e.assume(n,condition,taken)
     if taken or not likely:self.step(n,self.instruction((pc+1)*4))
     active.append((pc+1+(((w&65535)^32768)-32768)if taken else pc+2,n))
   elif op==0 and w&63==8:
    assert s.r[rs]==('RETURN',);self.step(s,self.instruction((pc+1)*4));active.append((-1,s))
   else:self.step(s,w);active.append((pc+1,s))
  return answers

def relation(s,label):
 assert all(s.r[i]==('ENTRY',i)for i in(*range(16,24),28,30))
 assert s.r[29]==('STACK',0)and s.r[31]==('RETURN',)
 assert all(s.f[i]==('ENTRY_FP',i)for i in range(20,32))
 if label=='common':live=(s.r[4],s.r[2])
 elif label in ('scan','finish'):live=(s.r[3],s.r[5],s.r[6],s.f[0])
 else:assert label=='returned'and s.r[2]==0;live=('returned',)
 return s.trace,s.fp,s.controls,s.fp_condition,live

def programs():
 raw,refs=payload(O/'selected-owner.o','func_150D83D8')
 syms={n:int(n.split('_',1)[1],16)for rows in refs.values()for _,n in rows}
 return bound_blob(raw,refs,syms),list(struct.unpack_from('>110I',(R/'conker/conker.us.bin').read_bytes(),0x105888))

def prove(raw,retail):
 assert len(raw)==len(retail)==110
 phases={'entry':0,'common':74,'scan':87,'finish':92};rows={}
 for phase,start in phases.items():
  terms=Terms();left=Program(raw).paths(start,State(phase,terms));right=Program(retail).paths(start,State(phase,terms))
  assert left.keys()==right.keys(),('paths',phase)
  for key in left:assert relation(left[key],key[0])==relation(right[key],key[0]),('transfer',phase,key)
  rows[phase]=len(left)
 return dict(regions=len(rows),paths_by_region=rows,inductive_paths=sum(rows.values()),
  unbounded_sentinel_iterations=True,exact_public_access_order=True,ordinary_public_aliases_admitted=True,
  ordered_FP_operations=True,ordered_FP_operands=True,ordered_numeric_controls=True,
  floating_algebra_axioms=0,private_stack_accesses=0,raw_fault_register_identity_claimed=False)

def rename(words,mapping):
 def reg(w,shift):return(w&~(31<<shift))|(mapping.get((w>>shift)&31,(w>>shift)&31)<<shift)
 result=[]
 for w in words:
  op,rs,fn=w>>26,w>>21&31,w&63
  if op==0:
   if fn==8:w=reg(w,21)
   elif fn in(0,2,3):w=reg(reg(w,16),11)
   else:w=reg(reg(reg(w,21),16),11)
  elif op==17:
   if rs in(0,4):w=reg(w,16)
  elif op==15:w=reg(w,16)
  elif op in(32,33,35,36,37,40,41,43,49,57):
   w=reg(w,21)
   if op not in(49,57):w=reg(w,16)
  else:w=reg(reg(w,21),16)
  result.append(w)
 return result

def main():
 target_packet.prepare()
 raw,retail=programs();q=prove(raw,retail);positive=[];negative=[]
 for mapping in ({8:9,9:8},{14:15,15:14}):
  prove(rename(raw,mapping),retail);positive.append(mapping)
 for i,(a,b)in enumerate(zip(raw,retail)):
  if a==b:continue
  control=raw[:];control[i]=b
  try:prove(control,retail)
  except AssertionError:negative.append(i)
  else:raise AssertionError(('ineffective broken-cycle control',i))
 assert len(negative)==16
 for name,index in [('wrong-result',100),('wrong-clamp',43),('wrong-animation',18),('wrong-tile-mask',105)]:
  control=raw[:];control[index]=0x24020001 if name=='wrong-result'else control[index]^1
  try:prove(control,retail)
  except AssertionError:negative.append(name)
  else:raise AssertionError(('ineffective semantic control',name,index))
 q.update(positive_role_renamings=len(positive),negative_controls=len(negative),matching_credit=0,source_installed=target_packet.installed())
 (O/'symbolic.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
