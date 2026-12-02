"""Independent quad byte model, opaque mutating providers and caller windows.

Flat geometry cases use finite signed-32 conversion results. Projected cases
also preserve arbitrary floating payloads. This is not an FCSR/hardware model.
"""
from dataclasses import dataclass,replace
import itertools,json,math,re,struct
from tools.experiments import game_animated_quad_placement_15171d4c_compile as r
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_point_transform_match import put,read
from tools.tests import test_game_actor_burst_consumer_match as faults
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ENTRY,ALLOC,GROUND,FREE=0x15171d4c,0x15171ca0,0x15172b20,0x1516972c
TABLE,RECORD,ASSETS,MARK=0x8008ca4c,0x30000,0x90000,0x70000
u32=lambda x:x&0xffffffff
s32=lambda x:((x&0xffffffff)^0x80000000)-0x80000000
half=lambda x:((x&65535)^32768)-32768
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
@dataclass(frozen=True)
class Case:
 x:int=0x41260000;y:int=0xc02c0000;z:int=0x41a40000
 lifetime:int=0xabcd8001;color:int=0x1234b5ad;image:int=0xabcd0020
 angle:int=0x43b38000;radius:int=0xffffffff;scale:int=25;flags:int=2
 step:int=256;alternate:int=0;slot:int=0xabcd00ff;context:int=0x87654321
 allocated:int=1;ground:int=1;record_index:int=33;width:int=513;height:int=1025
 mode:int=0;seed:int=0;phase:int=0;alias:int=0;lazy:int=0

def args(c):return tuple(map(u32,(c.x,c.y,c.z,c.lifetime,c.color,c.image,c.angle,c.radius,c.scale,c.flags,c.step,c.alternate,c.slot,c.context)))
def asset(c,i):return RECORD+{1:0x24,2:0x22,3:0x12}[c.alias]if c.alias and i==(c.image&255)else ASSETS+16*i
def fixture(c):
 home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
 for p,n in((RECORD,96),(ASSETS,4096),(TABLE,1024),(MARK,16)):
  m.update({p+i:(i*29+c.seed*11+90)&255 for i in range(n)})
 for i in range(256):
  put(m,TABLE+4*i,asset(c,i));put(m,ASSETS+16*i+6,c.width+i*31,2);put(m,ASSETS+16*i+8,c.height+i*67,2)
 put(m,RECORD+0x58,17,1)
 for i in range(4):put(m,MARK+4*i,0)
 for i,v in enumerate(args(c)[4:],4):put(m,home+4*i,v)
 if c.lazy:
  assert not c.allocated
  for p,n in((RECORD,96),(ASSETS,4096),(TABLE,1024)):
   for i in range(n):m.pop(p+i)
 return m

def snapshot(m,c,t):return(t,data(m,RECORD,96)if not c.lazy else None,data(m,MARK,16))
def effect(m,c,t,ordinal):
 put(m,MARK,ordinal);put(m,MARK+4,u32(read(m,MARK+4)*33+t));put(m,MARK+8,t);put(m,MARK+12,c.mode)
 if t==ALLOC:
  if c.allocated:
   put(m,RECORD+0x58,c.record_index,1)
   if c.mode&1:
    for i in range(256):put(m,ASSETS+16*i+6,c.width^i^0xffff,2);put(m,ASSETS+16*i+8,c.height+i*3,2)
   if c.mode&2:
    for off in(0x18,0x28,0x2a,0x38,0x48):put(m,RECORD+off,c.seed*97+off,2)
  return RECORD if c.allocated else 0
 if t==GROUND:
  if c.mode&4:
   for i in range(64):m[RECORD+16+i]^=(i*11+37)&255
   put(m,RECORD+0x58,c.record_index^0xff,1)
  return u32(c.ground)
 assert t==FREE
 if c.mode&8:put(m,RECORD+0x50,0xfffd,2)
 return 0x87654321

def trunc(v):
 value=floating(v);assert math.isfinite(value)and -2147483648<=math.trunc(value)<=2147483647
 return math.trunc(value)
