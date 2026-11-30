from tools.experiments import game_huffman_parents_151f8994_packet as target_packet
"""Original Huffman parents with connected children and an independent byte/bit model."""
from pathlib import Path
from dataclasses import dataclass,replace
import itertools,json,struct,sys
from functools import cache
R=target_packet.ROOT;O=target_packet.WORK
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_huffman_pair_151f8870_oracle import Case as DecodeCase,reference as decode
from tools.tests.game_phase_lookup_150a76f0_oracle import arithmetic,ArithmeticFault
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows
u32=lambda x:x&0xFFFFFFFF
signed=lambda x:((x&0xFFFFFFFF)^0x80000000)-0x80000000
PAIR,QUAD,DECODE,BITS=0x151F8994,0x151F8B4C,0x151F8870,0x151F892C
CURSOR,COUNTER,TREES,TREE,FAST,SAMPLES,SIGNS,HEADS=0x30003,0x41000,0x50000,0x60000,0x80000,0xB0000,0xC0000,0xD0000
GLOBAL_TREE,GLOBAL_FAST=0x800E0E20,0x800E0E24
@dataclass(frozen=True)
class Case:
 kind:int=0
 counter:int=0
 bank:int=0
 packed:int=0x52
 length:int=3
 escape:int=0
 limit:int=4
 index:int=0
 phase:int=0
 seed:int=0
 tree_depth:int=0
 first:int=15
 second:int=15
 alias:int=0
 cursor:int=CURSOR
 samples:int=SAMPLES
 signs:int=SIGNS
 counterptr:int=COUNTER
 headsample:int=HEADS
 headsign:int=HEADS+4

def fixture(c):
 m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-256,256)}
 for base,size in ((c.cursor&~3,132),(c.samples,128),(c.signs,128),(c.counterptr,4),(c.headsample,8)):
  for i in range(size):m[u32(base+i)]=(i*37+c.seed*19+0xA5)&255
 put(m,c.counterptr,c.counter);put(m,c.headsample,c.samples);put(m,c.headsign,c.signs);put(m,GLOBAL_TREE,TREES);put(m,GLOBAL_FAST,FAST);put(m,arithmetic(TREES,u32(c.bank<<2)),TREE)
 for i in range(256):m[u32(FAST+(c.bank<<8)+i)]=c.packed&255;m[u32(FAST+0x2200+(c.bank<<8)+i)]=0 if c.tree_depth else c.length&255
 def tree(at,depth):
  if depth==0:m[at+2]=c.first&255;m[at+3]=c.second&255;return 4
  left=at+4;left_size=4*(2**depth-1);right=left+left_size;m[at]=1;m[at+1]=(right-at)//4;m[at+2]=255;m[at+3]=0
  tree(left,depth-1);tree(right,depth-1);return 4+2*left_size
 if c.tree_depth:tree(TREE,c.tree_depth)
 return m

