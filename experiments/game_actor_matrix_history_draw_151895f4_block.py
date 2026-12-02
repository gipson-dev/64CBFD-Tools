"""Cutpoint induction for ordinary memory and the Gfx*/three-word ABI.

Public read values are stable only for an identical address/width within a
call/write-free epoch. Different addresses/widths are independent symbolic
values, overapproximating aliases; every public write/call starts a fresh epoch.
Writes and calls must agree in order. Reordered ordinary reads are allowed.
The private frame is disjoint from public storage. The escaped four-byte output
at incoming SP-44 has the same physical address and may be rewritten by any
later provider. Other private homes are compared by logical role and caller
saved state. Scope excludes MMIO, asynchronous observers, private-code/frame
introspection, enabled faults, and raw volatile GPR/HI/LO identity. Original
and padded literal machine/fault streams require separate qualification.
"""
import json,struct
from tools.experiments import game_actor_matrix_history_draw_151895f4_compile as r
from tools.experiments.game_timed_point_effect_15156b54_block import byte,combine,signed,mask
U=lambda x:x&0xffffffff
S=lambda x:((x&0xffffffff)^0x80000000)-0x80000000
def add(a,b):
 if isinstance(a,int)and isinstance(b,int):return U(a+b)
 if isinstance(a,tuple)and a[0]=='S'and isinstance(b,int):return ('S',a[1]+S(b))
 if isinstance(b,tuple)and b[0]=='S'and isinstance(a,int):return add(b,a)
 terms={};constant=0
 def take(x,c=1):
  nonlocal constant
  if isinstance(x,int):constant=U(constant+c*x)
  elif x[0]=='SUM':
   constant=U(constant+c*x[1])
   for k,v in x[2]:take(v,c*k)
  elif x[0]=='SCALE':take(x[2],c*x[1])
  else:terms[x]=U(terms.get(x,0)+c)
 take(a);take(b);items=tuple(sorted(((c,v)for v,c in terms.items()if c),key=repr))
 if not items:return constant
 if not constant and len(items)==1:
  c,v=items[0];return v if c==1 else('SCALE',c,v)
 return('SUM',constant,items)
def mul(a,b):
 if isinstance(a,int)and isinstance(b,int):return U(a*b)
 if a==0 or b==0:return 0
 if a==1:return b
 if b==1:return a
 if isinstance(a,int):
  if isinstance(b,tuple)and b[0]=='SUM':return add(a*b[1],sum_terms([(a*c,v)for c,v in b[2]]))
  if isinstance(b,tuple)and b[0]=='SCALE':return mul(U(a*b[1]),b[2])
  return('SCALE',U(a),b)
 if isinstance(b,int):return mul(b,a)
 args=[];constant=1
 def take(v):
  nonlocal constant
  if isinstance(v,int):constant=U(constant*v)
  elif v[0]=='SCALE':constant=U(constant*v[1]);take(v[2])
  elif v[0]=='MUL':
   for x in v[1]:take(x)
  else:args.append(v)
 take(a);take(b);v=('MUL',tuple(sorted(args,key=repr)))
 return v if constant==1 else mul(constant,v)
def sum_terms(xs):
 out=0
 for c,v in xs:out=add(out,mul(c,v))
 return out
def equal(a,b):return ('EQ',tuple(sorted((a,b),key=repr)))
SAVED=tuple(range(16,24))+(30,31)
HEAD={'original':71,'raw':70}
ROLES={'original':dict(cursor=22,draw=20,actor=23,matrices=30,opacity=17,index=16,current=18,increment=19,count=3,alpha=21),
       'raw':dict(cursor=23,draw=20,actor=30,matrices=8,opacity=16,index=17,current=18,increment=19,count=3,alpha=22)}