def reference(initial,c):
 m=dict(initial);calls=[];observations=[]
 def call(t,a):
  a=tuple(map(u32,a));calls.append((t,a));observations.append(snapshot(m,c,t));return effect(m,c,t,len(calls))
 rec=call(ALLOC,(half(c.lifetime),c.color&65535,c.image&255,c.flags,c.step,c.alternate,c.slot&255,c.context))
 if not rec:return m,calls,observations
 if not(c.flags&2):
  width=read(m,read(m,TABLE+4*read(m,RECORD+0x58,1))+6,2)
  if not call(GROUND,(RECORD+16,c.x,c.y,c.z,c.angle,c.radius,c.scale,width)):call(FREE,(RECORD,))
 else:
  extent=floating(bits(float(s32(c.scale))));x,y,z=map(floating,(c.x,c.y,c.z))
  yy=trunc(c.y);xl=trunc(bits(x-extent));xr=trunc(bits(extent+x));zn=trunc(bits(z-extent));zf=trunc(bits(extent+z))
  for v in(3,2,1,0):put(m,RECORD+16+16*v+2,yy,2)
  for v in(3,0):put(m,RECORD+16+16*v,xl,2)
  put(m,RECORD+0x48,0x2000,2)
  for v in(2,1):put(m,RECORD+16+16*v,xr,2)
  put(m,RECORD+0x18,read(m,RECORD+0x48,2),2)
  for v in(1,0):put(m,RECORD+16+16*v+4,zn,2)
  for v in(3,2):put(m,RECORD+16+16*v+4,zf,2)
  width=read(m,read(m,TABLE+4*(c.image&255))+6,2)
  put(m,RECORD+0x2a,0x2000,2)
  for off in(0x38,0x28):put(m,RECORD+off,(width+256)<<5,2)
  put(m,RECORD+0x1a,read(m,RECORD+0x2a,2),2)
  height=read(m,read(m,TABLE+4*(c.image&255))+8,2)
  for off in(0x4a,0x3a):put(m,RECORD+off,(height+256)<<5,2)
 return m,calls,observations

class Oracle(Instructions):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=connected,arguments=(0xdead0104,0xdead0105,c.z,c.lifetime));self.c=c;self.provider_count=0;self.visits=set();self.snapshots=[];self.f[12]=c.x;self.f[14]=c.y
 def execute(self,w):
  self.visits.add(self.current_pc)
  if w>>26==17 and w>>21&31==16 and w&63==13:self.f[w>>6&31]=u32(trunc(self.f[w>>11&31]));return
  super().execute(w)
 def record_call(self,t):
  assert t in(ENTRY,ALLOC,GROUND,FREE),hex(t)
  a=(self.f[12],self.f[14],self.r[6],self.r[7],*[self.get(self.r[29]+4*i,4)for i in range(4,14)])if t==ENTRY else self.arguments(1 if t==FREE else 8)
  a=tuple(map(u32,a));self.calls.append((t,a));self.events.append(('CALL',t,a))
  if t!=ENTRY:self.snapshots.append(snapshot(self.memory,self.c,t));self.provider_count+=1
 def hook(self,t):
  answer=effect(self.memory,self.c,t,self.provider_count)
  for i in range(1 if t==FREE else 8):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=answer

