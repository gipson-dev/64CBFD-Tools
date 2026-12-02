"""Positive-count ordinary-point proof for weighted channel finalization.

Retail descriptors selecting this callback supply counts1..7 and channels0..14.
The qualified C relation requires positive count1..7, three valid signed16 point
arrays and a valid channel byte0..15, disjoint from the unescaped private frame.
The fixed seven accessed coefficient pairs are finite and in[0,1]. Providers may
replace ordinary public memory between iterations and clobber volatile registers
and nine outgoing homes. All helper words, loop roles, final state byte0x08,
saved registers/SP and last-helper return agree. No target public write precedes
any helper call. Zero has no established retail return and is explicitly outside
the C/retail return contract; the source defines an unqualified extension there.
No hidden/private-frame observer, enabled FP traps/FCSR observer, MMIO, async or
portable-C fault-prefix claim. Literal normalization and zero-path words need
separate checks after this semantic proof.
"""
import collections,json,math,struct
from tools.experiments import game_weighted_channel_state8_1500bab8_compile as r
from tools.experiments.game_timed_point_effect_15156b54_block import add,byte,combine
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
def low(v,n):
 if isinstance(v,int):return v&((1<<n)-1)
 if isinstance(v,tuple)and v[0]in('LOW','SIGNED')and v[1]==n:return('LOW',n,v[2])
 return('LOW',n,v)
def signed(v,n):
 if isinstance(v,int):return U(((v&((1<<n)-1))^(1<<(n-1)))-(1<<(n-1)))
 if isinstance(v,tuple)and v[0]in('LOW','SIGNED')and v[1]==n:v=v[2]
 return('SIGNED',n,v)
def ibounds(v):
 if isinstance(v,int):return(S(v),S(v))
 if v[0]=='SIGNED':return(-(1<<(v[1]-1)),(1<<(v[1]-1))-1)
 if v[0]=='SUB32':
  a,b=ibounds(v[1]),ibounds(v[2]);lo,hi=a[0]-b[1],a[1]-b[0];assert -(1<<31)<=lo<=hi<(1<<31);return lo,hi
 raise AssertionError(('Unknown integer bounds',v))
def fbounds(v):
 if isinstance(v,int):
  x=struct.unpack('>f',struct.pack('>I',v))[0];assert math.isfinite(x);return x,x
 if v[0]=='WEIGHT':return 0.,1.
 if v[0]=='CVT_S_W':return ibounds(v[1])
 if v[0]in('FP_ADD','FP_SUB','FP_MUL'):
  a,b=fbounds(v[1]),fbounds(v[2])
  if v[0]=='FP_ADD':lo,hi=a[0]+b[0],a[1]+b[1]
  elif v[0]=='FP_SUB':lo,hi=a[0]-b[1],a[1]-b[0]
  else:z=[x*y for x in a for y in b];lo,hi=min(z),max(z)
  # Broad absolute error allowance safely covers single-precision rounding.
  assert max(abs(lo),abs(hi))<1e7
  return lo-1.,hi+1.
 raise AssertionError(('Unknown FP bounds',v))