class Block:
 def __init__(self,words,choices,side,phase,syms):
  self.words=words;self.choices=iter(choices);self.side=side;self.phase=phase;self.syms=syms;self.pc=0 if phase=='entry'else HEAD[side]
  self.r=[('CALLER',i)if phase=='entry'else('SCRATCH',side,i)for i in range(32)];self.r[0]=0;self.r[28]=('CALLER',28);self.r[29]=('S',0 if phase=='entry'else-144)
  self.stack={};self.path=[];self.events=[];self.reads=set();self.epoch=0;self.calls=0;self.visits=set();self.hi=self.lo=None
  self.r[4]=('CURSOR',);self.r[5]=('DRAW',);self.r[6]=('VIEW_RAW',)
  if phase!='entry':
   for j,reg in enumerate(SAVED):self.put(('S',-144+32+4*j),('CALLER',reg),4)
   for role,reg in ROLES[side].items():self.r[reg]=('ROLE',role)
   self.r[ROLES[side]['alpha']]=syms['D_800DF7C4']
   if side=='raw':self.r[21]=syms['D_800DF7C0']
   self.put(('S',8),('VIEW_RAW',),4);self.put(('S',-144+(0x58 if side=='original'else 0x68)),('SAVED_FLAGS',),4)
   self.put(('S',-44),('CHANNEL',),4)
 def get(self,p,n):
  if isinstance(p,tuple)and p[0]=='S':return combine([self.stack.get(add(p,i),('INITIAL_STACK',add(p,i)))for i in range(n)])
  self.reads.add((self.epoch,p,n));return('READ',self.epoch,p,n)
 def put(self,p,v,n):
  if isinstance(p,tuple)and p[0]=='S':
   for i in range(n):self.stack[add(p,i)]=byte(v,i,n)
  else:self.events.append(('W',p,n,mask(v,8*n)));self.epoch+=1
 def instruction(self,w):
  if w==0:return
  op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;a,b=self.r[rs],self.r[rt];imm=((w&65535)^32768)-32768
  if op==9:self.r[rt]=add(a,imm)
  elif op==15:self.r[rt]=(w&65535)<<16
  elif op in(35,33,36):
   n={35:4,33:2,36:1}[op];v=self.get(add(a,imm),n);self.r[rt]=signed(v,16)if op==33 else v
  elif op in(40,41,43):self.put(add(a,imm),b,{40:1,41:2,43:4}[op])
  elif op==10:self.r[rt]=int(S(a)<imm)if isinstance(a,int)else('SLT32',a,imm)
  elif op==0:
   if fn==37:assert b==0 or a==0;self.r[rd]=a if b==0 else b
   elif fn==33:self.r[rd]=add(a,b)
   elif fn==35:self.r[rd]=add(a,mul(0xffffffff,b))
   elif fn==0:self.r[rd]=mul(b,1<<sh)
   elif fn==3:self.r[rd]=U(S(b)>>sh)if isinstance(b,int)else('SRA',sh,b)
   elif fn==25:self.lo=mul(a,b);self.hi=('MULHI_U32',a,b)
   elif fn==26:
    assert isinstance(b,int)and b==812;self.lo=('DIV_S32',a,b);self.hi=('REM_S32',a,b)
   elif fn==18:self.r[rd]=self.lo
   else:raise AssertionError(('Unsupported opcode',hex(w)))
  else:raise AssertionError(('Unsupported opcode',hex(w)))
  self.r[0]=0
 def call(self,target):
  names={'func_150849CC':2,'func_1503DA9C':4,'func_1502DB20':1,'func_1502C974':5};counts={self.syms[n]:c for n,c in names.items()};count=counts[target]
  args=tuple(self.r[4+i]if i<4 else self.get(add(self.r[29],4*i),4)for i in range(count))
  if target==self.syms['func_150849CC']:assert args[1]==('S',-44)
  self.events.append(('CALL',target,args,self.get(('S',-44),4)));self.calls+=1;self.epoch+=1
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=('CLOBBER',self.calls,j)
  self.r[2]=('RETURN',self.calls);self.hi=self.lo=('CLOBBER_HILO',self.calls)
  self.put(('S',-44),('ESCAPED_CHANNEL',self.calls),4)
  for j in range(4):self.put(add(self.r[29],4*j),('HOME',self.calls,j),4)
 def boundary(self):
  assert self.r[29]==('S',-144)and self.r[28]==('CALLER',28)
  for j,reg in enumerate(SAVED):assert self.get(('S',-144+32+4*j),4)==('CALLER',reg),('Saved home',reg)
  p=ROLES[self.side];assert self.r[p['alpha']]==self.syms['D_800DF7C4']
  if self.side=='raw':assert self.r[21]==self.syms['D_800DF7C0']
  q={k:self.r[v]for k,v in p.items()if k!='alpha'};q['savedFlags']=self.get(('S',-144+(0x58 if self.side=='original'else 0x68)),4);q['view']=self.get(('S',8),4);q['channel']=self.get(('S',-44),4)
  return ('loop',q)
 def observation(self,end):return(end,tuple(self.path),tuple(self.events))
 def run(self):
  steps=0
  while self.pc<len(self.words):
   if steps and self.pc==HEAD[self.side]:return self.observation(self.boundary())
   steps+=1;assert steps<160
   i=self.pc;self.visits.add(i);w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
   if op==3:
    target=0x10000000|((w&0x3ffffff)<<2);self.r[31]=('LINK',i+2);self.visits.add(i+1);self.instruction(self.words[i+1]);self.call(target);self.pc=i+2
   elif op==0 and w&63==8:
    target=self.r[rs];self.visits.add(i+1);self.instruction(self.words[i+1]);assert target==('CALLER',31)
    assert all(self.r[j]==('CALLER',j)for j in(*range(16,24),28,30,31))and self.r[29]==('S',0)
    return self.observation(('return',self.r[2]))
   elif op in(1,4,5,6,20,21):
    a,b=self.r[rs],self.r[rt]
    if op==1:assert rt==0;pred=('LT_ZERO_S32',a);answer=S(a)<0 if isinstance(a,int)else next(self.choices);taken=answer;likely=False
    elif op==6:pred=('LE_ZERO_S32',a);answer=S(a)<=0 if isinstance(a,int)else next(self.choices);taken=answer;likely=False
    else:
     pred=equal(a,b);answer=True if a==b else a==b if isinstance(a,int)and isinstance(b,int)else next(self.choices);taken=answer if op in(4,20)else not answer;likely=op in(20,21)
    if not(isinstance(a,int)and (op in(1,6)or isinstance(b,int)))and not(op not in(1,6)and a==b):self.path.append((pred,answer))
    if taken or not likely:self.visits.add(i+1);self.instruction(self.words[i+1])
    self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
   else:self.instruction(w);self.pc=i+1
  raise AssertionError('No return/cut')
