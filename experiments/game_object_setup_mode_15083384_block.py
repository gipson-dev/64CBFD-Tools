"""Integer block relation for all dispatch classes, arbitrary ordinary bytes.

Object and optional linked byte storage are valid and disjoint from the private
32-byte frame and immutable table. Public byte aliases are allowed. The helper
is opaque, may mutate public memory and four outgoing homes, and clobber all
volatile registers. Return type is void. No async, MMIO or portable C fault
semantics claim. Default full-word modes are covered by the exact unsigned
range-test identity; all 30 accepted mode words are executed symbolically.
"""
import json,struct
from tools.experiments import game_object_setup_mode_15083384_compile as r
from tools.experiments.game_timed_point_effect_15156b54_block import byte,combine
U=lambda x:x&0xffffffff
S=lambda x:((x&0xffffffff)^0x80000000)-0x80000000
ENTRY,STACK,OBJECT=0x15083384,0x70000000,0x30000
def plus(a,b):
 if isinstance(a,int) and isinstance(b,int):return U(a+b)
 if b==0:return a
 return ('ADD',a,b)
def bit(op,a,b):
 if isinstance(a,int) and isinstance(b,int):return {'AND':lambda:a&b,'OR':lambda:a|b}[op]()
 if a==0 and op=='OR':return b
 if b==0 and op=='OR':return a
 return (op,a,b)
