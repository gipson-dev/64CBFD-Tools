"""Symbolic ordinary-point proof of centroid publication and positional sound.

Three valid signed16 coordinate arrays and their descriptor are disjoint from
the unescaped private frame. Inputs and provider returns are arbitrary words.
Point aliases are permitted; public reads commute before the first call because
the target performs no public write. Calls may replace all ordinary public
memory and volatile registers, and clobber their nine/twelve outgoing homes.
Centroids and the unsigned intensity snapshot must survive the first call.
No hidden/private-frame, MMIO, asynchronous, enabled-FP-trap or portable C
fault-prefix observer is modeled. Literal normalized words are checked later.
"""
import json,struct
from tools.experiments import game_triangle_centroid_sound_1500b714_compile as r
from tools.experiments.game_timed_point_effect_15156b54_block import add,byte,combine
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
def low(v,n):
 if isinstance(v,int):return v&((1<<n)-1)
 if v[0]in('LOW','SIGNED')and v[1]>=n:return low(v[2],n)
 return('LOW',n,v)
def signed(v,n):
 if isinstance(v,int):return U(((v&((1<<n)-1))^(1<<(n-1)))-(1<<(n-1)))
 if v[0]=='LOW'and v[1]>=n:return signed(v[2],n)
 if v[0]=='SIGNED'and v[1]==n:return v
 return('SIGNED',n,v)
def quotient(a,b):return (abs(a)//abs(b))*(-1 if(a<0)!=(b<0)else 1)
def bounds(v):
 if isinstance(v,int):return S(v),S(v)
 if v[0]=='LOW':return 0,(1<<v[1])-1
 if v[0]=='SIGNED':return -(1<<(v[1]-1)),(1<<(v[1]-1))-1
 if v[0]=='ADD':
  bs=[bounds(x)for x in v[1]];lo,hi=sum(x[0]for x in bs),sum(x[1]for x in bs);assert -(1<<31)<=lo<=hi<(1<<31);return lo,hi
 if v[0]=='QUOT_S32':
  a,b=bounds(v[1]),bounds(v[2]);assert b[0]==b[1]==3;return quotient(a[0],3),quotient(a[1],3)
 raise AssertionError(('Unknown word bounds',v))
class Model:
 def __init__(self,words,syms,choice):
  self.words=words;self.syms=syms;self.choice=choice;self.pc=0;self.r=[('GPR',i)for i in range(32)];self.r[0]=0;self.r[29]=('S',0);self.initial=self.r[:]
  for i in range(4):self.r[4+i]=('ARG',i)
  self.f=[('FPR',i)for i in range(32)];self.initial_f=self.f[:];self.stack={};self.reads=[];self.fp=[];self.calls=[];self.path=[];self.epoch=0;self.visits=set();self.condition=None;self.hi=self.lo=None
  self.put(('S',16),('ARG',4),4);self.put(('S',20),('ARG',5),4)
 def get(self,p,n):
  if isinstance(p,tuple)and p[0]=='S':
   cells=[self.stack.get(add(p,i),('UNINITIALIZED',add(p,i)))for i in range(n)];assert not any(isinstance(x,tuple)and x[0]=='UNINITIALIZED'for x in cells),('Uninitialized private read',p,n)
   return combine(cells)
  v=('PUBLIC',self.epoch,p,n);self.reads.append((p,n,v));return v
 def put(self,p,v,n):
  assert isinstance(p,tuple)and p[0]=='S',('Target public write',p,n)
  for i in range(n):self.stack[add(p,i)]=byte(v,i,n)
 def insn(self,w):
  if not w:return
  op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;a,b=self.r[rs],self.r[rt];imm=S((w&65535)|(0xffff0000 if w&32768 else 0))
  if op==9:self.r[rt]=add(a,imm)
  elif op==15:self.r[rt]=(w&65535)<<16
  elif op==12:
   assert w&65535 in(255,65535);self.r[rt]=low(a,8 if w&65535==255 else 16)
  elif op==13:assert isinstance(a,int);self.r[rt]=a|(w&65535)
  elif op in(33,35,36,37):
   n={33:2,35:4,36:1,37:2}[op];v=self.get(add(a,imm),n);self.r[rt]=signed(v,16)if op==33 else low(v,n*8)if n<4 else v
  elif op in(41,43):self.put(add(a,imm),b,2 if op==41 else 4)
  elif op==0:
   if fn==37:assert a==0 or b==0;self.r[rd]=b if a==0 else a
   elif fn==33:self.r[rd]=add(a,b)
   elif fn==0:self.r[rd]=U(b<<sh)if isinstance(b,int)else('SLL',sh,b)
   elif fn==3:
    if isinstance(b,int):self.r[rd]=U(S(b)>>sh)
    elif b[0]=='SLL'and b[1]==sh==16:self.r[rd]=signed(b[2],16)
    else:lo,hi=bounds(b);assert 0<=lo<=hi<1<<31;self.r[rd]=('SHR',sh,b)
   elif fn==26:
    assert b==3;lo,hi=bounds(a);assert -(1<<31)<lo<=hi<(1<<31);self.lo=('QUOT_S32',a,b);self.hi=('REM_S32',a,b)
   elif fn==18:self.r[rd]=self.lo
   elif fn==13:raise AssertionError('Unexpected reachable BREAK')
   else:raise AssertionError(('SPECIAL',hex(w)))
  elif op==17:
   if rs==4:self.f[rd]=b
   elif rs==0:self.r[rt]=self.f[rd]
   elif rs==20 and fn==32:
    lo,hi=bounds(self.f[rd]);assert 0<=lo<=hi<=65535;node=('CVT_EXACT_U16_S',self.f[rd]);self.f[sh]=node;self.fp.append(node)
   elif rs==16 and fn==60:self.condition=('LT_F32',self.f[rd],self.f[rt]);self.fp.append(self.condition)
   else:raise AssertionError(('COP1',hex(w)))
  else:raise AssertionError(('opcode',hex(w)))
  self.r[0]=0
 def call(self,t):
  n={self.syms['func_1500AF08']:9,self.syms['func_1000FA64']:12}[t];args=tuple(self.r[4+i]if i<4 else self.get(add(self.r[29],4*i),4)for i in range(n));self.calls.append((t,args));self.epoch+=1
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=('CLOBBER',self.epoch,i)
  self.f[:20]=[('CLOBBER_F',self.epoch,i)for i in range(20)];self.hi=self.lo=('CLOBBER_HILO',self.epoch);self.r[2]=('RETURN',self.epoch)
  for i in range(n):self.put(add(self.r[29],4*i),('HOME',self.epoch,i),4)
 def run(self):
  for _ in range(180):
   i=self.pc;w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(i)
   if op==3:
    self.r[31]=('LINK',i+2);self.visits.add(i+1);self.insn(self.words[i+1]);self.call(0x10000000|((w&0x3ffffff)<<2));self.pc=i+2
   elif op==0 and w&63==8:
    target=self.r[rs];self.visits.add(i+1);self.insn(self.words[i+1]);assert target==self.initial[31]
    assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30,31))and self.f[20:]==self.initial_f[20:]and self.r[2]==('RETURN',1)
    assert [t for t,_ in self.calls]==[self.syms['func_1500AF08'],self.syms['func_1000FA64']]
    assert self.path==[(('LT_F32',0x427a0000,('CVT_EXACT_U16_S',low(('ARG',0),16))),self.choice)]
    return(self.calls,sorted(self.reads,key=repr),self.fp,self.path,self.r[2])
   elif op in(4,5)or op==1 or(op==17 and rs==8):
    if op in(4,5):
     a,b=self.r[rs],self.r[rt];assert isinstance(a,int)and isinstance(b,int);take=(a==b)if op==4 else(a!=b)
    elif op==1:
     assert rt==1;lo,hi=bounds(self.r[rs]);assert lo>=0;take=True
    else:assert rt==0 and self.condition is not None;self.path.append((self.condition,self.choice));take=not self.choice
    self.visits.add(i+1);self.insn(self.words[i+1]);imm=S((w&65535)|(0xffff0000 if w&32768 else 0));self.pc=i+1+imm if take else i+2
   else:self.insn(w);self.pc=i+1
  raise AssertionError('No bounded return')
