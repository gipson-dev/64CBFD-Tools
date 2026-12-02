"""Independent byte model, mutating providers, original caller and fault streams."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_actor_matrix_history_draw_151895f4_compile as r
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests import test_game_actor_burst_consumer_match as faults
ENTRY=0x151895f4;CALLER=0x15188d00
H1,H2,H3,H4=0x150849cc,0x1503da9c,0x1502db20,0x1502c974
PAGE,ACTORS,MATRIX,ALPHA=0x800be9c0,0x800cc2d0,0x800df7c0,0x800df7c4
DRAW,OTHER,CURSOR,BUFFER0,BUFFER1,MARK=0x30000,0x30100,0x50000,0x60000,0x90000,0x70000
TABLE,HEAD,MATRIX_IDENTITY=0x8008d590,0x800df7c8,0x80089470
u32=lambda x:x&0xffffffff
s32=lambda x:((x&0xffffffff)^0x80000000)-0x80000000
half=lambda x:((x&65535)^32768)-32768
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
@dataclass(frozen=True)
class Case:
 count:int=3;stride:int=2;step:int=16;page:int=1;matrices:int=2;offset:int=812;view:int=0x8001;mode:int=0;seed:int=0;phase:int=0;alias:int=0;lazy:int=0
def draw_address(c):return ACTORS+0x80 if c.alias==1 else MATRIX-8 if c.alias==2 else DRAW
def actor(c):return u32(ACTORS+c.offset)
def fixture(c):
 home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
 for base,n in((DRAW,32),(OTHER,32),(CURSOR,48),(MARK,16),(TABLE,16),(HEAD,8)):
  m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
 points={actor(c),ACTORS,ACTORS+24*812}
 for p in points:m.update({u32(p+i):(i*29+c.seed*11+90)&255 for i in range(256)})
 p=draw_address(c);m.update({p+i:(i*29+c.seed*11+90)&255 for i in range(24)})
 for p in(p,OTHER):
  for off,value in((0,0),(1,c.stride),(2,c.count),(3,c.step)):put(m,p+off,value,1)
  for off,value in((4,0x12345678),(8,BUFFER0),(12,0),(16,actor(c)),(20,0x89abcdef)):put(m,p+off,value)
 for p,v in((MATRIX,BUFFER0),(ALPHA,0x5a),(PAGE,c.page),(HEAD,draw_address(c)),(HEAD+4,0)):
  put(m,p,v,1 if p in(ALPHA,PAGE)else 4)
 for i in range(4):put(m,MARK+4*i,0)
 for i,v in enumerate((ENTRY,0x151897a4,0,0)):put(m,TABLE+4*i,v)
 if c.lazy:
  if not c.count:
   for i in range(24):
    if i!=2:m.pop(draw_address(c)+i,None)
  elif s32(c.offset)//812>=25:
   for j in range(4):m.pop(u32(actor(c)+0x94+j),None)
 return m
def observation(m,c,t):
 p=draw_address(c);a=read(m,p+16);flag=read(m,a+0x94)if all(u32(a+0x94+j)in m for j in range(4))else None
 return(t,read(m,MATRIX),read(m,ALPHA,1),a,flag)
def effect(m,c,t,args,ordinal,escaped):
 p=draw_address(c);put(m,MARK,ordinal);put(m,MARK+4,u32(read(m,MARK+4)*33+t));put(m,MARK+8,t);put(m,MARK+12,c.mode)
 channel=u32(0xa5000000+c.seed*17+ordinal)
 if t==H1:escaped=args[1];put(m,escaped,channel)
 elif escaped is not None:put(m,escaped,channel)
 if c.mode&1:
  for off,mask_ in((1,0x81),(2,1),(3,0x80)):put(m,p+off,read(m,p+off,1)^mask_,1)
 if c.mode&2:put(m,p+16,ACTORS+(24*812 if ordinal&1 else 0))
 if c.mode&4:
  put(m,PAGE,(c.page+ordinal)&255,1);put(m,p+20,0x13570000+ordinal);put(m,p+8,BUFFER1 if ordinal&1 else BUFFER0)
 if c.mode&8:
  a=read(m,p+16)
  if all(u32(a+0x94+j)in m for j in range(4)):put(m,a+0x94,0xb9000000+ordinal)
  put(m,MATRIX,0x81230000+ordinal*64);put(m,ALPHA,(ordinal*13)&255,1)
  if t==H4:put(m,p+2,0 if ordinal&1 else 3,1)
 answer=u32(0x12345600+c.seed)if t==H1 else u32(c.matrices)if t==H3 else u32(args[0]+8)if t==H4 else 0x87654321
 return answer,escaped
def reference(initial,c,home=None,cursor=CURSOR):
 m=dict(initial);p=draw_address(c);home=STACK+c.phase if home is None else home;calls=[];observations=[];escaped=None
 def call(t,args):
  nonlocal escaped
  args=tuple(map(u32,args));calls.append((t,args));observations.append(observation(m,c,t));answer,escaped=effect(m,c,t,args,len(calls),escaped);return answer
 if not read(m,p+2,1):return m,calls,observations,cursor
 identity=call(H1,(read(m,p+16),home-44));call(H2,(read(m,p+16),identity,read(m,home-44),1))
 a=read(m,p+16);stride=read(m,p+1,1);step=read(m,p+3,1);matrices=call(H3,(read(m,a+4,1),))
 page=read(m,PAGE,1);a=read(m,p+16);count=read(m,p+2,1);delta=s32(u32(a-ACTORS));index=(abs(delta)//812)*(-1 if delta<0 else 1);current=u32(page*matrices*stride)
 if index<0 or index>=25:return m,calls,observations,cursor
 saved=read(m,a+0x94);put(m,a+0x94,read(m,p+20));opacity=step*96
 for _ in range(count):
  put(m,MATRIX,u32(read(m,p+8)+u32(current<<6)));put(m,ALPHA,opacity>>8,1)
  cursor=call(H4,(cursor,index,u32(half(c.view)),4,1));opacity=u32(opacity+step*32);current=u32(current+matrices)
 put(m,read(m,p+16)+0x94,saved);return m,calls,observations,cursor
class Oracle(Instructions):
 def __init__(self,words,m,c,entry=ENTRY,connected=None,arguments=None):
  FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=connected,arguments=(CURSOR,draw_address(c),u32(c.view))if arguments is None else arguments);self.c=c;self.provider_count=0;self.visits=set();self.escaped=None;self.snapshots=[]
 def execute(self,w):self.visits.add(self.current_pc);super().execute(w)
 def get(self,p,n):
  if getattr(self,'recording',False)and self.own_instruction:assert all(u32(p+i)in self.memory for i in range(n)),('Unmapped read',hex(p),n)
  return super().get(p,n)
 def record_call(self,t):
  assert t in(ENTRY,H1,H2,H3,H4),hex(t);n={ENTRY:3,H1:2,H2:4,H3:1,H4:5}[t];args=tuple(map(u32,self.arguments(n)));self.calls.append((t,args));self.events.append(('CALL',t,args))
  if t!=ENTRY:self.snapshots.append(observation(self.memory,self.c,t));self.provider_count+=1
 def hook(self,t):
  assert t in(H1,H2,H3,H4);answer,self.escaped=effect(self.memory,self.c,t,self.calls[-1][1],self.provider_count,self.escaped)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=answer
def streams():
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};out=[('original',struct.unpack('>108I',(r.O/('original-'+r.FN+'.bin')).read_bytes()))]
 for label,n in(('raw','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=r.payload(r.O/n,r.FN);out.append((label,tuple(r.bound_blob(b,refs,syms))))
 return out
def corpus():
 for count,stride,step,page,matrices,mode,offset in itertools.product((0,1,3),(0,2),(0,255),(0,1),(0,2,0xffffffff),(0,3,12,15),(0,24*812,25*812)):
  yield Case(count=count,stride=stride,step=step,page=page,matrices=matrices,mode=mode,offset=offset,seed=(count+stride+mode)&255)
 for value in range(256):
  for field in('count','stride','step','page'):yield replace(Case(),**{field:value},seed=value)
 for view,offset in itertools.product((0,1,0x7fff,0x8000,0xffff,0x12348001),(s32(0x80000000),-816,-812,-808,-4,0,4,808,812,24*812+808,25*812,26*812)):
  yield Case(view=view,offset=offset,count=1)
 for phase,alias,mode in itertools.product((0,8),(1,2),(0,3,15)):yield Case(phase=phase,alias=alias,mode=mode)
 for count,offset in((0,812),(3,25*812)):yield Case(count=count,offset=offset,lazy=1)
def visible(m):return(public(m.memory),tuple(m.r[i]for i in(*range(16,24),28,29,30,31)),m.f[20:],m.r[2],m.calls,m.snapshots,tuple(x for x in m.trace if x[0]=='W'and not STACK-4096<=x[1]<STACK+4096))
def full(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.snapshots,m.current_pc,m.delay_of,m.all_accesses)
def connected_caller(ss):
 blob=(r.O/'original-caller-excerpt.s').read_text();rows=__import__('re').findall(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]{8})\s+\*/',blob);caller=tuple(int(x,16)for x in rows);assert len(caller)==82;executions=0
 for count,mode,view,phase in itertools.product((0,1,3),(0,3,15),(0x7fff,0x8001),(0,8)):
  c=Case(count=count,mode=mode,view=view,phase=phase);initial=fixture(c);initial_cursor=CURSOR+48;expected,calls,obs,answer=reference(initial,c,STACK+phase-40,initial_cursor)
  values=(0xda380003,MATRIX_IDENTITY,0xd9ffffff,0x00200004,0xd9eeffff,0,0xe7000000,0,0xe2001e01,0,0xec000000,255)
  for i,value in enumerate(values):put(expected,CURSOR+4*i,value)
  models=[]
  for _,body in ss:
   connected=dict(zip(range(ENTRY,ENTRY+432,4),body));m=Oracle(caller,initial,c,entry=CALLER,connected=connected,arguments=(CURSOR,0,u32(view)));before=m.r[:];m.run()
   assert m.r[2]==answer and public(m.memory)==public(expected)and m.calls==[(ENTRY,(initial_cursor,draw_address(c),u32(half(view))))]+calls and m.snapshots==obs,(count,mode,view,'caller')
   assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30,31));models.append(m);executions+=1
  assert all(visible(m)==visible(models[0])for m in models[1:]);assert full(models[0])==full(models[2])==full(models[3])
 return executions
def main():
 ss=streams();coverage=[set()for _ in ss];cases=executions=0
 for c in corpus():
  initial=fixture(c);expected,calls,obs,answer=reference(initial,c);models=[]
  for j,(label,words)in enumerate(ss):
   m=Oracle(words,initial,c);before=m.r[:];bf=m.f[:];m.run();assert public(m.memory)==public(expected),(cases,label,'public');assert m.calls==calls,(cases,label,'calls');assert m.snapshots==obs,(cases,label,'provider observation');assert m.r[2]==answer,(cases,label,'return')
   assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==bf[20:];models.append(m);coverage[j]|={p for p in m.visits if ENTRY<=p<ENTRY+432};executions+=1
  assert all(visible(m)==visible(models[0])for m in models[1:]),(cases,'ordinary ABI');assert full(models[0])==full(models[2])==full(models[3]);cases+=1
 connected=connected_caller(ss);fault_executions=0
 for c in(Case(count=0),Case(count=1,mode=15),Case(count=1,offset=25*812)):
  initial=fixture(c);normal=Oracle(ss[0][1],initial,c);normal.run()
  for cut in range(normal.all_accesses):
   models=[]
   for j in(0,2,3):
    m=Oracle(ss[j][1],initial,c);m.cut=cut
    try:m.run()
    except faults.AccessBoundary:pass
    else:raise AssertionError(('Unfired access boundary',cut))
    models.append(m);fault_executions+=1
   assert full(models[0])==full(models[1])==full(models[2])
 assert [len(v)for v in coverage]==[107,108,107,107]
 q=dict(function=r.FN,cases=cases,executions=executions,coverage_words=[len(v)for v in coverage],original_unreachable_word=58,all_public_bytes_ordered_writes_calls_provider_observations_and_return_equal=True,raw_compared_under_ordinary_three_argument_Gfx_pointer_ABI=True,all_saved_GPRs_FPRs_and_SP_restored=True,connected_complete_original_caller_executions=connected,padded_original_fault_prefix_executions=fault_executions,source_installed=False,matching_credit=0,scope='Raw ordinary-memory equivalence permits reordered reads and private homes; original and both padded streams agree in full literal machine state. Guest-only overlapping storage and wrapping pointer arithmetic are separate from valid native C object qualification.')
 (r.O/'semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
