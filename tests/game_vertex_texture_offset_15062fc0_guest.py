"""Actual MIPS vertex updater: ordered bytes, aliases, live ABI and fault cuts."""
from pathlib import Path
from tools.experiments import game_vertex_texture_offset_15062fc0_packet as target_packet
from dataclasses import dataclass
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments import game_vertex_texture_offset_15062fc0_match as objects
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x15062fc0;TABLE=0x800c4020;BANK=0x800be9c0
u32=lambda v:v&0xffffffff
s32=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
s16=lambda v:((v&65535)^32768)-32768
PERIODS=(-0x80000000,-65536,-32769,-1,0,1,32767,65536,0x7fffffff)
OFFSETS=(0,1,32767,32768,65535,65536,0x7fffffff,0x80000000,0xffffffff)
COUNTS=(-1,0,1,2,3,4,5,7,8,9,12,28,124)
@dataclass(frozen=True)
class Case:
 identity:int=0;mesh:int=0;bank:int=0;alias:int=0;present:int=1;previous_null:int=0
 part:int=-1;count:int=4;sp:int=2048;tp:int=2048;ds:int=1;dt:int=1;unused:int=0x12345678
 coord_s:int=0x8000;coord_t:int=0x7fff;phase:int=0;seed:int=0;realm:int=0;metadata_home:int=0
def locations(c):
 actor=(0x30000,0x8001fff0,0xfffea000)[c.realm];pool=(0x40000,0x8003fff0,0xfffff000)[c.realm];part=(0x50000,0x80070000,0xfffdf000)[c.realm];home=STACK+c.phase
 if c.metadata_home:actor=u32(home-0x1c8)
 return actor,pool,part,home
def arguments(c):return tuple(map(u32,(locations(c)[0],c.part,c.unused,c.sp,c.tp,c.count,c.ds,c.dt)))
def fixture(c):
 actor,pool,parts,home=locations(c);m={home+i:(i*17+c.seed*13+0xa5)&255 for i in range(-2048,4096)}
 mesh=(u32(c.unused)>>24)if c.metadata_home else c.mesh;last=max(40,mesh*2+c.bank+1,mesh*2+2);extent=max(812,0x28c+4*last)
 for i in range(-16,extent+16):m[u32(actor+i)]=(i*29+c.seed*11+0x5a)&255
 for i in range(4*256+32):m[TABLE-16+i]=(i*19+0x6d)&255
 for i in range(-16,32):m[u32(parts+i)]=(i*7+0x73)&255
 for i in range(-8,16):m[BANK+i]=(i*23+0x31)&255
 # The valid native overlap modes use whole Vtx strides. Modes8..11 are
 # guest-only byte-address probes, including two-byte and argument-home aliases.
 previous=(80,16,15,17,12,20,8,24)[c.alias&7]*16
 current=16*16
 if c.alias==8:previous=current-2
 if c.alias==9:previous=current+2
 if c.alias==10:current=u32(home-pool-8);previous=80*16
 if c.alias==11:current=16*16;previous=u32(home-pool)
 end=max(100,max(c.count,0)+96)
 for i in range(-16,end*16+16):m[u32(pool+i)]=(i*29+c.seed*11+0x5a)&255
 for i in range(end):put(m,u32(pool+16*i+8),c.coord_s+i*257,2);put(m,u32(pool+16*i+10),c.coord_t+i*131,2)
 for i in range(last):put(m,u32(actor+0x28c+4*i),u32(pool+16*16))
 m[u32(actor+4)]=c.identity&255;m[u32(actor+0x1c8)]=c.mesh&255;m[BANK]=c.bank&255
 put(m,TABLE+4*(c.identity&255),parts)
 for i,v in enumerate((-4,-1,0,7)):put(m,parts+4*i,v)
 here=mesh*2+c.bank;other=mesh*2+(c.bank==0)
 put(m,u32(actor+0x28c+4*here),u32(pool+current)if c.present else 0)
 put(m,u32(actor+0x28c+4*other),0 if c.previous_null else u32(pool+previous))
 for i,v in enumerate(arguments(c)[4:]):put(m,home+16+4*i,v)
 return m
