"""Full original/raw/normalized MIPS dispatcher with an independent state reference."""
from pathlib import Path
from tools.experiments import game_eeprom_request_1501c57c_packet as target_packet
from dataclasses import dataclass
import itertools,json,struct,sys
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments import game_eeprom_request_1501c57c_match as objects
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';ENTRY=0x1501c57c
PENDING,TYPE,SLOT,BUFFER,QUEUE,TABLE,MARK=0x80082bb4,0x80084068,0x800be3ec,0x800be3f0,0x800be900,0x80096964,0x50000
BANKS=(0,0x30008,0x40008);POLL,PROBE,FREE=0x151dcfd8,0x151dd460,0x10004074
FAIL=(0x150064e0,0x15007168);ACTIONS=(0x15006590,0x15006bec,0x1500707c,0x1500727c,0x15007360,0x15007440,0x15007558)
STAGES={POLL:0,PROBE:1,FREE:3,**{v:2 for v in(*FAIL,*ACTIONS)}}
u32=lambda n:n&0xffffffff
def signed8(v):return (v^128)-128
@dataclass(frozen=True)
class Case:
 request:int=0;type:int=0;slot:int=128;mutation:int=0;present:int=0;probe:int=2;phase:int=0;seed:int=0
def fixture(c):
 home=STACK+c.phase;m={home+i:(i*17+c.seed*13+0xa5)&255 for i in range(-256,256)}
 for base,n in((PENDING-8,32),(TYPE-8,32),(SLOT-8,40),(QUEUE-8,40),(MARK,24),(0x30000,64),(0x40000,64)):
  for i in range(n):m[base+i]=(i*29+c.seed*11+0x5a)&255
 m[PENDING]=c.request&255;m[TYPE]=c.type&255;m[SLOT]=c.slot&255;put(m,BUFFER,BANKS[c.present])
 table=TABLE_BYTES
 for i,v in enumerate(table):m[TABLE+i]=v
 return m
TABLE_BYTES=(R/'conker/conker.us.bin').read_bytes()[0x23b424:0x23b45c]
public=lambda m:{a:v for a,v in m.items()if not STACK-512<=a<STACK+512}
def effect(m,c,t):
 stage=STAGES[t]
 if not c.mutation&(1<<stage):return
 m[PENDING]=(m[PENDING]+1+stage*3)&255;m[TYPE]=(m[TYPE]+1+stage*5)&255;m[SLOT]^=(0xa5+stage)&255
 index=BANKS.index(read(m,BUFFER));put(m,BUFFER,BANKS[(index+1)%3])
 for i in range(24):m[QUEUE+i]^=(i*7+stage+1)&255
 for i in range(4):put(m,MARK+4*i,read(m,MARK+4*i)^(0x12345678+stage*0x10101+i))
def result(c,t):return u32(c.probe)if t==PROBE else u32(0x87654320+({POLL:1,FAIL[0]:3,FAIL[1]:4,FREE:20,**{v:11+i for i,v in enumerate(ACTIONS)}}[t]))
def reference(initial,c):
 m=dict(initial);calls=[]
 def call(t,a):calls.append((t,tuple(map(u32,a))));effect(m,c,t);return result(c,t)
 call(POLL,(0,))
 if m[PENDING]:
  if m[TYPE]!=2:m[TYPE]=call(PROBE,(QUEUE,))&255
  request=m[PENDING]
  if m[TYPE]!=2:
   if request==1:call(FAIL[0],())
   elif request==4:call(FAIL[1],())
   m[PENDING]=0
  else:
   if 1<=request<=7:call(ACTIONS[request-1],(signed8(m[SLOT]),)if request<=3 else())
   m[PENDING]=0;p=read(m,BUFFER)
   if p:call(FREE,(u32(p-8),));put(m,BUFFER,0)
 return public(m),calls
class Oracle(FactoryOracle):
 def __init__(self,words,c,memory=None,entry=ENTRY,connected=None):
  super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s={},connected=connected,arguments=());self.before=self.r[:];self.before_f=self.f[:];self.fcsr=c.seed&3
 def record_call(self,t):
  assert t in STAGES,hex(t);count=1 if t in(POLL,PROBE,FREE,*ACTIONS[:3])else 0;a=tuple(map(u32,self.arguments(count)));self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):
  effect(self.memory,self.case,t);value=result(self.case,t)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value;self.fcsr=u32(0x100+STAGES[t]);self.condition=bool(STAGES[t]&1)
