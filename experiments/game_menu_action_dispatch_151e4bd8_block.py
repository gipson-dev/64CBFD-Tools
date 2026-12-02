"""Public trace transducer relation for the frozen menu tables and valid selectors.

All pairs of observed selectors0..19 are admitted, including store-induced menu
byte aliases. Four player reads retain arbitrary signed-byte symbols partitioned
only by equality to1. Buttons are arbitrary16-bit expressions and defer is zero
or an arbitrary nonzero byte. Identical ordered read/write/call traces establish
the ordinary memory relation for every consistent alias realization. The table
is immutable and disjoint from mutable globals and the unescaped private frame.
Helpers may mutate public memory, clobber volatile registers and outgoing homes.
Return is void; raw volatile/private-PC/fault or gameplay parity is not claimed.
"""
import itertools,json,struct
from tools.experiments import game_menu_action_dispatch_151e4bd8_compile as r
from tools.experiments.game_timed_point_effect_15156b54_block import byte,combine
MENU_DATA=(r.O/'original-menu-records.bin').read_bytes()
SEQUENCE_DATA=(r.O/'original-sequence-records.bin').read_bytes()
U=lambda x:x&0xffffffff
S=lambda x:((x&0xffffffff)^0x80000000)-0x80000000
def add(a,b):
 if isinstance(a,int) and isinstance(b,int):return U(a+b)
 if b==0:return a
 if isinstance(a,tuple) and a[0] in ('MENU','SP') and isinstance(b,int):return (a[0],a[1]+b)
 return ('ADD',a,b)
def signed(v,n):
 if isinstance(v,int):return U(((v&((1<<n)-1))^(1<<(n-1)))-(1<<(n-1)))
 return ('SIGNED',n,v)
def bit(op,a,b):
 if isinstance(a,int) and isinstance(b,int):return {'AND':lambda:a&b,'OR':lambda:a|b,'XOR':lambda:a^b}[op]()
 if op=='OR' and (a==0 or b==0):return b if a==0 else a
 return(op,a,b)
class Model:
 def __init__(self,words,syms,first,second,players,defer):
  self.words=words;self.syms=syms;self.selectors=(first,second);self.players=players;self.defer=defer;self.selector_reads=0;self.pc=0;self.r=[('IN',i) for i in range(32)];self.r[0]=0;self.r[29]=('SP',0);self.initial=self.r[:];self.stack={};self.events=[];self.calls=[];self.epoch=0;self.visits=set();self.lo=None
  self.menu=MENU_DATA;self.seq=SEQUENCE_DATA
 def get(self,p,n):
  if isinstance(p,tuple) and p[0]=='SP':
   cells=[self.stack.get(add(p,i),('UNINITIALIZED',p,i)) for i in range(n)];assert not any(isinstance(x,tuple) and x[0]=='UNINITIALIZED' for x in cells);return combine(cells)
  s=self.syms
  if p==s['D_8008FDD4']:assert n==4;v=('MENU',0)
  elif p==('MENU',0x42):assert n==1 and self.selector_reads<2;v=self.selectors[self.selector_reads];self.selector_reads+=1
  elif isinstance(p,int) and s['D_800AB68C']<=p<s['D_800AB68C']+200:assert n==1;v=self.menu[p-s['D_800AB68C']]
  elif isinstance(p,int) and s['D_800AB7BC']<=p<s['D_800AB7BC']+24:assert n==2;v=struct.unpack_from('>H',self.seq,p-s['D_800AB7BC'])[0]
  elif p==s['D_8008FDC0']:assert n==2;v=('BUTTONS16',)
  elif p in [s['D_800E0AC'+str(i)] for i in range(4)]:assert n==1;v=('STATUS_BYTE',[s['D_800E0AC'+str(i)] for i in range(4)].index(p))
  elif p==s['D_800E0A86']:assert n==1;v=0 if self.defer==0 else ('NONZERO_BYTE',)
  else:raise AssertionError(('Unknown public read',p,n))
  self.events.append(('R',p,n,v));return v
 def put(self,p,v,n):
  if isinstance(p,tuple) and p[0]=='SP':
   for i in range(n):self.stack[add(p,i)]=byte(v,i,n)
  else:
   if isinstance(v,int):v&=(1<<(8*n))-1
   self.events.append(('W',p,n,v))
 def insn(self,w):
  if not w:return
  op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;a,b=self.r[rs],self.r[rt];imm=S((w&65535)|(0xffff0000 if w&32768 else 0))
  if op==9:self.r[rt]=add(a,imm)
  elif op==15:self.r[rt]=(w&65535)<<16
  elif op==10:assert isinstance(a,int);self.r[rt]=int(S(a)<imm)
  elif op in(12,14):self.r[rt]=bit('AND' if op==12 else 'XOR',a,w&65535)
  elif op in(32,33,35,37):
   n=1 if op==32 else 2 if op in (33,37) else 4;v=self.get(add(a,imm),n);self.r[rt]=signed(v,8 if op==32 else 16) if op in(32,33) else v
  elif op in(40,41,43):self.put(add(a,imm),b,{40:1,41:2,43:4}[op])
  elif op==0:
   if fn==37:self.r[rd]=bit('OR',a,b)
   elif fn==33:self.r[rd]=add(a,b)
   elif fn==0:self.r[rd]=U(b<<sh)
   elif fn==3:self.r[rd]=U(S(b)>>sh)
   elif fn==25:self.lo=U(a*b)
   elif fn==18:self.r[rd]=self.lo
   else:raise AssertionError(('SPECIAL',hex(w)))
  else:raise AssertionError(('OP',hex(w)))
  self.r[0]=0
 def eq(self,a,b):
  if isinstance(a,int) and isinstance(b,int):return a==b
  if a==b:return True
  if b==1 and isinstance(a,tuple) and a[:2]==('SIGNED',8) and a[2][0]=='STATUS_BYTE':return bool(self.players&(1<<a[2][1]))
  if a==1:return self.eq(b,a)
  if b==0 and isinstance(a,tuple) and a[:2]==('SIGNED',8) and a[2]==('NONZERO_BYTE',):return False
  if a==0:return self.eq(b,a)
  raise AssertionError(('Unknown branch predicate',a,b))
 def call(self,t):
  first=self.syms['func_1501C730'];second=self.syms['func_151E557C'];assert t in (first,second)
  args=tuple(self.r[4:8])+ (self.get(add(self.r[29],16),4),) if t==first else ()
  if t==first:assert len(args)==5 and args[0]==6 and args[2:]==(0,0,1)
  self.calls.append((t,args));self.events.append(('CALL',t,args));self.epoch+=1
  for i in (1,2,3,*range(4,16),24,25):self.r[i]=('CLOBBER',self.epoch,i)
  for i in range(5):self.put(add(self.r[29],4*i),('HOME',self.epoch,i),4)
 def run(self):
  for _ in range(180):
   i=self.pc;self.visits.add(i);w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
   if op in(4,5,20,21,1):
    if op==1:assert rt==0 and isinstance(self.r[rs],int);take=S(self.r[rs])<0
    else:take=self.eq(self.r[rs],self.r[rt]);take=take if op in(4,20) else not take
    if op not in(20,21) or take:self.visits.add(i+1);self.insn(self.words[i+1])
    self.pc=i+1+S((w&65535)|(0xffff0000 if w&32768 else 0)) if take else i+2
   elif op==3:
    self.r[31]=('LOCAL_LINK',);self.visits.add(i+1);self.insn(self.words[i+1]);self.call(0x10000000|((w&0x3ffffff)<<2));self.pc=i+2
   elif op==0 and w&63==8:
    target=self.r[rs];self.visits.add(i+1);self.insn(self.words[i+1]);assert rs==31 and target==self.initial[31];assert all(self.r[j]==self.initial[j] for j in (*range(16,24),28,29,30,31));assert self.selector_reads==2;return self
   else:self.insn(w);self.pc=i+1
  raise AssertionError('No bounded return')