def reference(c,initial):
 m=dict(initial);counter=u32(read(m,c.counterptr));cursor=arithmetic(c.cursor,counter>>3);index=u32(c.index);sample=read(m,c.headsample);sign=read(m,c.headsign);calls=[];steps=0
 tree=read(m,arithmetic(read(m,GLOBAL_TREE),u32(c.bank<<2)));table=read(m,GLOBAL_FAST)
 def pair():
  nonlocal cursor,counter
  calls.append((DECODE,(cursor,counter,u32(c.bank),tree,table)))
  dc=DecodeCase(counter=counter,bank=c.bank,cursor=cursor,table=table,tree=tree)
  a,b,cursor,counter=decode(dc,m);return a,b
 def bits(n):
  nonlocal cursor,counter
  calls.append((BITS,(cursor,counter,u32(n))))
  offset=counter&7;value=int.from_bytes(bytes(m[u32(cursor+i)]for i in range(4)),'big');result=u32(value<<offset)>>((32-n)&31)
  cursor=arithmetic(cursor,(offset+n)>>3);counter=arithmetic(counter,n);return result
 def signbit(value):
  nonlocal cursor,counter
  if value==0:return 0
  v=(m[cursor]>>(7-(counter&7)))&1
  if counter&7==7:cursor=arithmetic(cursor,1)
  counter=arithmetic(counter,1);return v
 while True:
  if c.kind==0:
   if signed(arithmetic(c.limit,index,True))<=0:break
   first,second=pair()
   if c.escape and first==15:first=arithmetic(bits(c.escape),15)
   m[sign]=signbit(first)
   if c.escape and second==15:second=arithmetic(bits(c.escape),15)
   put(m,sample,first,2);put(m,u32(sample+2),second,2);sample=arithmetic(sample,4)
   m[u32(sign+1)]=signbit(second);index=arithmetic(index,2);more=signed(arithmetic(c.limit,index,True))>0;sign=arithmetic(sign,2)
   if not more:break
  else:
   if signed(arithmetic(c.limit,counter,True))<=0 or signed(arithmetic(index,-576))>=0:break
   mask,_=pair();values=[(mask>>i)&1 for i in (3,2,1,0)]
   for i,v in enumerate(values):put(m,u32(sample+2*i),v,2)
   signword=bits(4);m[sign]=signword&255;position=3
   for i,v in enumerate(values):
    if v:v&=signword>>(position&31);position=arithmetic(position,-1)
    m[u32(sign+i)]=v&255
   unused=arithmetic(position,1);rewind=arithmetic(counter&7,unused,True);counter=arithmetic(counter,unused,True)
   if signed(rewind)<0:cursor=arithmetic(cursor,-1)
   sample=arithmetic(sample,8);sign=arithmetic(sign,4);index=arithmetic(index,4)
   if signed(arithmetic(index,-576))>=0:arithmetic(c.limit,counter,True);break
   if signed(arithmetic(c.limit,counter,True))<=0:break
  steps+=1;assert steps<32,'reference loop budget'
 put(m,c.counterptr,counter);put(m,c.headsample,sample);put(m,c.headsign,sign)
 return public(m),index,cursor,calls

def public(m):return{k:v for k,v in m.items()if not STACK-256<=k<STACK+256}

class Machine(FactoryOracle):
 def __init__(self,words,c,initial=None,entry=None,connected=None):
  initial=fixture(c)if initial is None else initial;entry=(QUAD if c.kind else PAIR)if entry is None else entry
  args=(c.cursor,c.counterptr,c.bank,c.index,c.limit,c.headsample,c.headsign)if c.kind else(c.cursor,c.counterptr,c.bank,c.index,c.escape,c.limit,c.headsample,c.headsign)
  helpers=dict(helper_code());helpers.update(connected or {});super().__init__(words,initial,c,entry=entry,arguments=tuple(map(u32,args)),connected=helpers);self.c=c;self.initial=dict(initial);self.initial_f=self.f[:];self.before=self.r[:]
 def execute(self,w):
  op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
  self.dispatched_word=w;prior=self.own_instruction;self.own_instruction=True
  try:
   if op==0 and fn in(32,34):self.r[rd]=arithmetic(self.r[rs],self.r[rt],fn==34)
   elif op==0 and fn==6:self.r[rd]=self.r[rt]>>(self.r[rs]&31)
   elif op==0 and fn==4:self.r[rd]=u32(self.r[rt]<<(self.r[rs]&31))
   elif op==8:self.r[rt]=arithmetic(self.r[rs],((w&65535)^32768)-32768)
   elif op in(34,38):
    address=u32(self.r[rs]+(((w&65535)^32768)-32768));k=address&3;value=self.get(address&~3,4)
    self.r[rt]=u32((value<<(8*k))|(self.r[rt]&((1<<(8*k))-1)))if op==34 else u32((value>>(8*(3-k)))|(self.r[rt]&u32(0xFFFFFFFF<<(8*(k+1)))))
   else:return super().execute(w)
   self.r[0]=0
  finally:self.own_instruction=prior
 def record_call(self,t):
  if t==DECODE:a=(self.r[4],self.r[8],self.r[6],self.r[16],self.r[21])
  elif t==BITS:a=(self.r[4],self.r[8],self.r[17])
  elif t in(PAIR,QUAD):return
  else:raise AssertionError(('unexpected helper',hex(t)))
  self.calls.append((t,a))
 def hook(self,t):raise AssertionError(('opaque helper forbidden',hex(t)))

