from tools.experiments import game_record_actor_spawn_150130b4_packet as target_packet
"""Symbolic MIPS callback comparison under explicit SDK32 provider contracts.

This proves value/call/frame equivalence, not instruction/fault/FCSR-trap timing.
Public bytes and initial frame bytes are independent symbols. Foreign calls may
change arbitrary public bytes and caller-save registers; only documented private
output buffers, descriptor writes and outgoing homes may change inside the frame.
Record and allocator objects are valid and disjoint from the active frame.
Floating operations use symbolic IEEE-single expressions, commuting only when
one operand is finite (so there cannot be two competing NaN payloads).
"""
from pathlib import Path
import hashlib,itertools,json,struct,sys
O=target_packet.OUT
from tools.tests import game_record_actor_spawn_150130b4_pool as workspace
g=workspace.g
U=0xffffffff;SP=g.STACK;FRAME=SP-400;RET=('pointer','return')
R=('pointer','record');FOLLOW=('pointer','follow');OUTPUT=('pointer','output');DEFAULT=('default-kind',)
def ordered(xs):return tuple(sorted(xs,key=repr))
def add(*xs):
 c=0;terms=[]
 for x in xs:
  if isinstance(x,int):c=(c+x)&U
  elif x[0]=='add':c=(c+x[1])&U;terms.extend(x[2])
  else:terms.append(x)
 return c if not terms else terms[0]if len(terms)==1 and not c else('add',c,ordered(terms))
def or32(*xs):
 c=0;terms=[]
 for x in xs:
  if isinstance(x,int):c|=x
  elif x[0]=='or':c|=x[1];terms.extend(x[2])
  else:terms.append(x)
 return c&U if not terms else terms[0]if len(terms)==1 and not c else('or',c&U,ordered(set(terms)))
def bounds(x):
 if isinstance(x,int):return x,x
 if x[0]in('public-byte','stack-byte','byte','spatial-byte','option-byte','home-byte'):
  return(1,255)if x[0]in('spatial-byte','option-byte')else(0,255)
 if x[0]=='half':return 0,65535
 if x[0]=='and':return 0,x[2]
 if x[0]=='pack':return 0,U
 if x[0]=='or':
  high=x[1]
  for term in x[2]:high|=bounds(term)[1]
  return 0,high
 return 0,U
def byte(x,i):
 if isinstance(x,int):return(x>>(24-8*i))&255
 if x[0]=='pack':return x[1][i]
 if bounds(x)[1]<=255:return x if i==3 else 0
 if x[0]=='se16'and i>=2:return x[1][1][i-2]
 return('byte',x,i)
def pack(bs):
 bs=tuple(bs)
 if all(isinstance(x,int)for x in bs):return sum(x<<(8*(len(bs)-1-i))for i,x in enumerate(bs))
 if len(bs)==4 and all(isinstance(x,tuple)and x[0]=='byte'and x[2]==i for i,x in enumerate(bs))and all(x[1]==bs[0][1]for x in bs):return bs[0][1]
 return('half'if len(bs)==2 else'pack',bs)
def and32(x,y):
 if isinstance(x,int)and isinstance(y,int):return x&y
 if not isinstance(y,int):x,y=y,x
 assert isinstance(y,int),('nonconstant AND',x,y)
 if y==U:return x
 if not y:return 0
 if y==255:return byte(x,3)
 if bounds(x)[1]<=y and y&(y+1)==0:return x
 return('and',x,y)
