"""N198 bounded actor-record callback contract; no gameplay or SDK emulation claim."""
from dataclasses import dataclass,replace
import itertools,struct
from tools.experiments import game_actor_record_launch_15071fdc_compile as q
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_record_address_relocator_match import dependent_sections
ENTRY=q.ENTRY;HELPER=0x1505e650;SYMS=q.symbols();U=q.U;S=q.S
PLAYERS=SYMS['D_800CC2D0'];SLOT=SYMS['D_800D154C'];MODE=SYMS['D_800D1580'];TAG=SYMS['D_800C3E78'];CONST=SYMS['D_80099F48']
ACTOR=0x50000;ATTACH=0x60000;ATTACH2=0x61000;CAMERA=0x80000;CAMERA2=0x90000
elf=(q.B/'conker/build/conker.us.elf').read_bytes()
CONST_BITS=next(struct.unpack_from('>I',data,CONST-sh[3])[0]for sh,data in dependent_sections(elf).values()if sh[2]&2 and sh[3]<=CONST<sh[3]+len(data))
@dataclass(frozen=True)
class Case:
 mode:int=0;tag:int=0;selected:int=0;marker:int=1;counter:int=0;aux:int=0;angle:int=0x7fff;f0:int=0x3f800000;f1:int=0x80000000;f2:int=0x40400000;height:int=0x43800000;camera:int=1;mutation:int=0;alias:int=0;seed:int=0;phase:int=0;duplicate:int=0
def actor(c):return ACTOR if not c.alias else PLAYERS+(0 if c.alias==1 else 25)*812
def regions(c):return ((PLAYERS,26*812),(ACTOR,812),(ATTACH,428),(ATTACH2,428),(CAMERA,0x9a0),(CAMERA2,0x9a0),(SLOT,4),(MODE,4),(TAG,1),(CONST,4))
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-256,512)}
 for base,n in regions(c):m.update({base+j:(j*29+c.seed*11+90)&255 for j in range(-4,n+4)})
 put(m,SLOT,actor(c));put(m,MODE,c.mode);put(m,TAG,c.tag,1);put(m,CONST,CONST_BITS)
 for i in range(26):m[PLAYERS+812*i+0x65]=((c.tag+2)&255)
 if c.selected>=0:m[PLAYERS+812*c.selected+0x65]=(c.tag+1)&255
 if c.duplicate and 0<=c.selected<24:m[PLAYERS+812*(c.selected+1)+0x65]=(c.tag+1)&255
 a=actor(c)
 for off,v in ((0x2d8,c.f0),(0x2dc,c.f1),(0x2e0,c.f2),(0x2e8,c.counter)):put(m,a+off,v)
 put(m,a+0x76,c.angle,2);m[a+0x251]=c.aux&255
 m[PLAYERS+0x274]=c.marker&255;put(m,PLAYERS+0x18,c.height)
 put(m,PLAYERS+0x318,(0,CAMERA,CAMERA2)[c.camera]);put(m,PLAYERS+0x31c,ATTACH)
 put(m,CAMERA+0x5f0,(0,0x400,0x80000001,0xffffffff)[c.seed%4]);put(m,CAMERA2+0x5f0,0x81234567)
 return m
def public(m):return {a:b for a,b in m.items()if not STACK-256<=a<STACK+512}
def observe(m):return (read(m,PLAYERS+0x20),read(m,PLAYERS+0x24),read(m,PLAYERS+0x3c),m[PLAYERS+0x81],read(m,PLAYERS+0x1cc),read(m,PLAYERS+0x76,2))
def provider(m,c):
 if c.mutation&1:
  put(m,PLAYERS+0x31c,ATTACH2);put(m,PLAYERS+0x318,CAMERA2 if c.camera else CAMERA)
 if c.mutation&2:
  put(m,SLOT,PLAYERS+25*812);put(m,actor(c)+0x2d8,0xdeadbeef);put(m,PLAYERS+0x20,0xcafebabe)
def reference(initial,c):
 m=dict(initial);calls=[];obs=[];request=0x194;flag=1
 if read(m,MODE)==0:
  player_id=m[TAG]+1;selected=-1
  for i in range(25):
   if m[PLAYERS+812*i+0x65]==player_id:selected=i;break
  if selected+1!=m[PLAYERS+0x274]:return m,calls,obs
  put(m,PLAYERS+0x76,read(m,read(m,SLOT)+0x76,2)+0x8000,2);put(m,PLAYERS+0x1cc,read(m,CONST))
 else:
  a=read(m,SLOT)
  if S(read(m,a+0x2e8))>=113:
   put(m,a+0x2e0,0);request=0x2e5;a=read(m,SLOT)
  else:
   put(m,PLAYERS+0x76,read(m,a+0x76,2),2);a=read(m,SLOT);request=0x32;flag=0
   if m[a+0x251]:put(m,PLAYERS+0x1cc,bits(floating(read(m,PLAYERS+0x18))+800.0));a=read(m,SLOT)
  put(m,a+0x2e4,50)
 for dst,src in ((0x20,0x2d8),(0x24,0x2dc),(0x3c,0x2e0)):put(m,PLAYERS+dst,read(m,read(m,SLOT)+src))
 m[PLAYERS+0x81]=1;calls.append((HELPER,(PLAYERS,request,0x3f800000,0x40000000,0x40c00000,0,0)));obs.append(observe(m));provider(m,c)
 m[read(m,PLAYERS+0x31c)+0x31]=flag
 cam=read(m,PLAYERS+0x318)
 if cam:put(m,cam+0x5f0,read(m,cam+0x5f0)|0x400)
 return m,calls,obs