def streams(syms=None):
 syms={n:f[1] for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes()) if n} if syms is None else syms
 b,refs=r.payload(r.O/'selected-owner.o',r.FN);return tuple(r.bound_blob(b,refs,syms)),struct.unpack('>123I',(r.O/'original-func_151E4BD8.bin').read_bytes()),syms
def compare(raw,truth,syms,full=True):
 cover=[set(),set()];cases=0;pairs=itertools.product(range(20),range(20),range(16),range(2)) if full else ((0,0,0,0),(2,2,15,1),(11,11,0,0),(0,0,15,1),(0,1,1,0))
 for first,second,players,defer in pairs:
  a=Model(raw,syms,first,second,players,defer).run();b=Model(truth,syms,first,second,players,defer).run();assert a.events==b.events and a.calls==b.calls,(first,second,players,defer,a.events,b.events)
  # Saved registers, SP and the RA home retain literal identity. Outgoing homes
  # are symbolic provider effects; no raw volatile-register equivalence claim.
  assert a.stack==b.stack;cover[0]|=a.visits;cover[1]|=b.visits;cases+=1
 if full:assert [len(x) for x in cover]==[123,123]
 return dict(cases=cases,symbolic_executions=cases*2,coverage_words=[len(x) for x in cover],all400_selector_read_pairs=True,all16_player_equality_partitions=True,arbitrary_signed_player_bytes=True,arbitrary_button_bits_and_nonzero_defer=True,ordered_public_read_write_call_transducers_equal=True,all_five_scene_request_words_equal=True,RA_SP_and_private_homes_equal=True,void_return_not_compared=True)
def main():
 raw,truth,syms=streams();q=compare(raw,truth,syms);controls=[]
 for label,index,xor in [('button-mask',21,1),('menu-field',26,1),('clear-state-destination',16,4),('early-exit-mode',77,1),('scene-request-category',107,1),('completion-flag',114,1)]:
  bad=list(raw);bad[index]^=xor
  try:compare(tuple(bad),truth,syms,False)
  except(AssertionError,KeyError,TypeError,IndexError):controls.append(label)
  else:raise AssertionError(('Ineffective control',label))
 q.update(function=r.FN,effective_controls=controls,scope=__doc__,source_installed=False,matching_credit=0);(r.O/'block-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
