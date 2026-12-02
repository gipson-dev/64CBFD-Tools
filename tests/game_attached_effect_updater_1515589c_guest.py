"""Independent binary32 state-machine model and original callback window."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_attached_effect_updater_1515589c_compile as r
from tools.experiments import game_attached_effect_updater_1515589c_packet as target_packet
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ENTRY,SOUND,COS,CREATE,REMOVE=0x1515589C,0x10010F30,0x15048A40,0x1515D5F8,0x1515F10C
OWNER,CHILD,OTHER,ACTORS,KIND,DELTA,FLAGS=0x30000,0x40000,0x42000,0x800CC2D0,0x50000,0x800BE9E4,0x800D2E68
ARITY={ENTRY:1,SOUND:5,COS:1,CREATE:10,REMOVE:1}
u32=lambda v:v&0xFFFFFFFF
s32=lambda v:((v&0xFFFFFFFF)^0x80000000)-0x80000000
s16=lambda v:((v&65535)^32768)-32768
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
fp=lambda a,b,op:bits(floating(a)+floating(b)if op=='add'else floating(a)*floating(b))
@dataclass(frozen=True)
class Case:
 state:int=1;slot:int=0;kind:int=5;phaseByte:int=0;timer:int=120;delta:int=1;flag:int=0;blocked:int=0;water:int=0;child:int=1;outcome:int=1;mutation:int=0;seed:int=0;phase:int=0;alias:int=0
def actor(c):return ACTORS+c.slot*0x32C
def child(c):return (OWNER+0x20 if c.alias==1 else actor(c)+6 if c.alias==2 else CHILD)if c.child else 0
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
 for base,n in((OWNER,160),(CHILD,64),(OTHER,64),(actor(c),812),(KIND,512)):
  m.update({base+i:(i*29+c.seed*37+91)&255 for i in range(n)})
 put(m,OWNER+14,c.timer,2);put(m,OWNER+16,c.slot,1);put(m,OWNER+17,c.state,1);put(m,OWNER+18,c.phaseByte,1);put(m,OWNER+20,child(c));put(m,OWNER+152,bits(12.5))
 for i,v in enumerate((bits(-40000.25),bits(30.5),bits(65530.75))):put(m,actor(c)+20+4*i,v)
 put(m,actor(c)+796,KIND);put(m,KIND+117,c.kind,1);put(m,KIND+407,c.blocked,1);put(m,actor(c)+173,c.water,1);put(m,DELTA,c.delta);put(m,FLAGS,c.flag,1)
 return m
def wave(c):return (0,0x80000000,bits(.5),bits(1.),bits(-1.),bits(.70710677),bits(-.33333334))[c.seed%7]
def provider(m,c,t,a):
 if c.mutation&1:
  put(m,OWNER+16,(c.slot+1)&255,1);put(m,OWNER+17,9,1);put(m,OWNER+18,(read(m,OWNER+18,1)+73)&255,1);put(m,OWNER+20,OTHER)
 if c.mutation&2:
  for i,v in enumerate((bits(41.),bits(-17.5),bits(53.))):put(m,actor(c)+20+4*i,v)
  put(m,OWNER+152,bits(-7.));put(m,KIND+117,4 if c.kind==5 else 5,1);put(m,DELTA,7);put(m,FLAGS,255,1)
 if t==COS:return wave(c)
 if t==CREATE:return CHILD if c.outcome else 0
 return 0xABCD1234
def reference(initial,c):
 m=dict(initial);calls=[];slot=read(m,OWNER+16,1);state=read(m,OWNER+17,1);base=ACTORS+slot*812
 def call(t,args):
  args=tuple(map(u32,args));calls.append((t,args));return provider(m,c,t,args)
 def remove():
  p=read(m,OWNER+20)
  if p:call(REMOVE,(p,));put(m,OWNER+20,0)
 def advance():put(m,OWNER+18,read(m,OWNER+18,1)+(read(m,DELTA)<<1),1)
 def position(height):
  p=read(m,OWNER+20)
  if not p:put(m,OWNER+20,call(CREATE,(0,0,0,2,255,255,255,255,0,0)));return
  offset=bits(85.)if height and read(m,read(m,base+796)+117,1)==5 else 0
  put(m,p+14,int(floating(read(m,base+20))),2)
  w=call(COS,(read(m,OWNER+18,1),))
  y=fp(read(m,base+24),bits(160.),'add')
  if height:y=fp(fp(y,read(m,OWNER+152),'add'),offset,'add')
  y=fp(fp(w,bits(15.),'mul'),y,'add');put(m,read(m,OWNER+20)+16,int(floating(y)),2)
  put(m,read(m,OWNER+20)+18,int(floating(read(m,base+28))),2)
 if state==0:
  ptr=read(m,base+796);kind=read(m,ptr+117,1)if ptr else 0
  allowed=not(kind&128)and kind not in(42,43)and(kind!=66 or not(read(m,FLAGS,1)&4))and kind!=44 and read(m,ptr+407,1)==0 and kind not in(0,31)and read(m,base+173,1)==0
  if allowed:
   put(m,OWNER+17,1,1);put(m,OWNER+14,120,2);call(SOUND,(491,32767,64,0,0))
  else:remove()
 elif state==1:
  timer=s32(s16(read(m,OWNER+14,2))-read(m,DELTA))
  if timer<=0 or read(m,read(m,base+796)+117,1)==0:put(m,OWNER+17,2,1);timer=0
  put(m,OWNER+14,timer,2);advance();position(True)
 elif state==2:
  if read(m,read(m,base+796)+117,1)==0:put(m,OWNER+17,0,1)
  remove()
 elif state==3:
  timer=s32(s16(read(m,OWNER+14,2))-read(m,DELTA))
  if timer<=0:put(m,OWNER+17,2,1);put(m,OWNER+14,0,2)
  else:put(m,OWNER+14,timer,2);advance();position(False)
 return m,calls
class Oracle(Instructions):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=connected,arguments=(OWNER,));self.c=c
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
 syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};out=[('original',struct.unpack('>280I',(r.O/'original-func_1515589C.bin').read_bytes()))]
 for label,name in(('raw','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=r.payload(target_packet.ROOT/target_packet.MANIFEST['object']if label=='generated'and target_packet.installed()else r.O/name,r.FN);out.append((label,tuple(r.bound_blob(b,refs,syms))))
 return out
def corpus():
 for state in range(256):yield Case(state=state,slot=25 if state&1 else 0,phaseByte=(state*73)&255,seed=state,mutation=state&3,phase=(state&1)*8)
 for kind in range(256):
  for flag in(0,4):yield Case(state=0,kind=kind,flag=flag,child=kind&1,mutation=kind&3,seed=kind)
 for phase in range(256):yield Case(state=1+(phase&1)*2,slot=phase%26,phaseByte=phase,seed=phase,mutation=phase&3)
 for state,timer,delta,has,outcome,mutation in itertools.product((1,3),(-32768,-1,0,1,32767),(0,1,120,0x7FFFFFFF,0x80000000,0xFFFFFFFF),(0,1),(0,1),range(4)):
  yield Case(state=state,timer=timer,delta=delta,child=has,outcome=outcome,mutation=mutation,seed=17,slot=25)
 for state,blocked,water in itertools.product((0,1,2,3),(0,1,255),(0,1,255)):yield Case(state=state,blocked=blocked,water=water)
 for state,kind,has in itertools.product((1,2),(0,5),(0,1)):yield Case(state=state,kind=kind,child=has)
def compare(c,images):
 initial=fixture(c);want,calls=reference(initial,c);models=[]
 for label,words in images:
  m=Oracle(words,dict(initial),c).run();assert(m.calls,public(m.memory))==(calls,public(want)),('State',label,c,m.calls,calls,[(hex(p),v,want.get(p))for p,v in public(m.memory).items()if want.get(p)!=v][:6]);models.append(m)
 traces=[[e for e in m.trace if not STACK-4096<=e[1]<STACK+4096]for m in models];assert all(t==traces[0]for t in traces),('Access order',c)
 return models
def callers(images):
 parent=(r.O/'original-func_151670C0.bin').read_bytes();start,end=0x15167168,0x15167178;body=struct.unpack('>4I',parent[start-0x151670C0:end-0x151670C0]);count=0
 for c in(Case(state=0),Case(state=1,mutation=3),Case(state=2),Case(state=3,child=0,outcome=0),Case(state=255)):
  initial=fixture(c);slot=0xB0000;put(initial,slot,0);want,calls=reference(initial,c);put(want,slot,read(initial,OWNER+8))
  for label,words in images:
   code={ENTRY+4*i:w for i,w in enumerate(words)};code[end]=0;m=Oracle(body,dict(initial),c,entry=start,connected=code);m.r[16]=OWNER;m.r[17]=slot;m.r[25]=ENTRY;m.code=WindowCode(m.code,m);m.code.ends=(end,)
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Missing dispatcher boundary')
   assert(m.calls,public(m.memory))==([(ENTRY,(OWNER,))]+calls,public(want)),('Caller',label,c)
  count+=1
 return count
def main():
 target_packet.prepare()
 images=streams();seen={label:set()for label,_ in images};n=0
 for c in corpus():
  models=compare(c,images)
  for(label,_),m in zip(images,models):seen[label].update(m.visits)
  n+=1
 for alias in(1,2):compare(Case(alias=alias,mutation=3),images)
 coverage={k:len(v)for k,v in seen.items()};q=dict(function=r.FN,cases=n,executions=n*4,coverage=coverage,all256_states_kinds_and_phases=True,wrapped_full32_delta_boundaries=True,all_four_helper_mutation_masks=True,ordered_public_access_traces_equal=True,all_public_bytes_and_calls_equal=True,original_dispatcher_windows=1,caller_cases=callers(images),caller_executions=20,guest_alias_cases=2,source_installed=target_packet.installed(),matching_credit=0)
 assert coverage=={'original':279,'raw':277,'generic':279,'generated':279},coverage
 for label,words in images:
  missing=set(ENTRY+4*i for i in range(len(words)))-seen[label]
  assert missing=={0x15155C18 if label!='raw'else ENTRY+221*4},(label,missing)
  i=(next(iter(missing))-ENTRY)//4
  assert words[i]==0xA602000E and words[i-2]>>26==4 and words[i-1]==0xA600000E
 q['unreachable_redundant_timer_store_per_stream']=1
 (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