def reference(initial,c):
 m=dict(initial);trace=[];a=arguments(c);actor,pool,parts,home=locations(c)
 def get(p,n):
  p=u32(p);assert all(u32(p+i)in m for i in range(n)),('reference unmapped',hex(p),n,c)
  v=read(m,p,n);trace.append(('R',p,n,v));return v
 def store(p,v,n):p=u32(p);assert all(u32(p+i)in m for i in range(n)),('reference write unmapped',hex(p),n,c);put(m,p,v,n);trace.append(('W',p,n,v&((1<<(8*n))-1)))
 store(home+8,a[2],4);mesh=get(actor+0x1c8,1);bank=get(BANK,1);base=u32(actor+mesh*8+0x28c);current=get(base+bank*4,4);previous=get(base+(bank==0)*4,4)
 if not current:return m,trace,current
 if c.part!=-1:
  identity=get(actor+4,1);table=get(TABLE+4*identity,4);index=s32(get(table+c.part*4,4));current=u32(current+index*16);previous=u32(previous+index*16)
 ds=get(home+24,4);tp=s32(get(home+16,4))
 if ds:
  coordinate=s16(get(current+8,2))
  if coordinate>s32(a[3]):ds=u32(ds-a[3])
  elif coordinate<0:ds=u32(ds+a[3])
 dt=get(home+28,4)
 if dt:
  coordinate=s16(get(current+10,2))
  if coordinate>tp:dt=u32(dt-tp)
  elif coordinate<0:dt=u32(dt+tp)
 count=s32(get(home+20,4))
 for i in range(max(count,0)):
  value=s16(get(previous+i*16+8,2));store(current+i*16+8,u32(value+ds),2)
  value=s16(get(previous+i*16+10,2));store(current+i*16+10,u32(value+dt),2)
 return m,trace,current
class Oracle(FactoryOracle):
 def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,args=None):
  super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s={},connected=connected,arguments=arguments(c)if args is None else args)
  for reg in range(1,32):
   if reg not in(4,5,6,7,29,31):self.r[reg]=u32(0x87654321+reg*0x1020304+c.seed*0x3157)
  self.f[:]=[u32(0x7fc00000+i*0x1234567+c.seed)for i in range(32)];self.fcsr=u32(0x1000000+c.seed);self.condition=bool(c.seed&1);self.hi=0x87654321;self.lo=0x12345678;self.before=self.r[:];self.before_f=self.f[:];self.saved_f=self.f[20:];self.before_control=(self.fcsr,self.condition,self.hi,self.lo)
 def get(self,p,n):
  if getattr(self,'own_instruction',False):assert all(u32(p+i)in self.memory for i in range(n)),('guest unmapped',hex(p),n,self.case)
  return super().get(p,n)
 def put(self,p,v,n):
  if getattr(self,'own_instruction',False):assert all(u32(p+i)in self.memory for i in range(n)),('guest write unmapped',hex(p),n,self.case)
  return super().put(p,v,n)
 def record_call(self,target):raise AssertionError(('Unexpected helper',hex(target)))
def programs():
 rows=[]
 for name,p in [('retail',O/'original-target.o'),('raw',O/'selected-owner.o'),('generic',O/'qualified-owner/selected-generic.o'),('generated',O/'qualified-owner/selected-generated.o')]:
  blob,refs=payload(p,'func_15062FC0');w=bound_blob(blob,refs,objects.symbols(refs));assert len(w)==106;rows.append((name,w))
 assert rows[0][1]==rows[2][1]==rows[3][1]and struct.pack('>106I',*rows[0][1])==(O/'original-target.bin').read_bytes();return rows
def corpus():
 rows=[Case(identity=v,mesh=v%20,bank=b,alias=v%8,part=v%5-1,count=COUNTS[v%13],sp=PERIODS[v%9],tp=PERIODS[(v+3)%9],ds=OFFSETS[v%9],dt=OFFSETS[(v+5)%9],unused=u32(v*0x9e3779b9),coord_s=v*257,coord_t=(v^0xa5)*257,phase=phase,seed=v&3)for v,b,phase in itertools.product(range(256),range(2),(0,8))]
 rows +=[Case(identity=v,mesh=v if kind else 2,bank=v&1 if kind else v,alias=v%8,part=v%5-1,count=5,sp=1,tp=-1,ds=0x80000000,dt=0xffffffff,phase=8,seed=v&3)for v,kind in itertools.product(range(256),range(2))]
 rows +=[Case(identity=alias*17,mesh=2,bank=b,alias=alias,part=-1 if alias>=8 else alias%5-1,count=count,sp=PERIODS[(alias+realm)%9],tp=PERIODS[(alias+realm+4)%9],ds=OFFSETS[(alias+realm)%9],dt=OFFSETS[(alias+realm+5)%9],coord_s=0x8000,coord_t=0xffff,phase=8*(realm&1),seed=alias&3,realm=realm)for alias,count,b,realm in itertools.product(range(12),COUNTS,range(2),range(3))]
 rows +=[Case(identity=231,bank=b,previous_null=1,present=present,count=count,ds=0x80000000,dt=0xffffffff)for b,present,count in itertools.product(range(2),range(2),(-1,0))]
 rows +=[Case(identity=v,mesh=0,bank=v&1,alias=v%8,part=-1,count=5,unused=(v<<24)|0x10203,metadata_home=1,seed=v&3)for v in range(256)]
 rows +=[Case(identity=p*17,mesh=2,bank=b,alias=8 if coordinate&1 else 0,part=-1,count=4,sp=period,tp=PERIODS[(p+4)%9],ds=offset,dt=OFFSETS[(p+5)%9],coord_s=coordinate,coord_t=coordinate^0xa5a5)for(p,period),coordinate,offset,b in itertools.product(enumerate(PERIODS),(0,1,0x7fff,0x8000,0xffff),(0,1,0x80000000,0xffffffff),range(2))]
 return rows