def streams():
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};out=[('original',struct.unpack('>110I',(r.O/('original-'+r.FN+'.bin')).read_bytes()))]
 for label,n in(('raw','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=r.payload(r.O/n,r.FN);out.append((label,tuple(r.bound_blob(b,refs,syms))))
 return out
def corpus():
 for allocated,flags,ground,mode,phase in itertools.product((0,1),(0,1,2,3,0x80000002),(0,1,0xffffffff),(0,3,12,15),(0,8)):
  yield Case(allocated=allocated,flags=flags,ground=ground,mode=mode,phase=phase,seed=mode+flags&255)
 for i in range(256):
  for field in('image','slot','record_index'):
   yield replace(Case(),**{field:0xabcd0000+i if field!='record_index'else i},seed=i)
 for field in('lifetime','color','scale','radius','step','alternate','context','flags'):
  for v in(0,1,0x7fff,0x8000,0xffff,0x7fffffff,0x80000000,0xffffffff):
   # Extreme scales are valid on the projected path, which passes them unchanged.
   yield replace(Case(flags=0 if field=='scale'else 2),**{field:v},seed=v&255)
 for x,y,z,scale in itertools.product((0,0x80000000,0xc7000080,0x46ffff80),(0,0x80000000,0x3fffffff,0xc0200000),(0x3e800000,0xc1a00000),(-257,0,1,32768)):
  yield Case(x=x,y=y,z=z,scale=scale)
 for alias,mode,width in itertools.product((1,2,3),(0,2,15),(0,255,65535)):yield Case(alias=alias,mode=mode,width=width)
 for v in(1,0x80000001,0x7f7fffff,0x7f800000,0xff800000,0x7fc12345):yield Case(flags=0,x=v,y=v,z=v,angle=v)
 yield Case(allocated=0,lazy=1)

def visible(m):return(public(m.memory),tuple(m.r[i]for i in(*range(16,24),28,29,30,31)),m.f[20:],m.calls,m.snapshots)
def full(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.snapshots,m.current_pc,m.delay_of,m.all_accesses)
def caller_windows(ss):
 pre=json.loads((r.O/'preliminary.json').read_text());executions=0
 for caller in pre['callers']:
  text=(r.O/('original-caller-'+caller['function']+'.s')).read_text();rows={int(a,16):int(w,16)for a,w in re.findall(r'/\*\s+[0-9A-F]+\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',text)}
  for at in map(lambda v:int(v,0),caller['call_addresses']):
   words=(rows[at],rows[at+4]);assert words[0]==0x0d45c753
   for flags,allocated,ground,mode in itertools.product((0,2),(0,1),(0,1),(0,15)):
    c=Case(flags=flags,allocated=allocated,ground=ground,mode=mode,x=bits(-13.0));initial=fixture(c);expected,calls,obs=reference(initial,c);models=[]
    for _,body in ss:
     m=Oracle(words,initial,c,entry=at,connected=dict(zip(range(ENTRY,ENTRY+len(body)*4,4),body)))
     if at==0x150e4690:m.f[18]=c.angle
     elif at==0x150e473c:m.f[6]=c.angle
     elif at==0x1516a630:m.r[10]=c.context
     else:assert at==0x151b9b4c;m.f[10]=u32(-13)
     m.code[at+8]=0;m.code=WindowCode(m.code,m);m.code.ends=(at+8,);before=m.r[:];bf=m.f[:]
     try:m.run()
     except WindowBoundary:pass
     else:raise AssertionError('Caller window boundary not reached')
     assert public(m.memory)==public(expected)and m.calls==[(ENTRY,args(c))]+calls and m.snapshots==obs,(hex(at),'caller arguments')
     assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30))and m.r[31]==at+8 and m.f[20:]==bf[20:];models.append(m);executions+=1
    assert all(visible(m)==visible(models[0])for m in models[1:]);assert full(models[0])==full(models[2])==full(models[3])
 return executions

def main():
 ss=streams();coverage=[set()for _ in ss];cases=executions=0
 for c in corpus():
  initial=fixture(c);expected,calls,obs=reference(initial,c);models=[]
  for j,(label,words)in enumerate(ss):
   m=Oracle(words,initial,c);before=m.r[:];bf=m.f[:];m.run()
   assert public(m.memory)==public(expected),(cases,label,'public bytes');assert m.calls==calls,(cases,label,'physical call words',m.calls,calls);assert m.snapshots==obs,(cases,label,'provider observations')
   assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==bf[20:];models.append(m);coverage[j]|={p for p in m.visits if ENTRY<=p<ENTRY+len(words)*4};executions+=1
  assert all(visible(m)==visible(models[0])for m in models[1:]),(cases,'ordinary void ABI');assert full(models[0])==full(models[2])==full(models[3]);cases+=1
 connected=caller_windows(ss);fault_executions=0
 for c in(Case(allocated=0,lazy=1),Case(flags=0,ground=0,mode=15),Case(alias=1,mode=15)):
  initial=fixture(c);normal=Oracle(ss[0][1],initial,c);normal.run()
  for cut in range(normal.all_accesses):
   models=[]
   for j in(0,2,3):
    m=Oracle(ss[j][1],initial,c);m.cut=cut
    try:m.run()
    except faults.AccessBoundary:pass
    else:raise AssertionError(('Unfired fault boundary',cut))
    models.append(m);fault_executions+=1
   assert full(models[0])==full(models[1])==full(models[2])
 assert [len(v)for v in coverage]==[110,109,110,110]
 q=dict(function=r.FN,cases=cases,executions=executions,coverage_words=[len(v)for v in coverage],all_public_bytes_physical_call_words_provider_observations_equal=True,all_saved_GPRs_FPRs_SP_restored=True,raw_ordinary_fourteen_argument_void_ABI=True,original_call_and_delay_slot_windows=4,caller_window_executions=connected,padded_original_fault_prefix_executions=fault_executions,header_record_aliases=3,null_unmapped_record_and_assets=True,source_installed=False,matching_credit=0,scope=__doc__+' Original and both padded streams agree in full modeled machine state. Caller evidence here executes call/delay-slot windows, not complete callers. Providers are opaque contracts, not restored implementations; no FCSR/gameplay/hardware claim.')
 (r.O/'semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':
 import sys
 print(caller_windows(streams()),flush=True)if '--callers' in sys.argv else main()