def shr(x,n):
 if isinstance(x,int):return x>>n
 if not n:return x
 if x[0]=='pack'and n%8==0:return pack((0,)*(n//8)+x[1][:4-n//8])
 if bounds(x)[1]<(1<<n):return 0
 return('shr',x,n)
def shl(x,n):return(x<<n)&U if isinstance(x,int)else x if not n else('shl',x,n)
def se16(x):return((x^32768)-32768)&U if isinstance(x,int)else('se16',x)
def se8(x):return((x^128)-128)&U if isinstance(x,int)else('se8',x)
def nonzero(x):
 if isinstance(x,int):return bool(x)
 if x[0]=='pointer':return True
 lo,hi=bounds(x)
 if lo>0:return True
 if hi==0:return False
 raise AssertionError(('unproved branch',x))
def less(x,y):
 if isinstance(x,int)and isinstance(y,int):return int(x<y)
 if x==('add',U,(DEFAULT,))and y==19:return 0
 a,b=bounds(x);c,d=bounds(y)
 if b<c:return 1
 if a>=d:return 0
 raise AssertionError(('unproved unsigned comparison',x,y))
def finite(x):return(isinstance(x,int)and x&0x7f800000!=0x7f800000)or(isinstance(x,tuple)and x[0]=='floatw')
def fop(op,x,y,epoch):return(op,epoch,*ordered((x,y)))if finite(x)or finite(y)else(op,epoch,x,y)
def trunc(x):return x[2]if isinstance(x,tuple)and x[0]=='floatw'and(isinstance(x[2],tuple)and x[2][0]=='se16')else('trunc',x)
class Memory:
 def __init__(self,profile,pool):self.profile=profile;self.local={};self.public={};self.version=0;self.pool=pool;self.own=False;self.events={}
 def getbyte(self,p):
  if isinstance(p,int)and FRAME<=p<SP:return self.local.get(p,('stack-byte',p-FRAME))
  if p in self.public:return self.public[p]
  kind,spatial,option,found,outcome=self.profile
  if self.version==0:
   for i in range(4):
    if p==add(R,28+i):return byte(kind,i)
   if p==add(R,32):return('spatial-byte',)if spatial else 0
  if self.version==(4 if spatial else 2)and p==add(R,33):return('option-byte',)if option else 0
  return('public-byte',self.version,p)
 def get(self,p,n):
  if n==4 and isinstance(p,int)and p in self.pool:
   if self.own:self.events.setdefault(self.version,[]).append(('control-read',(p-min(self.pool))//4))
   return self.pool[p]
  bs=[self.getbyte(add(p,i))for i in range(n)]
  result=bs[0]if n==1 else pack(bs)
  if self.own:self.events.setdefault(self.version,[]).append(('read',p,n,result))
  return result
 def put(self,p,v,n):
  if self.own:self.events.setdefault(self.version,[]).append(('write',p,n,tuple(byte(v,4-n+i)for i in range(n))))
  for i in range(n):
   at=add(p,i);b=byte(v,4-n+i)
   if isinstance(at,int)and FRAME<=at<SP:self.local[at]=b
   else:self.public[at]=b
 def snapshot(self,n=428):return tuple(self.getbyte(FRAME+i)for i in range(n))
 def public_state(self):return self.version,ordered(self.public.items())
class Machine:
 def __init__(self,words,profile,pool):
  self.words=words;self.profile=profile;self.m=Memory(profile,pool);self.r=[('input-GPR',i)for i in range(32)];self.f=[('input-FPR',i)for i in range(32)];self.r[0]=0;self.r[4]=R;self.r[29]=SP;self.r[31]=RET;self.calls=[];self.visited=set();self.initial=self.r[:];self.fp_ops={}
 def args(self,n):return tuple(self.r[4+i]if i<4 else self.m.get(add(self.r[29],i*4),4)for i in range(n))
 def execute(self,w):
  self.m.own=True
  try:self.step(w)
  finally:self.m.own=False
 def step(self,w):
  op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=((w&65535)^32768)-32768
  if not w:return
  if op==0:
   if fn==0:self.r[rd]=shl(self.r[rt],sa)
   elif fn==2:self.r[rd]=shr(self.r[rt],sa)
   elif fn==33:self.r[rd]=add(self.r[rs],self.r[rt])
   elif fn==37:self.r[rd]=or32(self.r[rs],self.r[rt])
   elif fn==36:self.r[rd]=and32(self.r[rs],self.r[rt])
   elif fn==43:self.r[rd]=less(self.r[rs],self.r[rt])
   else:raise AssertionError(('SPECIAL',hex(w)))
  elif op==9:self.r[rt]=add(self.r[rs],imm)
  elif op==11:self.r[rt]=less(self.r[rs],imm&U)
  elif op==12:self.r[rt]=and32(self.r[rs],w&65535)
  elif op==13:self.r[rt]=or32(self.r[rs],w&65535)
  elif op==15:self.r[rt]=(w&65535)<<16
  elif op in(32,33,35,36,37,49,40,41,43,57):
   p=add(self.r[rs],imm);n={32:1,33:2,35:4,36:1,37:2,49:4,40:1,41:2,43:4,57:4}[op]
   if op in(40,41,43,57):self.m.put(p,self.f[rt]if op==57 else self.r[rt],n)
   else:
    value=self.m.get(p,n)
    if op==32:value=se8(value)
    elif op==33:value=se16(value)
    if op==49:self.f[rt]=value
    else:self.r[rt]=value
  elif op==17:
   if rs==4:self.f[rd]=self.r[rt]
   elif rs==0:self.r[rt]=self.f[rd]
   elif rs==20 and fn==32:
    self.fp_ops.setdefault(self.m.version,[]).append(('cvt',self.f[rd]));self.f[sa]=('floatw',self.m.version,self.f[rd])
   elif rs==16 and fn in(0,2):
    value=fop('fadd'if fn==0 else'fmul',self.f[rd],self.f[rt],self.m.version);self.fp_ops.setdefault(self.m.version,[]).append(value);self.f[sa]=value
   elif rs==16 and fn==5:
    self.fp_ops.setdefault(self.m.version,[]).append(('abs',self.f[rd]));self.f[sa]=and32(self.f[rd],0x7fffffff)
   elif rs==16 and fn==6:self.f[sa]=self.f[rd]
   elif rs==16 and fn==13:
    self.fp_ops.setdefault(self.m.version,[]).append(('trunc',self.f[rd]));self.f[sa]=trunc(self.f[rd])
   else:raise AssertionError(('COP1',hex(w)))
  else:raise AssertionError(('opcode',hex(w)))
  self.r[0]=0
 def foreign(self,t):
  counts={g.ROTATE:4,g.TRANSFORM:7,g.SET:1,g.QUERY:2,g.FIND:1,g.FACTORY:10,g.COPY:3};a=self.args(counts[t]);before=self.m.snapshot();public=self.m.public_state();buffers=()
  if t==g.FACTORY:buffers=(tuple(self.m.getbyte(add(a[0],i))for i in range(a[1])),tuple(self.m.getbyte(add(a[2],i))for i in range(76)))
  self.calls.append((t,a,before,public,buffers));index=len(self.calls);self.m.version+=1;self.m.public={};result=('call-result',index)
  if t==g.ROTATE:
   for i in range(16):self.m.put(add(a[0],i*4),('matrix-output',index,i),4)
  elif t==g.TRANSFORM:
   for i,p in enumerate(a[4:]):self.m.put(p,('point-output',index,i),4)
  elif t==g.QUERY:result=('query-result',index)
  elif t==g.FIND:result=FOLLOW if self.profile[3]else 0
  elif t==g.FACTORY:
   self.m.put(add(a[2],1),3,1);self.m.put(add(a[2],64),or32(self.m.get(add(a[2],64),4),0x40400000),4);result=OUTPUT if self.profile[4]else 0
  elif t==g.COPY:
   copied=[self.m.getbyte(add(a[1],i))for i in range(a[2])]
   for i,v in enumerate(copied):self.m.put(add(a[0],i),v,1)
   result=a[0]
  for i in range(16):self.m.put(add(self.r[29],i),('home-byte',index,i),1)
  for r in(1,2,3,*range(4,16),24,25):self.r[r]=('caller-save',index,r)
  self.f[:20]=[('caller-save-FPR',index,i)for i in range(20)];self.r[2]=result
 def run(self):
  pc=g.ENTRY
  for _ in range(1000):
   i=(pc-g.ENTRY)//4;assert 0<=i<len(self.words),('PC',hex(pc));w=self.words[i];self.visited.add(i);op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
   if op==3:
    target=(pc&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=pc+8;self.visited.add(i+1);self.execute(self.words[i+1]);self.foreign(target);pc+=8;continue
   if op==0 and fn==8:
    target=self.r[rs];self.visited.add(i+1);self.execute(self.words[i+1])
    if target==RET:break
    assert isinstance(target,int),('JR',target);pc=target;continue
   if op in(1,4,5):
    if op==1:
     assert rt==1;assert bounds(self.r[rs])[1]<0x80000000,('unproved BGEZ',self.r[rs]);take=True
    elif self.r[rs]==self.r[rt]:take=op==4
    elif self.r[rt]==0:take=not nonzero(self.r[rs])if op==4 else nonzero(self.r[rs])
    elif self.r[rs]==0:take=not nonzero(self.r[rt])if op==4 else nonzero(self.r[rt])
    else:raise AssertionError(('unproved EQ',self.r[rs],self.r[rt]))
    self.visited.add(i+1);self.execute(self.words[i+1]);pc=pc+4+4*(((w&65535)^32768)-32768)if take else pc+8;continue
   self.execute(w);pc+=4
  else:raise AssertionError('Instruction bound')
  assert self.r[2]==1 and all(self.r[i]==self.initial[i]for i in(*range(16,24),28,29,30,31)),('return ABI',self.r)
  assert self.f[20:]==[('input-FPR',i)for i in range(20,32)]
def control_pool(words,label):
 if label=='original':
  data=bytes.fromhex(''.join(x[2:]for x in g.bindings()['jtbl_800965E4_game']['words']));return{0x800965e4+4*i:v[0]for i,v in enumerate(struct.iter_unpack('>I',data))}
 _,bytes_=workspace.load(label);return{workspace.POOL+i:int.from_bytes(bytes(bytes_[workspace.POOL+j]for j in range(i,i+4)),'big')for i in range(0,76,4)}
def proof(label,candidate_override=None,pool_override=None,persist=True):
 original=g.stream('original');candidate=candidate_override if candidate_override is not None else workspace.load(label)[0];oldpool=control_pool(original,'original');newpool=pool_override if pool_override is not None else control_pool(candidate,label);paths=0;calls=0;oldseen=set();newseen=set()
 for p in itertools.product((DEFAULT,*range(1,20)),(0,1),(0,1),(0,1),(0,1)):
  a=Machine(original,p,oldpool);b=Machine(candidate,p,newpool);a.run();b.run()
  if a.calls!=b.calls:
   for index,(x,y)in enumerate(zip(a.calls,b.calls)):
    if x!=y:
     differences=[name for name,u,v in zip(('target','arguments','frame428','public-state','buffers'),x,y)if u!=v]
     details={}
     if x[1]!=y[1]:details['arguments']=(x[1],y[1])
     if x[2]!=y[2]:details['frame_differences']=[(i,u,v)for i,(u,v)in enumerate(zip(x[2],y[2]))if u!=v][:4]
     raise AssertionError((label,p,index,differences,details))
   raise AssertionError((label,p,'call count'))
  assert a.m.snapshot()==b.m.snapshot()and a.m.public_state()==b.m.public_state(),(label,p,'final memory')
  assert a.fp_ops.keys()==b.fp_ops.keys(),(label,p,'floating epochs')
  for epoch in a.fp_ops:
   assert ordered(a.fp_ops[epoch])==ordered(b.fp_ops[epoch])and a.fp_ops[epoch][-1]==b.fp_ops[epoch][-1],(label,p,'floating operation multiset/last operation',epoch)
  assert a.m.events.keys()==b.m.events.keys(),(label,p,'memory epochs')
  for epoch in a.m.events:
   assert ordered(a.m.events[epoch])==ordered(b.m.events[epoch]),(label,p,'memory-access multiset',epoch)
  paths+=1;calls+=len(a.calls);oldseen.update(a.visited);newseen.update(b.visited)
 report=dict(label=label,symbolic_paths=paths,paired_calls=calls,all_kind_values=True,explicit_cases=19,default_kind_domain='all other u32 values',mutable_public_input_bytes_symbolic=True,frozen_dispatch_table_contract=True,all_initial_frame_bytes_independent=True,valid_provider_outputs_symbolic=True,actual_call_arguments_equal=True,complete_frame_and_28_incoming_bytes_equal=True,final_memory_and_return_ABI_equal=True,floating_operation_multiset_and_last_operation_equal_per_epoch=True,memory_access_multisets_equal_per_epoch=True,original_reachable_words=len(oldseen),candidate_reachable_words=len(newseen),word_lengths=[len(original),len(candidate)],provider_contracts='Only declared private outputs, descriptor writes and outgoing homes may change; arbitrary mutable public state changes; frozen dispatch table before dispatch; valid public objects disjoint from active frame',floating_contract='Nontrapping binary32; operation epochs prevent movement across foreign FCSR contexts; commute only with a finite operand, preventing competing NaN payloads; no instruction/fault/trap timing proof',source_installed=target_packet.installed(),matching_credit=0)
 if persist:(O/('replay-'+label+'-symbolic.json')).write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
 return report
def controls():
 words=g.stream('original');pool=control_pool(words,'original');rows=[]
 for name,old,new in [('mark',0x35cf0004,0x35cf0000),('factory-size',0x24050060,0x2405005c),('follow-index',0x9184fff3,0x9184fff4),('query-coordinate',0x44044000,0x44048000),('case19-mask',0x2401fffd,0x2401ffff),('color-order',0x00185202,0x00185402),('return',0x24020001,0x24020000),('absolute-rate',0x46000005,0x46000006)]:
  hits=[i for i,v in enumerate(words)if v==old];assert hits,(name,hex(old));changed=words[:];changed[hits[0]]=new
  try:proof('negative-'+name,changed,pool,False)
  except AssertionError as error:
   reason=repr(error);assert not any(s in reason for s in('SPECIAL','opcode','COP1','Instruction bound','PC\'')),(name,reason)
   rows.append(dict(name=name,index=hits[0],rejected=True,reason=reason[:1800]))
  else:raise AssertionError(('ineffective symbolic control',name))
 (O/'replay-symbolic-controls.json').write_bytes((json.dumps(rows,indent=2)+'\n').encode());print(json.dumps(dict(effective_symbolic_controls=len(rows))),flush=True)
if __name__=='__main__':
 for label in sys.argv[1:]:
  if label=='--controls':controls()
  else:proof(label)