@cache
def helper_code():
 rom=(R/'conker/conker.us.bin').read_bytes();d={}
 for start,n in((DECODE,47),(BITS,13)):
  at=start-0x15000000+0x2D4B0;d.update(zip(range(start,start+4*n,4),struct.unpack_from('>%dI'%n,rom,at)))
 return d

def streams():
 a=json.loads((O/'anchor.json').read_bytes());syms={n:v[1]for _,n,v,_ in symbol_rows((R/a['accepted_bank']/'conker/build/conker.us.elf').read_bytes())if n};raw=O/'selected-actual-Make/make-shadow/src/game/generated_225D20.c.o.compact';files=(raw,O/'generated-padded.o',O/'generic-padded.o');result={}
 for fn,n in(('func_151F8994',110),('func_151F8B4C',105)):
  original=list(struct.unpack('>%dI'%n,(O/(fn+'.bin')).read_bytes()));xs=[original]
  for p in files:
   b,refs=payload(p,fn);xs.append(bound_blob(b,refs,syms))
  assert all(x==original for x in xs);result[int(fn[-8:],16)]=xs
 return result

def cases():
 for kind,offset,packed in itertools.product((0,1),range(8),range(256)):
  yield Case(kind=kind,counter=offset,packed=packed,length=packed%17+1,limit=(offset+1 if kind else 2),phase=(offset&1)*8,seed=packed)
 for kind,escape,depth,offset,bank in itertools.product((0,1),(0,1,4,8,16),(0,1,3),(0,7),(0,1,33)):
  yield Case(kind=kind,counter=offset,packed=255,length=9,limit=(offset+1 if kind else 4),escape=escape,tree_depth=depth,bank=bank,first=(15 if escape else 128),second=(15 if escape else 254),seed=escape)
 for index,offset,limit in itertools.product((0,572,575,576,577,0xFFFFFFFF),(0,7),(-1,0,1,16)):
  yield Case(kind=1,counter=offset,limit=offset+limit,index=index,packed=15,length=1)
 for kind,limit,index in itertools.product((0,1),(-1,0,1,4),(0,1,4)):
  yield Case(kind=kind,counter=3,limit=limit,index=index)
 for kind,alias in itertools.product((0,1),(1,2)):
  yield Case(kind=kind,counter=7,limit=(8 if kind else 4),packed=15,length=3,escape=4,signs=SAMPLES+1 if alias==1 else SIGNS,samples=CURSOR if alias==2 else SAMPLES)

def state(m):return(m.r,m.f,m.memory,m.trace,m.calls,m.hi,m.lo,m.current_pc,m.delay_of)

def check(words,c):
 initial=fixture(c);expected=reference(c,initial);m=Machine(words,c,initial);m.run();assert(public(m.memory),m.r[2],m.r[4],m.calls)==expected,('public mismatch',c,(m.r[2],m.r[4],m.calls),expected[1:]);assert m.f==m.initial_f;return m

def main():
 target_packet.prepare()
 programs=streams();seen={PAIR:set(),QUAD:set()};count=0;sample=[]
 for c in cases():
  entry=QUAD if c.kind else PAIR;xs=[check(w,c)for w in programs[entry]];assert all(state(m)==state(xs[0])for m in xs[1:]);seen[entry].update(xs[0].visits);count+=1
  if c.packed in(0,15,255)and c.counter==7:sample.append(c)
 report=dict(cases=count,streams=4,executions=count*4,parent_words_observed={hex(k):len(v&set(range(k,k+len(programs[k][0])*4,4)))for k,v in seen.items()},helper_words_observed=len(set.union(*seen.values())&set(helper_code())),connected_original_helpers=True,independent_public_model_equal=True,full_literal_state_equal=True,native_C_not_applicable=True,hardware_FCSR_and_full_decoder_caller_not_qualified=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guest.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
