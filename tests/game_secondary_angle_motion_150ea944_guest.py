"""Complete direct instruction streams, independent memory model and access faults."""
from pathlib import Path
from tools.experiments import game_secondary_angle_motion_150ea944_packet as target_packet
from dataclasses import dataclass,replace
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_secondary_angle_motion_150ea944_native as native_cases
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
FN='func_150EA944';ENTRY=0x150ea944;TICKS=0x800be9e4
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
H=lambda n:((n&65535)^32768)-32768
F=lambda n:floating(bits(n))
@dataclass(frozen=True)
class Case:
 flags:int=3;ticks:int=1;life:int=255;dead:int=0;acc:int=2;total:int=0xffffff00
 vx:int=-3;vy:int=31;vz:int=-7;x:int=-32768;y:int=1;z:int=32767
 ax:int=0x43b3c000;ay:int=0xbf800000;az:int=0x43b40000
 rx:int=0x3f000000;ry:int=0xbf800000;rz:int=0x3f800000
 seed:int=0;phase:int=0;realm:int=0;alias:int=-1
def owner(c):return TICKS-c.alias if c.alias>=0 else(0x30000,0x80040000,0xfffc8000)[c.realm]
def fixture(c):
 a=owner(c);m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-1024,512)}
 m.update({U(a+i):(i*29+c.seed*13+0x5a)&255 for i in range(160)})
 for off,v in((0,c.ax),(4,c.ay),(8,c.az),(0x60,c.rx),(0x64,c.ry),(0x68,c.rz),(0x3c,c.acc),(0x7c,c.total)):put(m,a+off,v)
 for off,v in((0x10,c.x),(0x12,c.y),(0x14,c.z),(0x5a,c.vx),(0x5c,c.vy),(0x5e,c.vz)):put(m,a+off,v,2)
 for off,v in((0x73,c.flags),(0x8a,c.life),(0x6e,c.dead)):m[a+off]=v&255
 put(m,TICKS,c.ticks);return m
def reference(initial,c):
 m=dict(initial);a=owner(c)
 if m[a+0x73]&3!=3:return m
 dt=F(float(S(read(m,TICKS))))
 for off in(0,4,8):
  value=F(floating(read(m,a+off))+F(floating(read(m,a+0x60+off))*dt));put(m,a+off,bits(value))
  if value<0.:put(m,a+off,bits(F(value+360.)))
  elif value>=360.:put(m,a+off,bits(F(value-360.)))
 life=m[a+0x8a]
 put(m,a+0x5c,U(H(read(m,a+0x5c,2)))-U(read(m,a+0x3c)*read(m,TICKS)),2)
 put(m,a+0x10,U(H(read(m,a+0x10,2)))+U(H(read(m,a+0x5a,2))*read(m,TICKS)),2)
 total=U(read(m,a+0x7c)+U(H(read(m,a+0x5c,2))*read(m,TICKS)));put(m,a+0x7c,total);put(m,a+0x12,S(total)>>3,2)
 put(m,a+0x14,U(H(read(m,a+0x14,2)))+U(H(read(m,a+0x5e,2))*read(m,TICKS)),2)
 remaining=S(life-U(read(m,TICKS)<<2))
 if remaining>0:m[a+0x8a]=remaining&255
 else:m[a+0x6e]=1
 return m
def corpus():
 rows=[]
 for i,row in enumerate(native_cases.rows()[::2]):
  rows.append(Case(*row[:18],seed=row[28],phase=8*(i&1),realm=i%3))
 for byte in range(256):
  rows.append(Case(flags=byte,ticks=(0,1,0xffffffff,0x7fffffff)[byte%4],life=byte,seed=byte,realm=byte%3,phase=8*(byte&1)))
  rows.append(Case(flags=3,ticks=(0,1,2,0xffffffff)[byte%4],life=byte,seed=byte,ax=(0,0x80000000,0x43b40000,0xc3b40000)[byte%4]))
 for angle,ticks in itertools.product((0x7fc00000,0x7f800000,0xff800000,0x43b3ffff,0x43b40000,0x43b40001),(0,1,0xffffffff)):
  rows.append(Case(ax=angle,ay=angle,az=angle,ticks=ticks))
 for offset,ticks in itertools.product((0,4,8,0x10,0x14,0x3c,0x5c,0x60,0x64,0x7c,0x70,0x88),(1,0xffffffff)):
  rows.append(Case(alias=offset,ticks=ticks))
 return rows