class Oracle(FactoryOracle):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=(0x5e,0x81234567,0xaabbccdd,0xdeadbeef));self.c=c;self.observations=[];self.visits=set()
 def execute(self,w):self.visits.add(self.current_pc);super().execute(w)
 def record_call(self,t):
  assert t in(ENTRY,HELPER),hex(t)
  args=tuple(map(U,self.arguments(7)))if t==HELPER else(0x5e,)
  self.calls.append((t,args));self.events.append(('CALL',t,args))
  if t==HELPER:self.observations.append(observe(self.memory))
 def hook(self,t):
  assert t==HELPER;provider(self.memory,self.c)
  for i in range(7):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
def streams():
 ss=[('original',struct.unpack('>114I',(q.O/'original-func_15071FDC.bin').read_bytes()))]
 for name in('selected','selected-generic'):
  data,refs=q.payload(q.O/(name+'-owner.o'),q.FN);ss.append((name,tuple(q.bound_blob(data,refs,SYMS))))
 assert ss[0][1]==ss[2][1];return ss
def corpus():
 for tag in range(256):
  for gate in range(2):
   selected=tag%26-1;marker=selected+1 if not gate else(selected+2)%27
   yield Case(tag=tag,selected=selected,marker=marker,mutation=tag%4,alias=tag%3,camera=tag%3,seed=tag%8,phase=(tag&1)*8,duplicate=1)
 for index,marker in itertools.product(range(26),(0,1,25,26,255)):
  yield Case(selected=index,marker=marker,tag=254,alias=index%3)
 for value in range(256):
  yield Case(mode=(1,0xffffffff,0x80000000)[value%3],aux=value,counter=(0,112,113,114,0x7fffffff,0x80000000,0xffffffff)[value%7],angle=(0,1,0x7fff,0x8000,0xffff)[value%5],mutation=value%4,alias=value%3,camera=value%3,seed=value%8,phase=(value&1)*8)
 values=(0,0x80000000,1,0x80000001,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc12345,0x7f812345)
 for i,(f,h)in enumerate(itertools.product(values,values)):
  yield Case(mode=i%2,counter=112 if i%3 else 113,aux=255,f0=f,f1=f^0x80000000,f2=f,height=h,alias=i%3,mutation=i%4,seed=i%8)
def visible(m):return public(m.memory),tuple(m.r[i]for i in(*range(16,24),28,29,30,31)),m.f[20:],m.calls,m.observations
def full(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.current_pc,m.delay_of,m.all_accesses
def main():
 ss=streams();coverage=[set()for _ in ss];count=0
 for c in corpus():
  initial=fixture(c);expected,calls,obs=reference(initial,c);models=[]
  for i,(name,words)in enumerate(ss):
   m=Oracle(words,initial,c);saved=m.r[:];sf=m.f[:];m.run()
   assert public(m.memory)==public(expected)and m.calls==calls and m.observations==obs,(count,c,name,m.calls,calls,m.observations,obs)
   assert all(m.r[j]==saved[j]for j in(*range(16,24),28,29,30,31))and m.f[20:]==sf[20:]
   coverage[i]|={v for v in m.visits if ENTRY<=v<ENTRY+len(words)*4};models.append(m)
  assert all(visible(m)==visible(models[0])for m in models[1:]);assert full(models[0])==full(models[2]);count+=1
  if count%256==0:print('Guest cases',count,flush=True)
 cuts=0
 for c in(Case(),Case(selected=-1,marker=0),Case(selected=-1,marker=1),Case(mode=1,counter=112,aux=1,mutation=3),Case(mode=1,counter=113,alias=1)):
  initial=fixture(c);base=Oracle(ss[0][1],initial,c);base.run()
  for cut in range(base.all_accesses+1):
   models=[]
   for i in(0,2):
    m=Oracle(ss[i][1],initial,c);m.cut=cut
    try:m.run()
    except AccessBoundary:assert m.all_accesses==cut
    else:assert cut==base.all_accesses
    models.append(m);cuts+=1
   assert full(models[0])==full(models[1])
 return q.report('guest-screen',dict(function=q.FN,cases=count,executions=count*3,coverage_words=[len(v)for v in coverage],unvisited_word_indices=[[i for i in range(len(words))if ENTRY+i*4 not in coverage[j]]for j,(_,words)in enumerate(ss)],fault_prefix_executions=cuts,all_public_bytes_arguments_observations_and_saved_state_equal=True,all256_tag_and_aux_byte_patterns=True,all25_scan_slots_and_ignored_26th=True,signed_counter_boundaries=True,mode_zero_missing_selector_matches_zero_marker=True,all7_arguments_and_outgoing_homes_qualified=True,helper_mutates_attachment_camera_actor_slot_and_public_bytes=True,volatile_GPR_FPR_HILO_clobbers=True,original_and_normalized_full_machine_states_equal=True,float_domain='raw IEEE payload copies, signed zeros, finite, subnormal, infinity and NaN addition; no FCSR claim',constant_bits=hex(CONST_BITS),source_installed=False,matching_credit=0))
if __name__=='__main__':main()