def compare(raw,truth,syms):
 coverage=[set(),set()];phases={}
 for phase in ('entry','loop'):
  queue=[()];done=[]
  while queue:
   choices=queue.pop();obs=[];unfinished=[]
   for j,(side,words)in enumerate((('raw',raw),('original',truth))):
    m=Block(words,choices,side,phase,syms)
    try:obs.append(m.run());unfinished.append(False)
    except StopIteration:obs.append((tuple(m.path),tuple(m.events)));unfinished.append(True)
    coverage[j]|=m.visits
   assert unfinished[0]==unfinished[1],('Branch count',phase,choices)
   assert obs[0]==obs[1],('Block mismatch',phase,choices,repr(obs[0])[-5000:],repr(obs[1])[-5000:])
   if unfinished[0]:queue.extend((choices+(False,),choices+(True,)))
   else:done.append(obs[0])
  phases[phase]=dict(paths=len(done),destinations=sorted({x[0][0]for x in done}))
 return dict(phases=phases,coverage=[len(s)for s in coverage],unreached=[[i for i in range(108)if i not in s]for s in coverage])
def main():
 b,refs=r.payload(r.O/'selected-owner.o',r.FN);syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};raw=tuple(r.bound_blob(b,refs,syms));truth=struct.unpack('>108I',(r.O/('original-'+r.FN+'.bin')).read_bytes());q=compare(raw,truth,syms)
 (r.O/'block-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