def state(m):return m.memory,m.r,m.f,m.fcsr,m.condition,m.hi,m.lo,m.current_pc,m.delay_of,m.trace,m.events,m.calls
def main():
 target_packet.prepare()
 progs=programs();rows=corpus();seen={name:set()for name,_ in progs};raw_different=set()
 for i,c in enumerate(rows):
  initial=fixture(c);want,trace,value=reference(initial,c);models=[]
  for name,w in progs:
   m=Oracle(w,c,initial);m.run();assert m.memory==want and m.trace==trace and m.r[2]==value,(i,c,name,'public/trace/V0')
   assert all(m.r[r]==m.before[r]for r in(*range(16,24),26,27,28,29,30,31))and m.f==m.before_f and(m.fcsr,m.condition,m.hi,m.lo)==m.before_control,(i,name,'ABI')
   seen[name].update(m.visits);models.append(m)
  assert all(state(m)==state(models[0])for m in models[2:]),(i,c,'normalized complete state')
  raw_different.update(r for r in range(32)if models[1].r[r]!=models[0].r[r])
  if i%256==0:print(json.dumps(dict(guest_cases=i+1,total=len(rows))),flush=True)
 cuts=0
 for c in(Case(present=0),Case(count=0),Case(count=1,alias=8),Case(count=4,part=1),Case(count=5,metadata_home=1,unused=0x01020304)):
  full=Oracle(progs[0][1],c);full.run()
  for cut in range(full.all_accesses):
   models=[]
   for name,w in(progs[0],progs[2],progs[3]):
    m=Oracle(w,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError(('Missing access cut',cut))
    models.append(m)
   assert all(state(m)==state(models[0])for m in models[1:]),(c,cut);cuts+=1
 original=progs[0][1];controls=[]
 changes=[('wrong-mesh-stride',[(4,original[4]^(1<<6))],Case(mesh=2,count=4)),('wrong-other-bank',[(9,original[9]^1)],Case(count=4)),('unsigned-current-S',[(32,original[32]|0x10000000)],Case(count=1,sp=1,coord_s=0x8000)),('skip-argument-home',[(0,0)],Case(count=1,metadata_home=1,unused=0x01020304)),('read-T-before-writing-aliased-S',[(66,original[67]),(67,original[66])],Case(count=1,alias=8))]
 for name,patch,c in changes:
  words=list(original)
  for index,value in patch:assert value!=words[index];words[index]=value
  m=Oracle(words,c);m.run();expected,trace,value=reference(fixture(c),c);assert m.memory!=expected or m.r[2]!=value,name;controls.append(name)
 executed={name:sum(ENTRY+4*i in visited for i in range(106))for name,visited in seen.items()};assert set(executed.values())=={106},executed
 q=dict(cases_per_stream=len(rows),streams=4,guest_runs=len(rows)*4,executed_words=executed,normalized_fault_triples=cuts,all256_identity_mesh_and_bank_bytes=True,whole_Vtx_and_two_byte_overlaps=True,metadata_and_argument_home_aliases_guest_only=True,negative_zero_and_unroll_boundary_counts=True,high_bit_pointer_domains=3,independent_complete_memory_ordered_trace_and_machine_V0_equal=True,all_normalized_complete_states_equal=True,raw_dead_scratch_registers_may_differ=sorted(raw_different),raw_literal_full_register_fault_parity_claimed=False,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
