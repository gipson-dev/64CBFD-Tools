"""Closed opcode observation proof with a scoped private-word bijection.

Each public load is universally quantified. Equal ordered load/store/call
observations imply equal public histories, including overlapping public views.
Unexposed private frame aliases and literal scratch-register/EPC fault states
are outside this ABI-scoped relation. No host floating arithmetic is used.
"""
from pathlib import Path
from tools.experiments import game_linked_attachments_update_150f6178_packet as target_packet
import hashlib,itertools,json,sys
R=target_packet.ROOT;O=target_packet.OUT;from tools.tests import game_linked_attachments_update_150f6178_reference as g
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
U=lambda n:n&0xffffffff
def add(v,k):
 if not k:return v
 if isinstance(v,int):return U(v+k)
 if v[0]=='add':return add(v[1],U(v[2]+k))
 return('add',v,U(k))
def band(v,k):
 if isinstance(v,int):return v&k
 if k==0xffffffff:return v
 if isinstance(v,tuple)and v[0]=='and':return band(v[1],v[2]&k)
 return('and',v,k)
def bor(a,b):
 if a==0:return b
 if b==0:return a
 if isinstance(a,int)and isinstance(b,int):return a|b
 return('or',*sorted((a,b),key=repr))
class Symbolic:
 def __init__(self,ws,choices,phase,raw=False,slot_map=True):
  self.ws=ws;self.h=0x1000000+phase;self.base=self.h-104;self.raw=raw;self.slot_map=slot_map;self.pc=0;self.choices=choices;self.ci=0;self.reads=0;self.epoch=0;self.events=[];self.steps=0
  self.r=[('r',i)for i in range(32)];self.r[0]=0;self.r[4]=('record',);self.r[29]=self.h;self.f=[('f',i)for i in range(32)];self.initial_r=self.r[:];self.initial_f=self.f[:];self.fcsr=('initial-FCSR',);self.hi=('initial-HI',);self.lo=('initial-LO',)
  self.memory={self.canon(p):('private-initial',self.canon(p))for p in range(self.base,self.h+16,4)};self.covered=set()
 def canon(self,p):
  if self.raw and self.slot_map:
   if p==self.base+24:return self.base+28
   if p==self.base+28:return self.base+24
  return p
 def private(self,p):return isinstance(p,int)and self.base<=p<self.h+16
 def load(self,p,n,record=True):
  if self.private(p):
   assert n==4 and p%4==0;v=self.memory[self.canon(p)];event=('R-private',self.canon(p),n,v)
  else:
   v=('public-load',self.epoch,self.reads,n);self.reads+=1;event=('R',p,n,v)
  if record:self.events.append(event)
  return v
 def store(self,p,n,v,record=True):
  v=band(v,(1<<(8*n))-1)
  if self.private(p):assert n==4 and p%4==0;self.memory[self.canon(p)]=v;event=('W-private',self.canon(p),n,v)
  else:event=('W',p,n,v)
  if record:self.events.append(event)
 def helper(self):
  a=tuple(self.r[4:8]);assert all(isinstance(v,int)for v in a[:2]);ins=tuple(self.load(a[0]+4*i,4,False)for i in range(2));outs=tuple(self.load(a[1]+4*i,4,False)for i in range(2));assert ins==g.G and outs==(self.base+84,self.base+72)and a[3]==2
  self.events.append(('CALL',g.HELPER,a,ins,outs));self.epoch+=1
  for p,tag in zip(outs,('position','direction')):
   for i in range(3):self.store(p+4*i,4,('provider-output',tag,i),False)
  for i in range(4):self.store(self.base+4*i,4,('callee-home',i),False)
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=('callee-GPR',j)
  for j in range(20):self.f[j]=('callee-FPR',j)
  self.fcsr=('provider-FCSR',);self.hi=('callee-HI',);self.lo=('callee-LO',)
 def execute(self,i):
  assert 0<=i<len(self.ws);self.covered.add(i);w=self.ws[i];op,rs,rt,rd,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>11&31,w>>6&31,w&63;imm=((w&65535)^32768)-32768
  if w==0:pass
  elif op==9:self.r[rt]=add(self.r[rs],imm)
  elif op==15:self.r[rt]=U((w&65535)<<16)
  elif op==12:self.r[rt]=band(self.r[rs],w&65535)
  elif op==13:self.r[rt]=bor(self.r[rs],w&65535)
  elif op==0 and fn==37:self.r[rd]=bor(self.r[rs],self.r[rt])
  elif op in(35,36):self.r[rt]=self.load(add(self.r[rs],imm),4 if op==35 else 1)
  elif op in(40,41,43):self.store(add(self.r[rs],imm),{40:1,41:2,43:4}[op],self.r[rt])
  elif op==49:self.f[rt]=self.load(add(self.r[rs],imm),4)
  elif op==57:self.store(add(self.r[rs],imm),4,self.f[rt])
  elif op==17 and rs==0:self.r[rt]=self.f[fs]
  elif op==17 and rs==4:self.f[fs]=self.r[rt]
  elif op==17 and rs==16 and fn==13:
   v=self.f[fs];self.f[fd]=('TRUNC.W.S',v);self.fcsr=('TRUNC-FCSR',self.fcsr,v);self.events.append(('FP', 'TRUNC.W.S',v))
  else:raise AssertionError(('Closed opcode whitelist',i,hex(w)))
  self.r[0]=0
 def run(self):
  while True:
   self.steps+=1;assert self.steps<256;pc=self.pc;w=self.ws[pc];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
   if op in(4,5,20,21):
    self.covered.add(pc);delta=((w&65535)^32768)-32768
    if op==4 and rs==rt==0:take=True
    else:
     expr=('EQ',*sorted((self.r[rs],self.r[rt]),key=repr));value=self.choices[self.ci];self.ci+=1;self.events.append(('COND',expr,value));take=value if op in(4,20)else not value
    if take or op not in(20,21):self.execute(pc+1)
    self.pc=pc+1+delta if take else pc+2
   elif op==3:
    self.covered.add(pc);target=((g.ENTRY+(pc+1)*4)&0xf0000000)|((w&0x3ffffff)<<2);assert target==g.HELPER;self.r[31]=g.ENTRY+(pc+2)*4;self.execute(pc+1);self.helper();self.pc=pc+2
   elif op==0 and fn==8:
    self.covered.add(pc);dest=self.r[rs];self.execute(pc+1);assert dest==self.initial_r[31];break
   else:self.execute(pc);self.pc=pc+1
  abi=tuple(self.r[i]for i in(*range(16,24),28,29,30,31));assert abi==tuple(self.initial_r[i]for i in(*range(16,24),28,29,30,31))
  return(self.events,self.memory,abi,self.f,self.fcsr,self.hi,self.lo)
