"""Independent binary32 renderer reference, public mutations and original callers."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_attached_effect_renderer_15155cfc_compile as r
from tools.experiments import game_attached_effect_renderer_15155cfc_packet as target_packet
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ENTRY,SETUP,COS,MATRIX=0x15155CFC,0x15096934,0x15048A40,0x15043D90
OWNER,OUTPUT,ACTORS,KIND,PLAYERS,PLAYERBASE,FRAME,TABLEPTR,TABLE,FLAG=0x30000,0x70000,0x800CC2D0,0x50000,0x800DBFF0,0x90000,0x800BE9C0,0x800E03E0,0x60000,0x800D2DAB
ARITY={ENTRY:3,SETUP:1,COS:1,MATRIX:10}
u32=lambda v:v&0xFFFFFFFF
s16=lambda v:((v&65535)^32768)-32768
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
fp=lambda a,b,op:bits(floating(a)+floating(b)if op=='add'else floating(a)*floating(b))
@dataclass(frozen=True)
class Case:
 state:int=1;slot:int=0;kind:int=5;phaseByte:int=0;view:int=0;frame:int=0;mutation:int=0;seed:int=0;phase:int=0;alias:int=0
def actor(c):return ACTORS+c.slot*0x32C
def output(c):return actor(c)+0x14 if c.alias==1 else OWNER+0x18 if c.alias==2 else OUTPUT
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
 for base,n in((OWNER,160),(OUTPUT,128),(actor(c),812),(KIND,256)):
  m.update({base+i:(i*29+c.seed*37+91)&255 for i in range(n)})
 put(m,OWNER+0x10,c.slot,1);put(m,OWNER+0x11,c.state,1);put(m,OWNER+0x12,c.phaseByte,1);put(m,OWNER+0x98,bits(12.5))
 for i,v in enumerate((bits(-20.25),bits(30.5),0x80000000)):put(m,actor(c)+0x14+4*i,v)
 put(m,actor(c)+0x31C,KIND);put(m,KIND+0x75,c.kind,1);put(m,PLAYERS,PLAYERBASE)
 put(m,PLAYERBASE+s16(c.view)*0x9A0+0x380,bits(87.25));put(m,FRAME,c.frame,1);put(m,FLAG,91,1);put(m,TABLEPTR,TABLE)
 put(m,TABLE,0x06001000);put(m,TABLE+16,0x06002000)
 return m
def wave(c):return(0,0x80000000,bits(.5),bits(1.),bits(-1.),bits(.70710677),bits(-.33333334))[c.seed%7]
def provider(m,c,t,a):
 if t==SETUP:
  put(m,a[0],0xDE000000);put(m,a[0]+4,0x80087408);put(m,FLAG,0,1)
  if c.mutation&1:
   put(m,OWNER+0x10,(c.slot+1)&255,1);put(m,OWNER+0x11,0,1);put(m,OWNER+0x12,(c.phaseByte+73)&255,1)
   for i,v in enumerate((bits(41.),bits(-17.5),bits(.25))):put(m,actor(c)+0x14+4*i,v)
   put(m,KIND+0x75,4 if c.kind==5 else 5,1);put(m,OWNER+0x98,bits(-7.));put(m,PLAYERBASE+s16(c.view)*0x9A0+0x380,bits(-123.))
  return u32(a[0]+8)
 if t==COS:
  if c.mutation&2:
   for i,v in enumerate((bits(-101.),bits(.125),bits(53.))):put(m,actor(c)+0x14+4*i,v)
   put(m,OWNER+0x98,bits(23.));put(m,FRAME,read(m,FRAME,1)^1,1)
  return wave(c)
 assert t==MATRIX
 for i in range(16):put(m,a[0]+i*4,0xA7000000|c.seed<<8|i)
 if c.mutation&4:put(m,FRAME,read(m,FRAME,1)^1,1);put(m,TABLEPTR,TABLE+16)
 return 0x87654321
def reference(initial,c):
 m=dict(initial);out=output(c);calls=[]
 state=read(m,OWNER+0x11,1);slot=read(m,OWNER+0x10,1)
 if state not in(1,3):return m,calls,out
 base=ACTORS+slot*0x32C;kind=read(m,read(m,base+0x31C)+0x75,1);height=bits(85.)if kind==5 else 0
 heading=read(m,read(m,PLAYERS)+s16(c.view)*0x9A0+0x380)
 def call(t,args):calls.append((t,tuple(map(u32,args))));return provider(m,c,t,calls[-1][1])
 out=call(SETUP,(out,));w=call(COS,(read(m,OWNER+0x12,1),))
 y=fp(fp(fp(read(m,base+0x18),bits(160.),'add'),height,'add'),read(m,OWNER+0x98),'add');y=fp(fp(w,bits(15.),'mul'),y,'add')
 args=(OWNER+0x18+read(m,FRAME,1)*64,0,heading,0,bits(2.25),bits(2.25),bits(2.25),read(m,base+0x14),y,read(m,base+0x1C));call(MATRIX,args)
 put(m,out,0xDA380003);put(m,out+4,OWNER+0x18+read(m,FRAME,1)*64)
 put(m,out+8,0xD9FFFFFE);put(m,out+12,0);put(m,out+16,0xDE000000);put(m,out+20,read(m,read(m,TABLEPTR)));put(m,out+28,1);put(m,out+24,0xD9FFFFFF)
 return m,calls,u32(out+32)
class Oracle(Instructions):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=connected,arguments=(output(c),OWNER,c.view));self.c=c
 def record_call(self,t):
  assert t in ARITY,hex(t);a=tuple(map(u32,self.arguments(ARITY[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):
  value=provider(self.memory,self.c,t,self.calls[-1][1]);self.clobber(value)
  if t==COS:self.f[0]=value
 def clobber(self,value):
  for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xA5000000+j
  self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=u32(value)
@lru_cache(None)
def streams():
 syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};out=[('original',struct.unpack('>127I',(r.O/'original-func_15155CFC.bin').read_bytes()))]
 for label,name in(('raw','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=r.payload(target_packet.ROOT/target_packet.MANIFEST['object']if label=='generated'and target_packet.installed()else r.O/name,r.FN);out.append((label,tuple(r.bound_blob(b,refs,syms))))
 return out
def corpus():
 for state in range(256):yield Case(state=state,slot=25 if state&1 else 0,phaseByte=(state*73)&255,seed=state,mutation=state&7,frame=state&1,view=state&3,phase=(state&1)*8)
 for phase in range(256):yield Case(state=1+(phase&1)*2,slot=phase%26,kind=4+(phase&1),phaseByte=phase,seed=phase,mutation=phase&7,frame=phase&1,view=0xABCD0000|(phase&3))
 for state,kind,view,frame,mutation in itertools.product((1,3),(4,5),(0,3,0xABCDFFFF),(0,1),range(8)):
  yield Case(state=state,slot=25,kind=kind,phaseByte=239,view=view,frame=frame,mutation=mutation,seed=117,phase=(frame&1)*8)
def compare(c,images):
 initial=fixture(c);want,calls,value=reference(initial,c);models=[]
 for label,words in images:
  m=Oracle(words,dict(initial),c).run();assert(m.calls,m.r[2],public(m.memory))==(calls,value,public(want)),('State',label,c,m.calls,calls)
  models.append(m)
 traces=[[e for e in m.trace if not STACK-4096<=e[1]<STACK+4096]for m in models];assert all(t==traces[0]for t in traces),('Access order',c)
 return models
def callers(images):
 parent=(r.O/'original-func_151674F8.bin').read_bytes();count=0
 for window,c in itertools.product(((0x151677D8,0x15167800),(0x15167894,0x151678B8)),(Case(state=0),Case(state=1,mutation=7),Case(state=3,view=0xABCDFFFF,mutation=3))):
  initial=fixture(c);slot=0xB0000;put(initial,slot,0);desc=0x8008C4E8;put(initial,desc+8,ENTRY);want,calls,value=reference(initial,c);put(want,slot,read(initial,OWNER+8))
  pc,end=window;body=struct.unpack('>%dI'%((end-pc)//4),parent[pc-0x151674F8:end-0x151674F8])
  for label,words in images:
   code={ENTRY+4*i:w for i,w in enumerate(words)};code[end]=0;m=Oracle(body,dict(initial),c,entry=pc,connected=code)
   m.r[16]=OWNER;m.r[17]=slot;m.r[19]=output(c);m.r[20]=desc;m.r[22]=c.view;m.code=WindowCode(m.code,m);m.code.ends=(end,)
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Missing dispatcher boundary')
   assert(m.calls,m.r[2],public(m.memory))==([(ENTRY,(output(c),OWNER,u32(s16(c.view))))]+calls,value,public(want)),('Caller',label,window,c,m.calls,[(ENTRY,(output(c),OWNER,u32(s16(c.view))))]+calls,m.r[2],value,[(hex(p),v,want.get(p))for p,v in public(m.memory).items()if want.get(p)!=v][:8])
  count+=1
 return count
def main():
 target_packet.prepare()
 images=streams();seen={label:set()for label,_ in images};n=0
 for c in corpus():
  ms=compare(c,images)
  for(label,_),m in zip(images,ms):seen[label].update(m.visits)
  n+=1
 aliases=0
 for alias in(1,2):compare(Case(alias=alias,mutation=7,seed=13),images);aliases+=1
 count=callers(images);assert all(len(v)==127 for v in seen.values())
 q=dict(function=r.FN,cases=n,executions=n*4,all127_words_visited=True,all256_states_and_phase_bytes=True,valid_signed_views_and_high_register_bits=True,all_eight_helper_mutation_masks=True,ordered_public_access_traces_equal=True,all_public_bytes_calls_and_returns_equal=True,original_dispatcher_windows=2,caller_cases=count,caller_executions=count*4,guest_alias_cases=aliases,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
