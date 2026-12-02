"""Ordinary-ABI loop proof by exhaustive finite paths between loop heads.

Each public read is a new symbolic value, overapproximating aliases and any
provider mutation. Matching actions and re-established logical register roles
give a step relation; entry establishes it and return restores the caller.
Indirect calls compare all four original argument registers, including the
record-base word in A2 and function-address word in A3. The direct helper
uses its known two-argument interface. Scratch registers are independently
arbitrary at each cut. The private frame
is disjoint from public storage; saved caller words are fixed, outgoing homes
arbitrary and coupled. No MMIO, asynchronous observer, private-code/frame
introspection, enabled-fault handler or raw volatile-register identity claim.
"""
import json,struct
from tools.experiments import game_record_actor_mask_dispatch_15114188_compile as r
from tools.experiments.game_tapered_triangle_renderer_151564f8_block import Renderer
from tools.experiments.game_timed_point_effect_15156b54_block import add,eq,s32,mask
SAVED=tuple(range(16,24))+(30,31)
ROLES={'original':dict(i=19,j=16,roff=17,moff=18,count=3,masks=20,records=21,actors=30,ff=22),
       'raw':dict(i=21,j=17,roff=19,moff=20,count=2,masks=22,records=23,actors=18,ff=30)}
HEADS={'original':{'outer':24,'inner':35},'raw':{'outer':23,'inner':34}}
def comm(kind,a,b):
 if isinstance(a,int)and isinstance(b,int):return (a&b)if kind=='AND'else(a^b)&0xffffffff
 if kind=='XOR'and a==b:return 0
 return(kind,tuple(sorted((a,b),key=repr)))
class Block(Renderer):
 def __init__(self,words,choices,side,phase,syms):
  super().__init__(words,choices);self.side,self.phase,self.syms=side,phase,syms;self.roles=ROLES[side];self.visits=set()
  self.r=[('CALLER',i)if phase=='entry'else('SCRATCH',side,i)for i in range(32)];self.r[0]=0
  self.r[28]=('CALLER',28);self.r[29]=('S',0 if phase=='entry'else-64);self.f=[('CALLER_F',i)for i in range(32)];self.caller_f=self.f[:]
  if phase=='entry':self.pc=0
  else:
   for j,reg in enumerate(SAVED):self.put(('S',-64+24+4*j),('CALLER',reg),4,False)
   for j in range(16):self.put(('S',-64+j),('HOME_INPUT',j),1,False)
   p=self.roles
   for role,name in(('i','INDEX'),('moff','MASK_OFFSET'),('count','COUNT')):self.r[p[role]]=(name,)
   for role,n in(('masks','D_800DBF94'),('records','D_800DBEF4'),('actors','D_800CC2D0')):self.r[p[role]]=syms[n]
   self.r[p['ff']]=255
   if side=='original':self.r[23]=4
   if phase=='inner':
    self.r[p['j']]=('ACTOR_INDEX',);self.r[p['roff']]=('RECORD_OFFSET',);self.r[4]=('PENDING',);self.r[5]=('MASK_ADDRESS',);self.r[15]=1
   self.pc=HEADS[side][phase]
 def instruction(self,w):
  op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;a,b=self.r[rs],self.r[rt];imm=((w&65535)^32768)-32768
  if op==0 and fn in(36,38):self.r[rd]=comm('AND'if fn==36 else'XOR',a,b)
  elif op==12:self.r[rt]=comm('AND',a,w&65535)
  elif op==0 and fn==4:self.r[rd]=(b<<(a&31))&0xffffffff if isinstance(a,int)and isinstance(b,int)else('SLLV32',mask(a,5),b)
  elif op==0 and fn==42:self.r[rd]=int(s32(a)<s32(b))if isinstance(a,int)and isinstance(b,int)else('SLT32',a,b)
  elif op==10:self.r[rt]=int(s32(a)<imm)if isinstance(a,int)else('SLT32',a,imm)
  else:super().instruction(w)
  self.r[0]=0
 def call(self,target):
  self.events.append(('CALL',target,tuple(self.r[i]for i in(range(4,6)if target==self.syms['func_1511473C']else range(4,8)))));self.calls+=1;self.epoch+=1
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=('CLOBBER',self.calls,j)
  self.f[:20]=[('CLOBBER_F',self.calls,j)for j in range(20)];self.hi=self.lo=('CLOBBER_HILO',self.calls);self.r[2]=('RETURN',self.calls)
  for j in range(4):self.put(add(self.r[29],4*j),('HOME',self.calls,j),4,False)
 def boundary(self,name):
  p=self.roles
  assert self.r[29]==('S',-64)and self.r[28]==('CALLER',28)
  assert self.f[20:]==self.caller_f[20:]
  for j,reg in enumerate(SAVED):assert self.get(('S',-64+24+4*j),4,False)==('CALLER',reg),('Saved home',name,reg)
  for role,n in(('masks','D_800DBF94'),('records','D_800DBEF4'),('actors','D_800CC2D0')):assert self.r[p[role]]==self.syms[n],(name,role,self.r[p[role]])
  assert self.r[p['ff']]==255 and(self.side!='original'or self.r[23]==4)
  result=dict(i=self.r[p['i']],moff=self.r[p['moff']])
  if name=='outer':result['count']=self.r[p['count']]
  else:result.update(j=self.r[p['j']],roff=self.r[p['roff']],pending=self.r[4],mask_address=self.r[5]);assert self.r[15]==1
  return(name,result)
 def observation(self,end):return(end,tuple(self.path),tuple(self.events),tuple(sorted(self.stack.items(),key=repr)))
 def run(self):
  steps=0
  while self.pc<len(self.words):
   if steps and self.pc in HEADS[self.side].values():
    name=next(k for k,v in HEADS[self.side].items()if v==self.pc);return self.observation(self.boundary(name))
   steps+=1;assert steps<180,('Escaped proof block',self.side,self.phase,self.pc)
   i=self.pc;self.visits.add(i);w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
   if op==3 or op==0 and w&63==9:
    target=0x10000000|((w&0x3ffffff)<<2)if op==3 else self.r[rs];self.r[31]=('LINK',i+2);self.visits.add(i+1);self.instruction(self.words[i+1]);self.call(target);self.pc=i+2
   elif op==0 and w&63==8:
    target=self.r[rs];self.visits.add(i+1);self.instruction(self.words[i+1]);assert target==('CALLER',31)
    assert all(self.r[j]==('CALLER',j)for j in(*range(16,24),28,30,31))and self.r[29]==('S',0)and self.f[20:]==self.caller_f[20:]
    return self.observation(('return',))
   elif op in(4,5,20,21,6):
    if op==6:
     a=self.r[rs];pred=('LE_ZERO_S32',a);answer=s32(a)<=0 if isinstance(a,int)else next(self.choices);taken=answer;likely=False
     if not isinstance(a,int):self.path.append((pred,answer))
    else:
     a,b=self.r[rs],self.r[rt];pred=eq(a,b)
     if a==b:answer=True
     elif isinstance(a,int)and isinstance(b,int):answer=a==b
     else:answer=next(self.choices);self.path.append((pred,answer))
     taken=answer if op in(4,20)else not answer;likely=op in(20,21)
    if taken or not likely:self.visits.add(i+1);self.instruction(self.words[i+1])
    self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
   else:self.instruction(w);self.pc=i+1
  raise AssertionError('No cut or ordinary return')
