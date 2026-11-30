from tools.experiments import game_scene_start_151e30c4_packet as target_packet
"""Independent live-global/call protocol with literal private-state cut checks."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_scene_start_151e30c4_compile as m
from tools.tests.game_payload_effect_factory_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
O=m.O;R=m.R;ENTRY=0x151E30C4;u32=lambda v:v&0xffffffff;signed=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
WIDTHS=dict(D_8008FDB4=1,D_8008FDAC=2,D_8008FF00=1,D_8008FF04=1,D_800BE9F4=4,D_800BE3E4=4,D_800DD2C0=1,D_800E0BD1=1,D_8008FD70=1,D_800D23A8=1,D_8008FDBC=2,D_8008FDA8=1,D_800E0B94=1,D_800E0B99=1,D_8008FD8C=1,D_8008FD90=1,D_8008FD94=4,D_800BE618=1,D_80087260=1,D_800E9D00=4,D_80087270=1,D_800D18A8=1,D_800E0BB1=1,D_800D2E40=1)
S={n:int(n[2:],16)for n in WIDTHS};LOAD=0x1509CF28;QUERY=0x1509D08C;FREE=0x1509D054;RESET=0x15017790;ACTIVATE=0x1509CC94;READY=0x1509CDDC;SCENE=0x1509CA30;EVENT=0x15085710;CHANNEL=0x1509CA50;CHECK=0x151E7EF8;DISPATCH=0x1501C730
COUNTS={LOAD:2,QUERY:4,FREE:0,RESET:0,ACTIVATE:1,READY:1,SCENE:1,EVENT:3,CHANNEL:1,CHECK:0,DISPATCH:5}
@dataclass(frozen=True)
class Case:
 mode:int=0
 saved:int=191
 selector:int=0x80
 index:int=255
 resource:int=7
 parameter:int=0x87654321
 scene:int=0xffef
 channel:int=0xfab
 override:int=0xd3
 flags:int=0x200
 mutation:int=0
 private:int=0
 connected:int=0
 phase:int=0
 seed:int=0
def public(mem,c):return{p:v for p,v in mem.items()if not STACK+c.phase-2048<=p<STACK+c.phase+512}
def fixture(c,endian='big'):
 mem={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
 for n,z in WIDTHS.items():
  for i in range(-4,z+4):mem[S[n]+i]=(i*29+c.seed*11+90)&255
 def store(n,v):
  for i,b in enumerate((v&((1<<(8*WIDTHS[n]))-1)).to_bytes(WIDTHS[n],endian)):mem[S[n]+i]=b
 for n,v in dict(D_8008FDB4=c.mode,D_8008FDAC=c.saved,D_8008FF00=c.selector,D_8008FF04=c.index,D_800E0BD1=c.override,D_800E9D00=c.flags,D_8008FD94=0x90ab5c66).items():store(n,v)
 if c.connected:
  for i in range(16*20):mem[0x80087430+i]=(i*13+9)&255
  for k in range(16):put(mem,0x80087438+20*k,c.scene,2);put(mem,0x8008743a+20*k,c.channel|0xa000,2)
 return mem
def reference(initial,c,home=None,endian='big'):
 mem=dict(initial);home=STACK+c.phase if home is None else home;sp=home-48;calls=[];number=0;param=sp+0x24;resource=sp+0x28
 def store(p,v,n=4):
  for i,b in enumerate((v&((1<<(8*n))-1)).to_bytes(n,endian)):mem[p+i]=b
 def get(p,n=4):return int.from_bytes(bytes(mem[p+i]for i in range(n)),endian)
 def rd(n):return get(S[n],WIDTHS[n])
 def wr(n,v):store(S[n],v,WIDTHS[n])
 def sb(v):return((v&255)^128)-128
 def call(t,*args):
  nonlocal number
  calls.append((t,tuple(map(u32,args))));number+=1
  if t==LOAD:
   store(args[1],0x12345678)
   if c.mutation&1:wr('D_8008FF00',0x7f);wr('D_8008FF04',0x81)
  elif t==QUERY:
   store(args[2],c.resource);store(args[3],c.parameter)
   if c.mutation&2:wr('D_8008FDB4',2)
  elif t==ACTIVATE and c.private:store(resource,c.resource+1);store(param,0xfedcba98)
  elif t==EVENT:
   if c.private:store(param,0x12345678)
  elif t==CHECK:
   if c.mutation&4:wr('D_800BE9F4',0x87654321)
  if t==SCENE:return c.scene
  if t==CHANNEL:return c.channel&0xfff if c.connected else u32(c.channel+((number&1)if c.mutation&8 else 0))
  return 0xdeadbeef
 store(param,0)
 if rd('D_8008FDB4'):store(resource,((rd('D_8008FDAC')^32768)-32768))
 else:
  call(LOAD,sb(rd('D_8008FF00')),sp+0x2c);call(QUERY,sb(rd('D_8008FF00')),rd('D_8008FF04'),resource,param);call(FREE)
 call(RESET);call(ACTIVATE,get(resource));call(READY,get(resource));wr('D_800BE9F4',call(SCENE,get(resource)))
 call(EVENT,0,9,get(param));wr('D_800BE3E4',get(param));wr('D_800DD2C0',call(CHANNEL,get(resource)))
 if rd('D_8008FDB4')==2:wr('D_800DD2C0',rd('D_800E0BD1'))
 for n,v in [('D_8008FD70',0),('D_800D23A8',0),('D_8008FDBC',0),('D_8008FDA8',255),('D_800E0B94',0),('D_800E0B99',1),('D_8008FD8C',1),('D_8008FD90',1)]:wr(n,v)
 store(S['D_8008FD94'],1,1)
 for n,v in [('D_800BE618',1),('D_80087260',0x33 if rd('D_800E9D00')&0x200 else 3),('D_80087270',0),('D_800D18A8',0),('D_800E0BB1',1)]:wr(n,v)
 call(CHECK);wr('D_800D2E40',1);ch=call(CHANNEL,get(resource));call(DISPATCH,6,rd('D_800BE9F4'),ch,0,1)
 return public(mem,c),calls
class Machine(FactoryOracle):
 def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,home=None):
  self.c=c;self.home=STACK+c.phase if home is None else home;self.ordinal=0;code=dict(connected or{})
  if c.connected:
   rom=(m.R/'conker/conker.us.bin').read_bytes();elf=(m.B/'conker/build/conker.us.elf').read_bytes()
   for va,n in((SCENE,8),(CHANNEL,10)):
    at=va-0x15000000+0x2d4b0;raw=rom[at:at+4*n];off=elf_slot_offset(elf,va,len(raw));assert elf[off:off+len(raw)]==raw;code.update(zip(range(va,va+len(raw),4),struct.unpack('>'+str(n)+'I',raw)))
  super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,arguments=(),s={},connected=code);self.initial=dict(self.memory);self.before_f=self.f[:]
 def record_call(self,t):
  assert t in COUNTS,hex(t);a=tuple(map(u32,self.arguments(COUNTS[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));self.ordinal+=1
 def hook(self,t):
  c=self.c;a=self.calls[-1][1];sp=self.home-48;value=0xdeadbeef
  if t==LOAD:
   self.put(a[1],0x12345678,4)
   if c.mutation&1:self.memory[S['D_8008FF00']]=0x7f;self.memory[S['D_8008FF04']]=0x81
  elif t==QUERY:
   self.put(a[2],u32(c.resource),4);self.put(a[3],u32(c.parameter),4)
   if c.mutation&2:self.memory[S['D_8008FDB4']]=2
  elif t==ACTIVATE and c.private:self.put(sp+0x28,c.resource+1,4);self.put(sp+0x24,0xfedcba98,4)
  elif t==EVENT and c.private:self.put(sp+0x24,0x12345678,4)
  elif t==CHECK and c.mutation&4:self.put(S['D_800BE9F4'],0x87654321,4)
  elif t==SCENE:value=c.scene
  elif t==CHANNEL:value=u32(c.channel+((self.ordinal&1)if c.mutation&8 else 0))
  for i in range(4):self.put(self.r[29]+i*4,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=u32(value)
def state(x):return x.memory,x.r,x.f,x.hi,x.lo,x.calls,x.trace,x.current_pc,x.delay_of,x.condition
def check(words,c):
 x=Machine(words,c).run();want=reference(x.initial,c);assert(public(x.memory,c),x.calls)==want,('scene contract',c,x.calls,want[1]);assert all(x.r[i]==x.before[i]for i in(*range(16,24),28,29,30,31))and x.f[20:]==x.before_f[20:];return x
def streams():
 rows=[list(struct.unpack('>110I',(O/'original-function.bin').read_bytes()))]
 for n in('qualified-owner.o','replay-proposed-generic.o','replay-proposed-generated.o'):rows.append(m.bound_blob(*m.payload(O/n,m.FN),m.symbol_table))
 assert all(w==rows[0]for w in rows);return rows
def cases():
 rows=[Case(mode=mode,saved=saved,selector=v,index=v,resource=saved,parameter=u32(saved*0x10203),flags=flag,mutation=mutation,phase=8*(i%2),seed=i%17)for i,(mode,saved,v,flag,mutation)in enumerate(itertools.product((0,1,2,255),(-32768,-1,0,32767),(0,127,128,255),(0,0x200),range(4)))]
 rows += [Case(mode=mode,private=private,mutation=mutation,phase=phase)for mode,private,mutation,phase in itertools.product((0,1,2),(0,1),(4,8,12),(0,8))]
 rows += [Case(mode=mode,saved=k,resource=k,connected=1,scene=0xffff,channel=0xfef,phase=phase)for mode,k,phase in itertools.product((0,1,2),range(4),(0,8))]
 return rows
def main():
 target_packet.prepare()
 programs=streams();rows=cases();seen=set()
 for c in rows:
  xs=[check(w,c)for w in programs];assert all(state(x)==state(xs[0])for x in xs[1:]);seen.update(xs[0].visits)
 assert set(range(ENTRY,ENTRY+440,4))<=seen
 prefixes=0
 for c in(Case(),Case(mode=1),Case(mode=2,private=1,mutation=12,phase=8)):
  full=Machine(programs[0],c).run()
  for cut in range(full.all_accesses):
   xs=[]
   for w in programs:
    x=Machine(w,c);x.cut=cut
    try:x.run();raise RuntimeError('missing fired cut')
    except AccessBoundary:xs.append(x)
   assert all(state(x)==state(xs[0])for x in xs[1:]);prefixes+=1
 controls=[]
 for label,index in [('wrong-scene-event',41),('missing-parameter-publish',44),('wrong-mode-override',48),('wrong-sentinel',50),('wrong-scene-bit',83),('wrong-transition-command',102)]:
  bad=programs[0][:];bad[index]^=1
  try:check(bad,Case(mode=2,flags=1)if label=='wrong-scene-bit'else Case(mode=2));raise RuntimeError('ineffective '+label)
  except(AssertionError,KeyError,ValueError):pass
  controls.append(label)
 q=dict(cases_per_stream=len(rows),executions=4*len(rows),streams=4,retail_words=110,executed_words=110,fault_prefix_quads=prefixes,live_signed_selection_and_resource_reloads=True,private_out_parameter_mutations_guest_only=True,byte_representation_store_preserves_other_three_bytes=True,actual_two_table_accessors_connected_cases=24,other_providers_bounded_opaque=True,full_saved_register_lifetimes=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
