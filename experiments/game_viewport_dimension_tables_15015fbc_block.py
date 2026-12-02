"""All-input ordinary-memory proof for the fixed dimension/viewport tables.

Width and height are independent arbitrary32-bit symbols. The global cluster
is a valid nonwrapping128-byte region at a measured linked placement. All
threshold symbols preserve offsets within that same cluster. Each loop branch
is determined by table addresses, not by dimensions or initial data. Loads
forward exact bytes of preceding stores; all untouched bytes are preserved.
Final public bytes, signed shifted return, saved GPRs and SP/GP/RA agree.
Independent stores may schedule differently. No asynchronous/MMIO/enabled
fault observation or raw volatile-register/HI/LO identity claim is made.
"""
import json,struct
from tools.experiments import game_viewport_dimension_tables_15015fbc_compile as r
from tools.experiments.game_timed_point_effect_15156b54_block import add,byte,combine
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
def shift(v,n):
 if isinstance(v,int):return U(S(v)>>n)
 if n==0:return v
 if v[0]=='SRA32':return('SRA32',min(31,v[1]+n),v[2])
 return('SRA32',n,v)
def mul(a,b):
 if isinstance(a,int)and isinstance(b,int):return U(a*b)
 return('MUL32',*sorted((a,b),key=repr))
def expected(base):
 w,h=('ARG',0),('ARG',1);hw,hh,qw,qh=shift(w,1),shift(h,1),shift(w,2),shift(h,2);tw,th=mul(qw,3),mul(qh,3);out={}
 def put(off,v,n):
  for i in range(n):out[base+off+i]=byte(v,i,n)
 put(0,w,4);put(24,h,4)
 for i,v in enumerate((w,hw,hw,w)):put(4+4*i,v,4)
 for i,v in enumerate((hh,hh,hh,h)):put(28+4*i,v,4)
 pairs=((hw,hh),(hw,hh),(hw,hh),(hw,hh),(hw,hh),(hw,qh),(hw,th),(hw,hh),(0,0),(0,0),(qw,qh),(tw,qh),(hw,th),(hw,hh),(0,0),(qw,qh),(tw,qh),(qw,th),(tw,th),(hw,hh))
 for i,(x,y)in enumerate(pairs):put(48+4*i,x,2);put(50+4*i,y,2)
 assert len(out)==120
 return out,hw
class Model:
 def __init__(self,words,base):
  self.words=words;self.base=base;self.r=[('GPR',i)for i in range(32)];self.r[0]=0;self.r[4]=('ARG',0);self.r[5]=('ARG',1);self.initial=self.r[:];self.public={};self.pc=0;self.lo=self.hi=None;self.visits=set();self.reads=[];self.writes=[];self.branches=[]
 def put(self,p,v,n):
  assert isinstance(p,int)and self.base<=p<=self.base+128-n,('Out-of-cluster write',p,n)
  for i in range(n):self.public[p+i]=byte(v,i,n)
  self.writes.append((p,n,v))
 def get(self,p,n):
  assert isinstance(p,int)and self.base<=p<=self.base+128-n
  v=combine([self.public.get(p+i,('INITIAL_BYTE',p+i))for i in range(n)]);self.reads.append((p,n,v));return v
 def instruction(self,w):
  if not w:return
  op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;a,b=self.r[rs],self.r[rt];imm=((w&65535)^32768)-32768
  if op==15:self.r[rt]=(w&65535)<<16
  elif op==9:self.r[rt]=add(a,imm)
  elif op==35:self.r[rt]=self.get(add(a,imm),4)
  elif op in(41,43):self.put(add(a,imm),b,2 if op==41 else 4)
  elif op==0:
   if fn==37:assert a==0 or b==0;self.r[rd]=b if a==0 else a
   elif fn==33:self.r[rd]=add(a,b)
   elif fn==35:assert isinstance(a,int)and isinstance(b,int);self.r[rd]=U(a-b)
   elif fn==3:self.r[rd]=shift(b,sh)
   elif fn==2:self.r[rd]=b>>sh if isinstance(b,int)else('SRL32',sh,b)
   elif fn==0:self.r[rd]=U(b<<sh)if isinstance(b,int)else('SLL32',sh,b)
   elif fn==43:assert isinstance(a,int)and isinstance(b,int);self.r[rd]=int(a<b)
   elif fn==25:self.lo=mul(a,b);self.hi=('HI_U32_PRODUCT',a,b)
   elif fn==18:self.r[rd]=self.lo
   else:raise AssertionError(('Unsupported SPECIAL',hex(w)))
  else:raise AssertionError(('Unsupported opcode',hex(w)))
  self.r[0]=0
 def run(self):
  for _ in range(400):
   i=self.pc;assert 0<=i<len(self.words);w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(i)
   if op==0 and w&63==8:
    target=self.r[rs];self.visits.add(i+1);self.instruction(self.words[i+1]);assert target==self.initial[31]
    assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30,31));want,answer=expected(self.base);assert self.public==want,('Public bytes',repr(self.public)[-1000:],repr(want)[-1000:]);assert self.r[2]==answer,('Return',self.r[2],answer)
    return dict(overlay=self.public,answer=self.r[2])
   if op in(4,5,20,21):
    a,b=self.r[rs],self.r[rt];assert isinstance(a,int)and isinstance(b,int),('Dimension-dependent branch',i,a,b)
    taken=(a==b)if op in(4,20)else(a!=b);self.branches.append((i,taken))
    if taken or op not in(20,21):self.visits.add(i+1);self.instruction(self.words[i+1])
    self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
   else:self.instruction(w);self.pc=i+1
  raise AssertionError('Bounded loop did not terminate')
def compare(raw,truth,base):
 models=[Model(w,base)for w in(raw,truth)];out=[m.run()for m in models];assert out[0]==out[1]
 return dict(coverage_words=[len(m.visits)for m in models],unreached=[[i for i in range(len(w))if i not in m.visits]for w,m in zip((raw,truth),models)],all32bit_dimension_words=True,public_written_bytes=120,public_read_counts=[len(m.reads)for m in models],public_write_counts=[len(m.writes)for m in models],saved_state_and_shifted_return_equal=True)
def main():
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};b,refs=r.payload(r.O/'selected-owner.o',r.FN);raw=tuple(r.bound_blob(b,refs,syms));truth=struct.unpack('>106I',(r.O/'original-func_15015FBC.bin').read_bytes());q=compare(raw,truth,0x800be638);q.update(scope=__doc__,source_installed=False,matching_credit=0);(r.O/'block-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