class Model:
 def __init__(self,words,syms):
  self.words=words;self.syms=syms;self.pc=0;self.r=[('GPR',i)for i in range(32)];self.r[0]=0;self.r[29]=('S',0);self.initial=self.r[:]
  for i in range(4):self.r[4+i]=('ARG',i)
  self.f=[('FPR',i)for i in range(32)];self.initial_f=self.f[:];self.overlay={};self.stack={};self.reads=[];self.fp=[];self.calls=[];self.epoch=0;self.visits=set();self.path=[]
  self.put(('S',16),('ARG',4),4);self.put(('S',20),('ARG',5),4)
  backs=[(i,i+1+S((w&65535)|0xffff0000))for i,w in enumerate(words)if w>>26==5 and w&32768];assert len(backs)==1
  self.back,self.loop=backs[0];self.weight_cursor=syms['D_80095C64']
 def get(self,p,n):
  if isinstance(p,tuple)and p[0]=='S':
   cells=[self.stack.get(add(p,i),('INITIAL_STACK',add(p,i)))for i in range(n)];assert not any(isinstance(v,tuple)and v[0]=='INITIAL_STACK'for v in cells),('Uninitialized private read',p,n)
   return combine(cells)
  if p==self.weight_cursor or p==add(self.weight_cursor,4):
   assert n==4;v=('WEIGHT',self.epoch,0 if p==self.weight_cursor else 1)
  else:v=('PUBLIC',self.epoch,p,n)
  self.reads.append((p,n,v));return v
 def put(self,p,v,n):
  if not(isinstance(p,tuple)and p[0]=='S'):
   assert p==add(self.syms['D_800DDBD0'],('ARG',2))and n==1 and self.epoch>=1,('Unexpected public write',p,n,v)
   self.overlay[p]=(self.epoch,low(v,8));return
  for i in range(n):self.stack[add(p,i)]=byte(v,i,n)
 def insn(self,w):
  if not w:return
  op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;a,b=self.r[rs],self.r[rt];imm=S((w&65535)|(0xffff0000 if w&32768 else 0))
  if op==9:self.r[rt]=add(a,imm)
  elif op==15:self.r[rt]=(w&65535)<<16
  elif op==12:self.r[rt]=low(a,8)if w&65535==255 else('AND',a,w&65535)
  elif op in(33,35,49):
   v=self.get(add(a,imm),2 if op==33 else 4)
   if op==49:self.f[rt]=v
   else:self.r[rt]=signed(v,16)if op==33 else v
  elif op in(40,43):self.put(add(a,imm),b,1 if op==40 else 4)
  elif op==0:
   if fn==37:assert a==0 or b==0;self.r[rd]=b if a==0 else a
   elif fn==33:self.r[rd]=add(a,b)
   elif fn==35:self.r[rd]=U(a-b)if isinstance(a,int)and isinstance(b,int)else('SUB32',a,b)
   elif fn==0:self.r[rd]=U(b<<sh)if isinstance(b,int)else('SLL',sh,b)
   elif fn==3:
    if isinstance(b,int):self.r[rd]=U(S(b)>>sh)
    else:assert b[0]=='SLL'and b[1]==sh==16;self.r[rd]=signed(b[2],16)
   else:raise AssertionError(('SPECIAL',hex(w)))
  elif op==17:
   if rs==0:self.r[rt]=self.f[rd]
   elif rs==4:self.f[rd]=b
   else:
    if rs==20 and fn==32:node=('CVT_S_W',self.f[rd]);fbounds(node)
    elif rs==16 and fn in(0,1,2):
     x,y=self.f[rd],self.f[rt];fbounds(x);fbounds(y)
     if fn==0:x,y=sorted((x,y),key=repr)
     node=({0:'FP_ADD',1:'FP_SUB',2:'FP_MUL'}[fn],x,y);fbounds(node)
    elif rs==16 and fn==13:
     lo,hi=fbounds(self.f[rd]);assert -(1<<31)<lo<=hi<(1<<31);node=('TRUNC_W_S',self.f[rd])
    else:raise AssertionError(('COP1',hex(w)))
    self.f[sh]=node;self.fp.append(node)
  else:raise AssertionError(('opcode',hex(w)))
  self.r[0]=0
 def call(self,t):
  assert not self.overlay,'Channel state written before helper';assert t==self.syms['func_1500AF08'];args=tuple(self.r[4+i]if i<4 else self.get(add(self.r[29],4*i),4)for i in range(9));self.calls.append((t,args));self.epoch+=1;self.overlay={}
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=('CLOBBER',self.epoch,i)
  self.f[:20]=[('CLOBBER_F',self.epoch,i)for i in range(20)];self.r[2]=('RETURN',self.epoch)
  for i in range(9):self.put(add(self.r[29],4*i),('HOME',self.epoch,i),4)
 def step(self,zero=False):
  i=self.pc;w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(i)
  if op==3:
   self.r[31]=('LINK',i+2);self.visits.add(i+1);self.insn(self.words[i+1]);self.call(0x10000000|((w&0x3ffffff)<<2));self.pc=i+2
  elif op in(4,5):
   if op==4:assert self.r[rt]==0;self.path.append(('ZERO',self.r[rs]));take=zero
   else:assert i==self.back;self.path.append(('BACK',self.r[rs],self.r[rt]));take=False
   self.visits.add(i+1);self.insn(self.words[i+1]);self.pc=i+1+S((w&65535)|(0xffff0000 if w&32768 else 0))if take else i+2
  elif op==0 and w&63==8:
   target=self.r[rs];self.visits.add(i+1);self.insn(self.words[i+1]);assert target==self.initial[31]
   assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30,31))and self.f[20:]==self.initial_f[20:];self.pc=-1
  else:self.insn(w);self.pc=i+1
 def prefix(self):
  while self.pc!=self.loop:self.step()
  return self
 def roles(self):
  # Recover semantic roles from the actual prefix, not hard-coded GPR numbers.
  expected={'count':signed(('ARG',0),16),'flags':low(('ARG',1),8),'channel':('ARG',2),'texture':('ARG',3),'index':('ARG',4),'points':('ARG',5),'iterations':0,'weights':self.syms['D_80095C64']}
  out={}
  for n,v in expected.items():
   hits=[i for i in range(16,24)if self.r[i]==v];assert len(hits)==1,(n,hits,self.r[16:24]);out[n]=hits[0]
  return out
 def iteration(self):
  roles=self.roles();self.r[roles['iterations']]=('ITERATION',);self.r[roles['index']]=('CURRENT_INDEX',);self.weight_cursor=add(self.syms['D_80095C64'],('WEIGHT_OFFSET',));self.r[roles['weights']]=self.weight_cursor
  initialstack=dict(self.stack);start=self.pc
  while self.pc<=self.back:self.step()
  assert len(self.calls)==1 and self.path[-1]==('BACK',add(('ITERATION',),1),signed(('ARG',0),16))
  # Nine outgoing homes may be clobbered. Saved-register cells stay intact.
  for p,v in initialstack.items():
   if -36<=p[1]<0:assert self.stack[p]==v,('Saved-register slot',p)
  final={n:self.r[i]for n,i in roles.items()}
  expected={'count':signed(('ARG',0),16),'flags':low(('ARG',1),8),'channel':('ARG',2),'texture':('ARG',3),'index':('RETURN',1),'points':('ARG',5),'iterations':add(('ITERATION',),1),'weights':add(self.weight_cursor,8)}
  assert final==expected,(final,expected)
  return (self.path[0],self.calls,sorted(self.reads,key=repr),sorted(self.fp,key=repr),final)
 def full(self,zero):
  for _ in range(180):
   self.step(zero)
   if self.pc==-1:return(self.r[2],self.calls,sorted(self.reads,key=repr),sorted(self.fp,key=repr),self.path,self.overlay)
  raise AssertionError('No bounded return')
