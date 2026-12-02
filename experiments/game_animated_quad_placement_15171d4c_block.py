"""Ordinary-memory/void-ABI proof of the complete quad placement.

The allocator returns null or a valid nonwrapping 96-byte object, disjoint from
the private frame. Member byte stores use their exact offsets and values.
Unknown public reads include the complete canonical record-byte overlay, so
asset headers or pointer-table storage may alias the record: differing write
frontiers cannot silently share a read. Known member loads forward exact bytes.
Calls observe full physical argument words and the overlay, and may replace all
public memory plus volatile registers. The ordered FP expression stream preserves
each operation, rounding operation and operand order. No enabled-trap/MMIO/
asynchronous/private-frame observer or raw
volatile-register identity claim. Guest native-definedness is separate.
"""
import json,struct
from tools.experiments import game_animated_quad_placement_15171d4c_compile as r
from tools.experiments.game_timed_point_effect_15156b54_block import add,byte,combine,signed,mask,eq
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
class Model:
 def __init__(self,words,choices,syms):
  self.words=words;self.choices=iter(choices);self.syms=syms;self.pc=0;self.r=[('CALLER',i)for i in range(32)];self.r[0]=0;self.r[29]=('S',0);self.initial=self.r[:]
  self.f=[('CALLER_F',i)for i in range(32)];self.f[12]=('ARG',0);self.f[14]=('ARG',1);self.initial_f=self.f[:];self.r[6]=('ARG',2);self.r[7]=('ARG',3)
  self.stack={};self.overlay={};self.epoch=0;self.calls=0;self.record=None;self.events=[];self.path=[];self.fp=[];self.visits=set()
  for i in range(4,14):self.put(('S',4*i),('ARG',i),4)
 def record_offset(self,p):
  if self.record is None:return None
  if p==self.record:return 0
  if isinstance(p,tuple)and p[0]=='ADD':
   other=[x for x in p[1]if x!=self.record]
   if len(other)+1==len(p[1])and all(isinstance(x,int)for x in other):return S(sum(other)&0xffffffff)
  return None
 def snapshot(self):return tuple(sorted(self.overlay.items()))
 def get(self,p,n):
  if isinstance(p,tuple)and p[0]=='S':return combine([self.stack.get(add(p,i),('INITIAL_STACK',add(p,i)))for i in range(n)])
  off=self.record_offset(p)
  if off is not None:
   assert 0<=off<=96-n,('Invalid record read',off,n)
   return combine([self.overlay.get(off+i,('INITIAL_RECORD_BYTE',self.epoch,off+i))for i in range(n)])
  return ('MEMORY_READ',self.epoch,self.snapshot(),p,n)
 def put(self,p,v,n):
  if isinstance(p,tuple)and p[0]=='S':
   for i in range(n):self.stack[add(p,i)]=byte(v,i,n)
   return
  off=self.record_offset(p);assert off is not None and 0<=off<=96-n,('Unknown/invalid write',p,n)
  for i in range(n):self.overlay[off+i]=byte(v,i,n)
 def instruction(self,w):
  if w==0:return
  op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;a,b=self.r[rs],self.r[rt];imm=((w&65535)^32768)-32768
  if op==9:self.r[rt]=add(a,imm)
  elif op==15:self.r[rt]=(w&65535)<<16
  elif op==12:self.r[rt]=a&(w&65535)if isinstance(a,int)else('AND',a,w&65535)
  elif op in(33,35,36,37,49):
   n={33:2,35:4,36:1,37:2,49:4}[op];v=self.get(add(a,imm),n)
   if op==49:self.f[rt]=v
   else:self.r[rt]=signed(v,16)if op==33 else v
  elif op in(40,41,43,57):self.put(add(a,imm),self.f[rt]if op==57 else b,{40:1,41:2,43:4,57:4}[op])
  elif op==0:
   if fn==37:assert a==0 or b==0;self.r[rd]=b if a==0 else a
   elif fn==33:self.r[rd]=add(a,b)
   elif fn==0:self.r[rd]=U(b<<sh)if isinstance(b,int)else('SLL',sh,b)
   else:raise AssertionError(('Unsupported SPECIAL',hex(w)))
  elif op==17:
   if rs==0:self.r[rt]=self.f[rd]
   elif rs==4:self.f[rd]=b
   elif rs==20 and fn==32:
    node=('CVT_S_W',self.f[rd]);self.f[sh]=node;self.fp.append(node)
   elif rs==16 and fn in(0,1):
    node=('FP_ADD'if fn==0 else'FP_SUB',self.f[rd],self.f[rt]);self.f[sh]=node;self.fp.append(node)
   elif rs==16 and fn==13:
    node=('TRUNC_W_S',self.f[rd]);self.f[sh]=node;self.fp.append(node)
   else:raise AssertionError(('Unsupported COP1',hex(w)))
  else:raise AssertionError(('Unsupported opcode',hex(w)))
  self.r[0]=0
 def call(self,t):
  sizes={self.syms['func_15171CA0']:8,self.syms['func_15172B20']:8,self.syms['func_1516972C']:1};n=sizes[t]
  args=tuple(self.r[4+i]if i<4 else self.get(add(self.r[29],4*i),4)for i in range(n));self.events.append(('CALL',t,args,self.snapshot()));self.calls+=1;self.epoch+=1;self.overlay={}
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=('CLOBBER',self.calls,j)
  self.f[:20]=[('CLOBBER_F',self.calls,j)for j in range(20)];self.r[2]=('RETURN',self.calls)
  if t==self.syms['func_15171CA0']:self.record=self.r[2]
  for i in range(n):self.put(add(self.r[29],4*i),('HOME',self.calls,i),4)
 def run(self):
  steps=0
  while self.pc<len(self.words):
   steps+=1;assert steps<160;i=self.pc;w=self.words[i];self.visits.add(i);op,rs,rt=w>>26,w>>21&31,w>>16&31
   if op==3:
    self.r[31]=('LINK',i+2);self.visits.add(i+1);self.instruction(self.words[i+1]);self.call(0x10000000|((w&0x3ffffff)<<2));self.pc=i+2
   elif op==0 and w&63==8:
    target=self.r[rs];self.visits.add(i+1);self.instruction(self.words[i+1]);assert target==('CALLER',31)
    assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30,31))and self.f[20:]==self.initial_f[20:]
    return(tuple(self.path),tuple(self.events),self.snapshot(),tuple(self.fp))
   elif op in(4,5,20,21):
    a,b=self.r[rs],self.r[rt];pred=eq(a,b)
    if a==b:answer=True
    elif isinstance(a,int)and isinstance(b,int):answer=a==b
    else:answer=next(self.choices);self.path.append((pred,answer))
    taken=answer if op in(4,20)else not answer;likely=op in(20,21)
    if taken or not likely:self.visits.add(i+1);self.instruction(self.words[i+1])
    self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
   else:self.instruction(w);self.pc=i+1
  raise AssertionError('No return')
def compare(raw,truth,syms):
 queue=[()];coverage=[set(),set()];paths=0
 while queue:
  choices=queue.pop();out=[];unfinished=[]
  for j,words in enumerate((raw,truth)):
   m=Model(words,choices,syms)
   try:out.append(m.run());unfinished.append(False)
   except StopIteration:out.append((tuple(m.path),tuple(m.events)));unfinished.append(True)
   coverage[j]|=m.visits
  assert unfinished[0]==unfinished[1],('Branch depth',choices)
  assert out[0]==out[1],('Proof mismatch',choices,repr(out[0])[-6000:],repr(out[1])[-6000:])
  if unfinished[0]:queue.extend((choices+(False,),choices+(True,)))
  else:paths+=1
 return dict(paths=paths,coverage_words=[len(x)for x in coverage],unreached=[[i for i in range(len(w))if i not in s]for w,s in zip((raw,truth),coverage)])
def main():
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};b,refs=r.payload(r.O/'selected-owner.o',r.FN);raw=tuple(r.bound_blob(b,refs,syms));truth=struct.unpack('>110I',(r.O/('original-'+r.FN+'.bin')).read_bytes());q=compare(raw,truth,syms)
 (r.O/'block-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