def public(m):return{a:v for a,v in m.items()if not STACK-1024<=a<STACK+512}
class Oracle(FactoryOracle):
 def __init__(self,words,c,initial=None):
  super().__init__(words,fixture(c)if initial is None else initial,c,entry=ENTRY,arguments=(owner(c),));self.before=self.r[:];self.before_f=self.f[:];self.r[2]=0x13579bdf^c.seed;self.fcsr=0x1000000;self.condition=False
 def execute(self,w):
  prior=self.own_instruction;self.own_instruction=True
  try:return super().execute(w)
  finally:self.own_instruction=prior
 def record_call(self,t):raise AssertionError(('unexpected leaf call',hex(t)))
def streams():
 out=[]
 for name,path in(('retail','original-target.o'),('raw','selected-owner.o'),('generic','qualified-owner/selected-generic.o'),('generated','qualified-owner/selected-generated.o')):
  raw,refs=payload(O/path,FN);out.append((name,bound_blob(raw,refs,{n:int(n.split('_',1)[1],16)for rr in refs.values()for _,n in rr})))
 assert all(ws==out[0][1]for _,ws in out);return out
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.fcsr,m.condition,m.calls,m.events,m.trace,m.current_pc,m.delay_of
def CFG(words):
 todo=[0];seen=set();starts=set()
 while todo:
  i=todo.pop()
  if i in starts:continue
  assert 0<=i<len(words),('CFG escapes',i);starts.add(i);seen.add(i);w=words[i];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
  if op==0 and fn==8:assert rs==31;seen.add(i+1);continue
  fp=op==17 and rs==8
  if fp or op in(1,4,5,6,7,20,21,22,23):
   target=i+1+(((w&65535)^32768)-32768);seen.add(i+1)
   if op in(4,20)and rs==rt:todo.append(target)
   elif op in(5,21)and rs==rt:todo.append(i+2)
   else:todo.extend((target,i+2))
  else:assert op not in(2,3)and not(op==0 and fn==9);todo.append(i+1)
 return seen
def main():
 target_packet.prepare()
 routes=streams();words=routes[0][1];reachable=CFG(words);seen=set();faults=0;cases=corpus()
 for i,c in enumerate(cases):
  initial=fixture(c);wanted=reference(initial,c);models=[Oracle(ws,c,initial).run()for _,ws in routes]
  for(name,_),m in zip(routes,models):
   assert public(m.memory)==public(wanted),('reference',i,c,name,[(hex(p),wanted.get(p),m.memory.get(p))for p in wanted if wanted.get(p)!=m.memory.get(p)][:8])
   assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]and not m.calls
   seen.update(m.visits)
  assert all(state(m)==state(models[0])for m in models[1:])
  if i in(0,63,511,699,700,955,len(cases)-1):
   for cut in range(models[0].all_accesses):
    stopped=[]
    for _,ws in routes:
     m=Oracle(ws,c,initial);m.cut=cut
     try:m.run()
     except AccessBoundary:pass
     else:raise AssertionError('access cut did not fire')
     stopped.append(m)
    assert all(state(m)==state(stopped[0])for m in stopped[1:]);faults+=1
 visited={(pc-ENTRY)//4 for pc in seen if ENTRY<=pc<ENTRY+460};assert visited==reachable,(sorted(reachable-visited),sorted(visited-reachable))
 controls={}
 changes={'wrong-gate-mask':(3,words[3]^2),'wrong-fixed-Y-shift':(96,words[96]^(1<<6)),'wrong-life-store':(111,(words[111]&0xffff0000)|0x8b)}
 for name,(at,value)in changes.items():
  bad=words[:];bad[at]=value
  for c in cases:
   m=Oracle(bad,c).run()
   if public(m.memory)!=public(reference(fixture(c),c)):controls[name]=at;break
  else:raise AssertionError(('ineffective guest semantic control',name,at))
 q=dict(cases=len(cases),streams=4,executions=len(cases)*4,retail_words=115,reachable_words=len(reachable),unreachable_word_indices=sorted(set(range(115))-reachable),all_CFG_reachable_words_executed=True,
  normalized_access_fault_quadruples=faults,literal_full_state_equal=True,raw_payloads_direct=True,sparse_pointer_domains=3,stack_phases=2,guest_only_tick_alias_cases=sum(c.alias>=0 for c in cases),
  quiet_NaN_and_infinity_cases=18,all_flag_and_life_bytes=True,effective_semantic_controls=controls,floating_exception_flags_emulated=False,portable_C_fault_semantics_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