def streams(label='selected'):
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};b,refs=r.payload(r.O/(label+'-owner.o'),r.FN)
 return tuple(r.bound_blob(b,refs,syms)),struct.unpack('>113I',(r.O/('original-'+r.FN+'.bin')).read_bytes()),syms
def compare(raw,truth,syms):
 outputs=[];coverage=[]
 for words in(raw,truth):
  one=Model(words,syms);o=one.full(False);assert o[0]==('RETURN',1)and o[-1]=={add(syms['D_800DDBD0'],('ARG',2)):(1,0x08)}
  step=Model(words,syms).prefix();v=step.iteration();assert not step.overlay
  outputs.append((o,v));coverage.append(sorted(one.visits|step.visits))
 assert outputs[0]==outputs[1],('Positive-count relation mismatch',repr(outputs[0])[-12000:],repr(outputs[1])[-12000:])
 return dict(qualified_counts=list(range(1,8)),qualified_native_channels=list(range(16)),symbolic_iteration_induction=True,coverage_words=[len(x)for x in coverage],unreached=[[i for i in range(len(w))if i not in c]for w,c in zip((raw,truth),coverage)],nine_physical_call_words_equal=True,all_ordinary_point_halfwords_symbolic=True,opaque_helper_can_mutate_point_memory=True,final_channel_byte_after_all_helpers_equal=True,last_helper_result_returned=True,zero_count_C_return_equivalence_claimed=False)
def main():
 weights=struct.unpack('>24f',(r.O/'original-weight-data.bin').read_bytes());assert all(math.isfinite(x)and 0<=x<=1 for x in weights)
 raw,truth,syms=streams();q=compare(raw,truth,syms);q.update(function=r.FN,scope=__doc__,source_installed=False,matching_credit=0);(r.O/'block-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
