"""Inductive raw/retail transfer with disjoint private-frame role maps.

Ordinary mapped public RAM may alias. Quiet reads commute only inside one
public-write epoch; no FP commutation, reassociation, or fault-PC equality.
Every FP operation keeps its ordered operands and incoming numeric controls.
"""
from pathlib import Path
from tools.experiments import game_actor_ring_proximity_151987cc_packet as target_packet
from collections import Counter
from copy import deepcopy
import json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_record_initializer_150169a0_proof as e
from tools.tests.game_perpendicular_offset_1519ef90_proof import Terms
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x151987cc;COEF=0x800a8adc;ACTORS=0x800cc2d0;END=0x800d121c
CUTS={18:'actor',32:'ring',85:'head',101:'actor-end',103:'return',-1:'returned'}
FRAMES={'raw':80,'retail':96};POINTS={'raw':56,'retail':64}
REGS={'raw':dict(actor=5,cursor=6,end=10,stride=9,point=8),
      'retail':dict(actor=6,cursor=5,end=8,stride=10,point=9)}

class State(e.State):
 def __deepcopy__(self,memo):
  memo[id(self.terms)]=self.terms
  answer=type(self).__new__(type(self));memo[id(self)]=answer
  answer.__dict__=deepcopy(self.__dict__,memo);return answer
 def __init__(self,side,phase,terms):
  super().__init__('common',phase);self.side=side;self.phase=phase;self.terms=terms
  for reg in(*range(16,24),28,30):self.r[reg]=('ENTRY',reg)
  self.r[31]=('RETURN',);self.r[4]=('OWNER',);self.r[29]=('STACK',0)
  self.mem={};self.epoch=0;self.readcounts=Counter();self.trace=[];self.private_writes=[]
  self.fp=[];self.fp_condition=('CONDITION',phase);self.controls=('NUMERIC_CONTROLS',phase)
  if phase=='prefix':return
  frame=FRAMES[side];self.r[29]=('STACK',-frame)
  for off,reg in((8,21),(12,20),(16,23),(20,22)):self.mem[off-frame]=('ENTRY_FP',reg)
  self.f[18]=0x3f800000;self.f[20]=0x3f000000;self.f[22]=0x451c4000
  self.r[2]=('PAYLOAD',);self.r[3]=('RECORDS',)
  regs=REGS[side]
  for role,value in (('actor',('ACTOR',)),('cursor',('CURSOR',)),('end',END),('stride',36),('point',('STACK',POINTS[side]-frame))):self.r[regs[role]]=value
  self.r[14]=('ACTIVE',);self.r[7]=('HEAD',)
 def private(self,address,size):
  assert size==4 and address[1]%4==0
  frame=FRAMES[self.side];off=address[1]+frame
  assert 0<=off and off+size<=frame,('private extent',self.side,off,size)
  if off in(8,12,16,20):return('saved',off)
  assert off in range(POINTS[self.side],POINTS[self.side]+12,4),('unqualified private home',self.side,off)
  return('point',off-POINTS[self.side])
 def load(self,address,size,pool):
  if e.tagged(address,'STACK'):
   self.private(address,size);assert address[1]in self.mem,('uninitialized private read',self.side,address)
   return self.mem[address[1]]
  e.plain(address);assert not e.has_tag(address,'DEAD')
  if address==COEF:
   assert size==4 and self.phase=='prefix';return 0x451c4000
  key=(self.epoch,address,size);self.readcounts[key]+=1
  return self.terms.term('READ',*key)
 def store(self,address,size,value):
  if e.tagged(address,'STACK'):
   name=self.private(address,size);self.mem[address[1]]=value;self.private_writes.append((name,value));return
  e.plain(address);e.plain(value);assert not e.has_tag(value,'DEAD')
  self.trace.append(('WRITE',address,size,e.bitop('AND',value,(1<<(size*8))-1)));self.epoch+=1