def streams(label='selected'):
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};b,refs=r.payload(r.O/(label+'-owner.o'),r.FN)
 return tuple(r.bound_blob(b,refs,syms)),struct.unpack('>120I',(r.O/('original-'+r.FN+'.bin')).read_bytes()),syms
def compare(raw,truth,syms):
 coverage=[set(),set()]
 for choice in(False,True):
  out=[]
  for j,words in enumerate((raw,truth)):
   m=Model(words,syms,choice);out.append(m.run());coverage[j]|=m.visits
  assert out[0]==out[1],('Centroid relation mismatch',choice,repr(out[0])[-16000:],repr(out[1])[-16000:])
 return dict(public_paths=2,coverage_words=[len(x)for x in coverage],unreached=[[i for i in range(len(w))if i not in c]for w,c in zip((raw,truth),coverage)],all_input_halfwords_and_argument_bits_symbolic=True,centroid_signed_division_by_three_equal=True,all_nine_vertex_and_twelve_sound_words_equal=True,unsigned_intensity_snapshot_and_cap_equal=True,first_helper_return_survives_second_helper=True,no_uninitialized_private_reads=True,preserved_registers_and_SP_equal=True)
def main():
 raw,truth,syms=streams();q=compare(raw,truth,syms);q.update(function=r.FN,scope=__doc__,source_installed=False,matching_credit=0);(r.O/'block-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