def compare(raw,original,syms):
 coverage=[set(),set()];phases={}
 for phase in('entry','outer','inner'):
  queue=[()];complete=[]
  while queue:
   choices=queue.pop();out=[];unfinished=[]
   for j,(side,words)in enumerate((('raw',raw),('original',original))):
    m=Block(words,choices,side,phase,syms)
    try:out.append(m.run());unfinished.append(False)
    except StopIteration:out.append((tuple(m.path),tuple(m.events)));unfinished.append(True)
    coverage[j]|=m.visits
   assert unfinished[0]==unfinished[1],('Branch depth',phase,choices)
   assert out[0]==out[1],('Block mismatch',phase,choices,repr(out[0])[-6500:],repr(out[1])[-6500:])
   if unfinished[0]:queue.extend((choices+(False,),choices+(True,)))
   else:complete.append(out[0])
  phases[phase]=dict(paths=len(complete),destinations=sorted({str(q[0][0])for q in complete}))
 return dict(phases=phases,coverage=[len(c)for c in coverage],unreached=[[i for i in range(112)if i not in c]for c in coverage])
def main():
 b,refs=r.payload(r.O/'selected-owner.o',r.FN);syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};raw=tuple(r.bound_blob(b,refs,syms));original=struct.unpack('>112I',(r.O/'original-func_15114188.bin').read_bytes())
 proof=compare(raw,original,syms);q=dict(function=r.FN,proof=proof,ordinary_ABI_block_relation_proved=True,loop_heads_and_returns_close_the_relation=True,every_public_read_independent=True,exact_private_frame=True,all_saved_registers_and_SP_restored=True,scope=__doc__,source_installed=False,matching_credit=0)
 (r.O/'block-proof-v2.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
