"""Loop-free ordinary-ABI proof with independent ordered public reads.

Each public read is fresh, overapproximating aliases and arbitrary provider
mutations. Providers preserve only the ordinary callee-saved ABI, may overwrite
all four outgoing argument homes, and return arbitrary words. No MMIO,
asynchronous observer, private-stack introspection or fault-prefix claim.
"""
import json,struct
from tools.experiments import game_actor_lifetime_dispatch_151321d0_compile as r
from tools.experiments import game_actor_lifetime_dispatch_151321d0_packet as target_packet
from tools.experiments.game_tapered_triangle_renderer_151564f8_block import Renderer
from tools.experiments.game_timed_point_effect_15156b54_block import add,eq,s32
def comm(kind,a,b):
 if isinstance(a,int)and isinstance(b,int):return (a&b)if kind=='AND'else(a*b)&0xffffffff
 return(kind,tuple(sorted((a,b),key=repr)))
class Lifetime(Renderer):
 def __init__(self,words,choices):
  super().__init__(words,choices);self.r[4]=('ACTOR',);self.initial=self.r[:];self.initial_f=self.f[:];self.visits=set()
 def instruction(self,w):
  op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63;a,b=self.r[rs],self.r[rt]
  if op==0 and fn==36:self.r[rd]=comm('AND',a,b)
  elif op==0 and fn==25:self.lo=comm('MUL32',a,b);self.hi=('MUL32_HI',tuple(sorted((a,b),key=repr)))
  elif op==0 and fn==18:self.r[rd]=self.lo
  elif op==0 and fn==42:self.r[rd]=int(s32(a)<s32(b))if isinstance(a,int)and isinstance(b,int)else('SLT32',a,b)
  elif op==11:
   imm=((w&65535)^32768)-32768;assert imm==1
   self.r[rt]=int(a<1)if isinstance(a,int)else('BOOL_ZERO',a)
  else:super().instruction(w)
  self.r[0]=0
 def call(self,t):
  self.events.append(('CALL',t,(self.r[4],)));self.calls+=1;self.epoch+=1
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=('CLOBBER',self.calls,j)
  self.f[:20]=[('CLOBBER_F',self.calls,j)for j in range(20)];self.hi=self.lo=('CLOBBER_HILO',self.calls);self.r[2]=('RETURN',self.calls)
  for j in range(4):self.put(add(self.r[29],4*j),('HOME',self.calls,j),4,False)
 def run(self):
  steps=0
  while self.pc<len(self.words):
   steps+=1;assert steps<150
   i=self.pc;self.visits.add(i);w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
   if op==3 or op==0 and w&63==9:
    target=0x10000000|((w&0x3ffffff)<<2)if op==3 else self.r[rs];self.r[31]=('LINK',i+2);self.visits.add(i+1);self.instruction(self.words[i+1]);self.call(target);self.pc=i+2
   elif op==0 and w&63==8:
    target=self.r[rs];self.visits.add(i+1);self.instruction(self.words[i+1]);assert target==self.initial[31]
    assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30,31))and self.f[20:]==self.initial_f[20:]
    return tuple(self.path),tuple(self.events),tuple(sorted(self.stack.items(),key=repr))
   elif op in(4,5,20,21,1):
    if op in(4,5,20,21):
     a,b=self.r[rs],self.r[rt];pred=eq(a,b)
     if a==b:answer=True
     elif isinstance(a,int)and isinstance(b,int):answer=a==b
     else:answer=next(self.choices);self.path.append((pred,answer))
     taken=answer if op in(4,20)else not answer;likely=op in(20,21)
    else:
     assert rt in(0,1,2,3);a=self.r[rs];pred=('GE_ZERO_S32',a)
     if isinstance(a,int):answer=s32(a)>=0
     else:answer=next(self.choices);self.path.append((pred,answer))
     taken=answer if rt in(1,3)else not answer;likely=rt in(2,3)
    if taken or not likely:self.visits.add(i+1);self.instruction(self.words[i+1])
    self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
   else:self.instruction(w);self.pc=i+1
  raise AssertionError('No ordinary return')
def compare(raw,truth):
 queue=[()];paths=set();coverage=[set(),set()]
 while queue:
  choices=queue.pop();out=[];unfinished=[]
  for j,words in enumerate((raw,truth)):
   m=Lifetime(words,choices)
   try:out.append(m.run());unfinished.append(False)
   except StopIteration:out.append((tuple(m.path),tuple(m.events)));unfinished.append(True)
   coverage[j]|=m.visits
  assert unfinished[0]==unfinished[1],('Branch-depth',choices)
  assert out[0]==out[1],('Mismatch',choices,repr(out[0])[-2500:],repr(out[1])[-2500:])
  if unfinished[0]:queue.extend((choices+(False,),choices+(True,)))
  else:paths.add(repr(out[0][0]))
 return dict(paths=len(paths),coverage=[len(c)for c in coverage],unreached=[[i for i in range(len(raw))if i not in c]for c in coverage])
def main():
 target_packet.prepare()
 data,refs=r.payload(r.O/'selected-owner.o',r.FN);syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};raw=tuple(r.bound_blob(data,refs,syms));truth=struct.unpack('>119I',(r.O/'original-func_151321D0.bin').read_bytes());proof=compare(raw,truth)
 q=dict(function=r.FN,proof=proof,normalization_proved=True,ordinary_valid_storage_and_one_argument_callback_ABI=True,ordered_public_reads_writes_calls_and_branch_predicates_equal=True,exact_private_homes_equal=True,all_saved_GPRs_FPRs_SP_and_entry_RA_restored=True,scope=__doc__,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-symbolic-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