class Model:
 def __init__(self,words,table,mode,child):
  self.words=words;self.table=table;self.mode=U(mode);self.child=child;self.pc=0;self.r=[('IN',i) for i in range(32)];self.r[0]=0;self.r[4]=OBJECT;self.r[5]=self.mode;self.r[29]=STACK;self.initial=self.r[:];self.stack={};self.public={};self.epoch=0;self.reads=[];self.writes=[];self.calls=[];self.visits=set();self.events=[]
 def get(self,p,n):
  if STACK-32<=p<STACK+16:
   cells=[self.stack.get(p+i,('STACK',p+i)) for i in range(n)];return combine(cells)
  if 0x8009cd54<=p<0x8009cdcc:
   assert n==4 and (p-0x8009cd54)%4==0;index=(self.table[(p-0x8009cd54)//4]-ENTRY)//4
   return ('CODE',index+int(len(self.words)==120 and index>=56))
  if p==OBJECT+0x31c and n==4 and not self.epoch and not any(p+i in self.public for i in range(4)):v=self.child
  else:v=combine([self.public.get(p+i,('MEM',self.epoch,p+i)) for i in range(n)])
  self.reads.append((p,n,v));self.events.append(('R',p,n,v));return v
 def put(self,p,v,n):
  if STACK-32<=p<STACK+16:
   for i in range(n):self.stack[p+i]=byte(v,i,n)
  else:
   for i in range(n):self.public[p+i]=byte(v,i,n)
   self.writes.append((p,n,v));self.events.append(('W',p,n,v))
 def insn(self,w):
  if not w:return
  op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;a,b=self.r[rs],self.r[rt];imm=S((w&65535)|(0xffff0000 if w&32768 else 0))
  if op==9:self.r[rt]=plus(a,imm)
  elif op==15:self.r[rt]=(w&65535)<<16
  elif op in(10,11):assert isinstance(a,int);self.r[rt]=int(S(a)<imm) if op==10 else int(a<U(imm))
  elif op==13:self.r[rt]=bit('OR',a,w&65535)
  elif op==35:self.r[rt]=self.get(plus(a,imm),4)
  elif op in(40,43):self.put(plus(a,imm),b,1 if op==40 else 4)
  elif op==0:
   if fn==37:self.r[rd]=bit('OR',a,b)
   elif fn==36:self.r[rd]=bit('AND',a,b)
   elif fn==33:self.r[rd]=plus(a,b)
   elif fn==35:self.r[rd]=U(a-b)
   elif fn==0:self.r[rd]=U(b<<sh)
   elif fn==3:self.r[rd]=U(S(b)>>sh)
   else:raise AssertionError(('SPECIAL',hex(w)))
  else:raise AssertionError(('OP',hex(w)))
  self.r[0]=0
 def call(self,target):
  assert target==0x15083568;args=tuple(self.r[4:8]);assert args[0]==OBJECT and args[1] in (118,119,120) and args[2:]==(0,0)
  self.calls.append((target,args));self.events.append(('CALL',target,args));self.epoch+=1;self.public={}
  for i in (1,2,3,*range(4,16),24,25):self.r[i]=('CALL',self.epoch,i)
  for i in range(4):self.put(self.r[29]+4*i,('HOME',i),4)
 def run(self):
  for _ in range(180):
   i=self.pc;self.visits.add(i);w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
   if op in(4,5,20,21):
    a,b=self.r[rs],self.r[rt];assert isinstance(a,int) and isinstance(b,int);take=(a==b) if op in(4,20) else (a!=b)
    if op in(4,5) or take:self.visits.add(i+1);self.insn(self.words[i+1])
    self.pc=i+1+S((w&65535)|(0xffff0000 if w&32768 else 0)) if take else i+2
   elif op==3:
    self.r[31]=('LOCAL_LINK',);self.visits.add(i+1);self.insn(self.words[i+1]);self.call(0x10000000|((w&0x3ffffff)<<2));self.pc=i+2
   elif op==0 and w&63==8:
    t=self.r[rs];self.visits.add(i+1);self.insn(self.words[i+1])
    if rs==31:
     assert t==self.initial[31] and all(self.r[j]==self.initial[j] for j in (*range(16,24),28,29,30,31))
     return self
    assert isinstance(t,tuple) and t[0]=='CODE';self.pc=t[1]-int(len(self.words)==120 and t[1]>=57)
   else:self.insn(w);self.pc=i+1
  raise AssertionError('No bounded return')
 def result(self):return self.r,self.stack,self.public,self.epoch,self.events,self.calls
def streams():
 syms={n:f[1] for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes()) if n};syms['.rodata']=syms['.rdata']=0x8009cc40
 b,refs=r.payload(r.O/'selected-owner.o',r.FN);raw=tuple(r.bound_blob(b,refs,syms));truth=struct.unpack('>121I',(r.O/'original-func_15083384.bin').read_bytes())
 retail=struct.unpack('>30I',(r.O/'original-jtbl_8009CD54.bin').read_bytes()[:120]);entries=r.normalized_pools(r.O/'selected-owner.o')['.rodata'][1];table=tuple(ENTRY+x[2] for x in entries if x[0]>=276)
 return raw,truth,table,retail,syms
def compare(raw,truth,table,retail):
 cover=[set(),set()];runs=0
 for mode in (*range(9,39),0,8,39,255,256,0x7fffffff,0x80000000,0xffffffff):
  for child in (0,0x40000,OBJECT,OBJECT+0x16c,OBJECT-0x11c):
   a=Model(raw,table,mode,child).run();b=Model(truth,retail,mode,child).run();assert a.result()==b.result(),(mode,child,a.result(),b.result());cover[0]|=a.visits;cover[1]|=b.visits;runs+=2
 # Algebraic default proof: (mode-9) modulo2^32 <30 iff mode in9..38.
 # Prefix is literal through the range gate and its delay store. Outside this
 # interval it jumps straight to the common sentinel load in each stream.
 assert raw[:5]==truth[:5]==(0x27bdffe0,0xafbf0014,0x24affff7,0x240effff,0x2de1001e)
 for words in (raw,truth):
  w=words[5];assert w>>16==0x1020 and words[6]==0xafae001c;at=6+(w&65535);assert words[at:at+5]==(0x8fb9001c,0x2401ffff,0x24060000,0x13210003,0x03202825)
 unreachable=[sorted(set(range(len(x)))-v) for x,v in zip((raw,truth),cover)]
 assert unreachable==[[67,68,79,105],[68,69,80,106]],unreachable
 return dict(symbolic_executions=runs,all30_dispatch_modes=True,all_other_32bit_modes_default_by_unsigned_range_identity=True,arbitrary_public_byte_expressions=True,linked_null_and_four_alias_classes=True,complete_register_stack_public_event_relation=True,code_pointer_registers_related_by_proved_table_label_mapping=True,coverage_words=[len(x) for x in cover],unreachable_words=unreachable,unreachable_words_preserved_literally_after_index_mapping=True,helper_contract='opaque four arguments; mutates public memory and four outgoing homes; void return')
def main():
 raw,truth,table,retail,_=streams();q=compare(raw,truth,table,retail);controls=[]
 for label,index,xor in [('range-limit',4,1),('linked-byte',18,1),('or-mask',20,1),('animation',23,1),('group-mask',63,1),('store-flags',55,1),('helper-argument',113,1)]:
  bad=list(raw);bad[index]^=xor
  try:compare(tuple(bad),truth,table,retail)
  except(AssertionError,KeyError,TypeError,IndexError):controls.append(label)
  else:raise AssertionError(('Ineffective control',label))
 q.update(function=r.FN,effective_controls=controls,scope=__doc__,source_installed=False,matching_credit=0);(r.O/'block-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