class Program(e.Program):
 def __init__(self,words):super().__init__(words,b'',ENTRY)
 def step(self,s,w):
  op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
  if op in(53,61):
   address=e.add(s.r[rs],((w&65535)^32768)-32768);assert address[1]%8==0
   if op==61:s.store(address,4,s.f[rt+1]);s.store(e.add(address,4),4,s.f[rt])
   else:s.f[rt+1]=s.load(address,4,b'');s.f[rt]=s.load(e.add(address,4),4,b'')
  elif op==17 and rs==4:s.f[rd]=s.r[rt]
  elif op==17 and((rs==16 and fn in(0,1,2,3,60))or(rs==20 and fn==32)):
   args=(s.f[rd],)if rs==20 else(s.f[rd],s.f[rt])
   assert not e.has_tag(args,'DEAD_FP')
   event=(rs,fn,args,s.controls);s.fp.append(event);value=s.terms.term('FP_VALUE',*event)
   if fn==60:s.fp_condition=value
   else:s.f[sa]=value
  else:super().step(s,w)
 def paths(self,start,state):
  active=[(start,state)];answers={};work=0
  while active:
   pc,s=active.pop();work+=1;s.steps+=1;assert work<3000 and s.steps<150,(start,pc,work)
   if s.steps>1 and pc in CUTS:
    key=(CUTS[pc],tuple(sorted(s.facts.items(),key=repr)));assert key not in answers,('duplicate path',start,key)
    answers[key]=s;continue
   w=self.instruction(pc*4);op,rs,rt=w>>26,w>>21&31,w>>16&31;fp=op==17 and rs==8
   if fp or op in(1,4,5,20,21):
    if fp:condition=s.fp_condition;likely=bool(rt&2)
    elif op==1:assert rt==1;condition=e.negate(e.pred('SLT',s.r[rs],0));likely=False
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
 regs=REGS[s.side];frame=FRAMES[s.side]
 assert all(s.r[i]==('ENTRY',i)for i in(*range(16,24),28,30))
 if label=='returned':
  assert s.r[29]==('STACK',0)and s.r[31]==('RETURN',)and s.r[2]==1
  assert all(s.f[i]==('ENTRY_FP',i)for i in range(20,32))
  live=('returned',)
 else:
  assert s.r[29]==('STACK',-frame)and s.r[31]==('RETURN',)
  assert all(s.mem[off-frame]==('ENTRY_FP',reg)for off,reg in((8,21),(12,20),(16,23),(20,22)))
  assert s.f[20]==0x3f000000 and s.f[22]==0x451c4000
  assert s.r[regs['point']]==('STACK',POINTS[s.side]-frame)and s.r[regs['stride']]==36 and s.r[regs['end']]==END
  common=(s.r[4],s.r[2],s.r[3],s.r[regs['actor']],s.f[18])
  if label=='actor':live=common+(s.r[14],)
  elif label=='ring':live=common+(s.r[regs['cursor']],)
  elif label=='head':live=common+(s.r[regs['cursor']],s.r[7])
  else:assert label in('actor-end','return');live=common
 return s.trace,s.readcounts,s.fp,live

def programs():
 raw,refs=payload(O/'selected-owner.o','func_151987CC');syms={n:COEF if n=='.rodata'else int(n.split('_',1)[1],16)for rows in refs.values()for _,n in rows}
 return bound_blob(raw,refs,syms),list(struct.unpack_from('>108I',(R/'conker/conker.us.bin').read_bytes(),0x1c5c7c))
def prove(raw,retail):
 assert len(raw)==len(retail)==108
 result={}
 for phase,start in(('prefix',0),('actor',18),('ring',32),('head',85),('actor-end',101),('return',103)):
  terms=Terms();a=Program(raw).paths(start,State('raw',phase,terms));b=Program(retail).paths(start,State('retail',phase,terms))
  assert a.keys()==b.keys(),('path predicates',phase,len(a),len(b),list(a.keys()-b.keys())[:1],list(b.keys()-a.keys())[:1])
  for key in a:
   x,y=relation(a[key],key[0]),relation(b[key],key[0])
   for i,name in enumerate(('public writes','quiet read counts per epoch','ordered FP operations','live storage roles')):
    assert x[i]==y[i],('transfer',phase,name,key,x[i],y[i])
  result[phase]=len(a);print(phase,len(a),'passed',flush=True)
 return dict(inductive_paths=result,source_words=108,retail_words=108,raw_frame=80,retail_frame=96,raw_private_point=56,retail_private_point=64,unbounded_loop_iterations=True,all_ordered_FP_operations_and_controls_equal=True,public_aliases_admitted=True,all_mapped_public_read_counts_preserved=True,private_frame_disjoint_and_unexposed=True,raw_fault_register_or_MMIO_parity_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
def main():
 target_packet.prepare()
 q=prove(*programs());(O/'symbolic.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