def programs():
 result=[]
 for name,path in [('retail',O/'original-target.o'),('raw',O/'selected-owner.o'),('generic',O/'qualified-owner/selected-generic.o'),('generated',O/'qualified-owner/selected-generated.o')]:
  raw,rs=objects.canonical(*payload(path,'func_1501C57C'));s=objects.symbols(rs);words=bound_blob(raw,rs,s);assert len(words)==106;result.append((name,words))
 assert result[0][1]==result[2][1]==result[3][1]and struct.pack('>106I',*result[0][1])==(R/'conker/conker.us.bin').read_bytes()[0x49a2c:0x49bd4]
 return result
def post_state(m):return m.memory,m.r,m.f,m.fcsr,m.hi,m.lo,m.condition,m.calls,m.current_pc,m.delay_of
def fault_state(m):return post_state(m)+(m.trace,m.events,m.all_accesses)
def corpus():
 rows=[Case(rq,ty,(rq+ty*3)&255,mut,p,(0,1,2,3,-254,258,-1,0x12340002)[(rq^ty^mut)&7],phase,rq&3)for rq,ty,mut,p,phase in itertools.product(range(256),(0,2),(0,15),range(2),(0,8))]
 rows +=[Case(rq,ty,128,mut,p,(0,2,258,-254)[(rq+ty)&3],0,ty&3)for ty,rq,mut,p in itertools.product(range(256),(0,1,4,7,128),(0,3),range(2))]
 rows +=[Case(rq,2,slot,0,p,2,8,slot&3)for slot,rq,p in itertools.product(range(256),(1,2,3),range(2))]
 return rows
def main():
 target_packet.prepare()
 rows=corpus();progs=programs();seen={name:set()for name,_ in progs}
 for idx,c in enumerate(rows):
  memory=fixture(c);want=reference(memory,c);models=[]
  for name,w in progs:
   m=Oracle(w,c,memory);m.run();assert(public(m.memory),m.calls)==want,(idx,name,c,'reference')
   assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:]
   seen[name].update(m.visits);models.append(m)
  assert all(post_state(m)==post_state(models[0])for m in models[1:]),(idx,c,'complete post state')
  if idx%1024==0:print(json.dumps(dict(guest_cases=idx+1,total=len(rows))),flush=True)
 cuts=0
 for c in(Case(),Case(1,0,128,0,1,0),Case(4,0,255,15,1,0),Case(1,2,128,0,1,2),Case(7,2,255,15,1,2),Case(128,1,0,3,0,258)):
  full=Oracle(progs[0][1],c);full.run()
  for cut in range(full.all_accesses):
   models=[]
   for name,w in(progs[0],progs[2],progs[3]):
    m=Oracle(w,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError(('Missing access cut',cut))
    models.append(m)
   assert all(fault_state(m)==fault_state(models[0])for m in models[1:]),(c,cut);cuts+=1
 controls=[];original=progs[0][1]
 for name,index,value,c in [('skip-poll',2,0,Case(0,2,128,1,1,2)),('unsigned-slot',65,original[65]|0x10000000,Case(1,2,128,0,0,2)),('wrong-allocation-header',99,original[99]^1,Case(7,2,255,0,1,2)),('wrong-supported-handler',90,(original[90]&0xfc000000)|((ACTIONS[5]>>2)&0x3ffffff),Case(7,2,0,0,1,2))]:
  bad=list(original);assert bad[index]!=value;bad[index]=value;m=Oracle(bad,c);m.run();assert(public(m.memory),m.calls)!=reference(fixture(c),c),name;controls.append(name)
 executed={name:sum(ENTRY+4*i in points for i in range(106))for name,points in seen.items()};assert executed==dict(retail=105,raw=106,generic=105,generated=105),executed
 q=dict(cases_per_stream=len(rows),streams=4,guest_runs=len(rows)*4,executed_words=executed,retail_unreachable_words=[46],normalized_fault_triples=cuts,all_request_type_slot_bytes=True,all_raw_and_normalized_complete_post_states_equal=True,independent_public_memory_and_ordered_calls_equal=True,raw_literal_fault_PC_or_trace_parity_claimed=False,effective_controls=controls,helpers='opaque ABI contracts; no EEPROM hardware or gameplay acceptance claimed',source_installed=target_packet.installed(),matching_credit=0)
 (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