def streams():
 raw,refs=payload(O/'selected-owner.o','func_150F6178');syms={n:int(n.rsplit('_',1)[1],16)for rr in refs.values()for _,n in rr};a=bound_blob(raw,refs,syms);b=g.original();assert len(a)==102 and len(b)==105 and a[0]==b[0]==0x27bdff98;return a,b
def prove(a,b,slot_map=True):
 paths={};coverage=[set(),set()]
 for phase,bits in itertools.product((0,8),itertools.product((False,True),repeat=7)):
  x,y=Symbolic(a,bits,phase,True,slot_map),Symbolic(b,bits,phase);sx,sy=x.run(),y.run();assert sx==sy,('Observation relation',phase,bits, next(((i,p,q)for i,(p,q)in enumerate(zip(sx[0],sy[0]))if p!=q),('terminal-state',)))
  for i,m in enumerate((x,y)):coverage[i].update(m.covered)
  key=(phase,tuple(e for e in x.events if e[0]=='COND'));paths[key]=len(x.events)
 assert coverage[1]==set(range(105))-{14};assert coverage[0]==set(range(102))-{14}
 return paths
def main():
 target_packet.prepare()
 a,b=streams();paths=prove(a,b);controls=[]
 for label,index,word in [('wrong-visibility-byte',44,(a[44]&~65535)|0x169),('wrong-dimension-constant',90,(a[90]&~65535)|0x4090),('wrong-private-spill-load',37,(a[37]&~65535)|0x20)]:
  v=a[:];v[index]=word
  try:prove(v,b)
  except(AssertionError,KeyError,IndexError):controls.append(label)
  else:raise AssertionError('Ineffective proof control: '+label)
 try:prove(a,b,False)
 except AssertionError:controls.append('missing-private-slot-bijection')
 else:raise AssertionError('Unmapped private slots incorrectly passed')
 report=dict(raw_words=102,retail_words=105,frame=104,structural_paths=len(paths),stack_phases=2,all_public_load_values_symbolic=True,ordered_public_and_canonical_private_memory_calls_and_FP_equal=True,all_terminal_FPRs_FCSR_HI_LO_and_preserved_GPRs_equal=True,private_spill_bijection=[24,28],ABI_scoped_unexposed_private_frame_disjoint=True,public_memory_aliases_supported_by_equal_history_induction=True,FP_operations_and_operands_identical_without_host_arithmetic=True,FP_trap_EPC_or_literal_scratch_fault_parity_claimed=False,retained_unreachable_word_index=14,original_helper_opaque=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 report['proof_sha256']=hashlib.sha256(json.dumps(sorted((repr(k),v)for k,v in paths.items())).encode()).hexdigest();(O/'cfg-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
