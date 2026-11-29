"""Independent public semantics, connected guest execution and native vectors."""
from pathlib import Path
from tools.experiments import game_actor_category_flags_15039cc8_packet as target_packet
from dataclasses import dataclass,replace
import itertools,json,math,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_actor_category_flags_15039cc8_programs import ENTRY, CALLER, SERVICE, programs
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_state_command_update_150f5a54_reference import less
U=lambda n:n&0xffffffff
ACTOR,DESC,CHILD,LIST=0x50000,0x60000,0x70000,0x72000
MAP,COUNTS,POINTERS,FORCE=0x80097e7c,0x80098050,0x80084380,0x800be9b4
REGIONS=[(ACTOR-48,48+812+32),(DESC,72),(CHILD,0x1ac),(MAP,256),(COUNTS,256),(POINTERS,1024),(LIST,512),(FORCE,1)]
@dataclass(frozen=True)
class Case:
 category:int=83;kind:int=21;mode:int=1;count:int=5;match:int=-1
 state:int=0;health:int=1;water:int=0;child:int=0;value:int=bits(10.)
 flags:int=0xa0;force:int=0;present:bool=True;alias:int=0;phase:int=0;seed:int=0;fcsr:int=0
 caller:bool=False;service:int=0;items:tuple=()
def descriptor(c):
 return[DESC,ACTOR+0x2cb,ACTOR+0x19a,ACTOR+0x54,ACTOR-0x2c,MAP+c.category-48,COUNTS+c.mode-1-48,CHILD+0x167,ACTOR+0x2f4][c.alias]
def types(c):
 a=list(c.items)if c.items else[(0x7000+i)&65535 for i in range(256)]
 a.extend([0x7fff]*(256-len(a)))
 if c.match>=0:a[c.match]=c.kind
 return a
def fixture(c):
 m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-512,512)}
 for base,n in REGIONS:m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
 for i in range(256):m[MAP+i]=m[COUNTS+i]=0;put(m,POINTERS+4*i,LIST)
 m[MAP+c.category]=c.mode
 if c.mode:m[COUNTS+c.mode-1]=c.count
 for i,v in enumerate(types(c)):put(m,LIST+2*i,v,2)
 put(m,ACTOR,c.state);m[ACTOR+4]=c.category;put(m,ACTOR+0x84,c.kind,2);put(m,ACTOR+0x3c,c.value)
 m[ACTOR+0xad]=c.water;m[ACTOR+0x1ca]=c.health;m[ACTOR+0x2fb]=c.flags
 put(m,ACTOR+0x31c,CHILD);put(m,ACTOR+0x324,descriptor(c)if c.present else 0);m[CHILD+0x197]=c.child;m[FORCE]=c.force
 return m
def public(m):return{p:v for p,v in m.items()if not STACK-512<=p<STACK+528}
def service_effect(m,c,store):
 if c.service==1:store(ACTOR+0x1ca,0,1);store(FORCE,1,1)
 elif c.service==2:store(ACTOR+0xad,0,1);store(CHILD+0x197,1,1)
def reference(initial,c):
 m=dict(initial);trace=[];fp=[];fcsr=c.fcsr;calls=[]
 def get(p,n=4):
  value=read(m,p,n);trace.append(('R',p,n,value));return value
 def store(p,v,n=1):put(m,p,v,n);trace.append(('W',p,n,v&((1<<(8*n))-1)))
 if c.caller:
  store(ACTOR+0x2fb,0);calls.append((SERVICE,(ACTOR,)));service_effect(m,c,store);calls.append((ENTRY,(ACTOR,)))
 def compare(a,b):
  nonlocal fcsr
  result,flags=less(a,b);fp.append((60,a,b));fcsr=(fcsr&~(0x3f000|0x800000))|flags|(0x800000 if result else 0);return result
 p=get(ACTOR+0x324);value=p
 if p:
  category=get(ACTOR+4,1);special=category==83 and get(ACTOR+0x84,2)==21
  if special or get(FORCE,1)!=0:
   for i in range(3):
    for offset,v in[(0x30,40),(0x33,0),(0x36,4)]:store(p+offset+i,v)
  mode=get(MAP+category,1);value=mode
  if mode:
   value=mode-1;count=get(COUNTS+value,1);items=get(POINTERS+4*value);found=False
   if count:
    value=get(ACTOR+0x84,2)
    for i in range(count):
     if value==get(items+2*i,2):found=True;break
   if not found:
    state=get(ACTOR);health=get(ACTOR+0x1ca,1)
    if state==1:
     found=health==0
     if not found:
      water=get(ACTOR+0xad,1)
      found=bool(water)and compare(get(ACTOR+0x3c),bits(5.))
      if not found:
       found=get(get(ACTOR+0x31c)+0x197,1)!=0
       if not found:found=compare(bits(20.),get(ACTOR+0x3c))
    else:found=health==0
   if found:store(ACTOR+0x2fb,get(ACTOR+0x2fb,1)|4)
 return public(m),calls,value,fcsr,fp,trace
class Oracle(FactoryOracle):
 def __init__(self,words,c):
  entry=CALLER if c.caller else ENTRY;code=dict(zip(range(ENTRY,ENTRY+520,4),words))
  wrapper=list(struct.unpack('>11I',(O/'original-caller.bin').read_bytes()))
  if c.caller:code.update(zip(range(CALLER,CALLER+44,4),wrapper))
  super().__init__(wrapper if c.caller else words,fixture(c),c,entry=entry,connected=code,arguments=(ACTOR,))
  self.fcsr=c.fcsr;self.condition=bool(c.fcsr&0x800000);self.fp_events=[]
  self.f[:20]=[U(0x3f000000+c.seed*31+i)for i in range(20)]
 def execute(self,w):
  op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
  if op==17 and rs==16 and fn==60:
   a,b=self.f[rd],self.f[rt];self.fp_events.append((60,a,b));self.condition,flags=less(a,b);self.fcsr=(self.fcsr&~(0x3f000|0x800000))|flags|(0x800000 if self.condition else 0);self.r[0]=0
  else:super().execute(w)
 def record_call(self,t):
  assert t in(ENTRY,SERVICE);args=(U(self.r[4]),);self.calls.append((t,args));self.events.append(('CALL',t,args))
 def hook(self,t):
  assert t==SERVICE and self.calls[-1][1]==(ACTOR,)
  service_effect(self.memory,self.case,lambda p,v,n:self.put(p,v,n))
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
def corpus():
 rows=[]
 for n in range(256):
  for hit in sorted(set((-1,0,n//2,n-1,n))):
   rows.append(Case(count=n,match=hit,seed=n,phase=8*(n%2),fcsr=n%4|0x24,flags=n))
 for cat in range(256):rows.append(Case(category=cat,mode=(0,1,24,64,255)[cat%5],kind=(0,21,65535)[cat%3],force=cat%2,health=cat%2,state=cat%3,value=bits(25.),seed=cat))
 vals=[bits(v)for v in(-1.,-0.,0.,4.999,5.,5.001,19.999,20.,20.001,100.)]+[0x7f800000,0xff800000,0x7fc12345,0x7f812345]
 for value,state,health,water,child in itertools.product(vals,(0,1,2),(0,1),(0,1),(0,1)):
  rows.append(Case(value=value,state=state,health=health,water=water,child=child,kind=7,force=0,fcsr=value%4|0x24))
 for alias in range(1,9):
  for hit,health,mode in itertools.product((-1,0,4),(0,1),(0,1,64)):
   if alias==6 and mode!=64:continue
   rows.append(Case(alias=alias,mode=mode,match=hit,force=1,health=health,seed=alias,phase=8*(alias%2)))
 for present in(False,True):
  for kind in(0,21,65535):rows.append(Case(present=present,kind=kind,mode=0,force=0))
 data=json.loads((O/'data-audit.json').read_bytes())
 for row in data['list_rows']:
  for hit in range(-1,row['count']):
   kind=0xffff if hit<0 else row['values'][hit]
   rows.append(Case(category=5,kind=kind,mode=row['mode'],count=row['count'],items=tuple(row['values']),force=0,seed=hit+1))
 rows+=[replace(c,caller=True,service=i%3)for i,c in enumerate(rows[::17])]
 return rows
def main():
 target_packet.prepare()
 streams=programs();coverage=set();caller_coverage=set();rows=corpus();maxaccess=0
 for c in rows:
  expected=reference(fixture(c),c);models=[Oracle(w,c).run()for w in streams]
  for i,m in enumerate(models):
   actual=(public(m.memory),m.calls,m.r[2],m.fcsr,m.fp_events)
   assert actual==expected[:5],('Guest semantic mismatch',i,c,[j for j,(a,b)in enumerate(zip(actual,expected))if a!=b])
  assert models[0].memory==models[1].memory==models[2].memory and models[0].trace==models[1].trace==models[2].trace
  assert models[0].f==models[1].f==models[2].f
  assert models[0].r==models[2].r and models[0].events==models[2].events
  if not c.caller:assert models[0].trace==expected[5],('Reference read/store order',c,models[0].trace,expected[5])
  coverage|={int((pc-ENTRY)//4)for pc in models[0].visits if ENTRY<=pc<ENTRY+520};caller_coverage|={int((pc-CALLER)//4)for pc in models[0].visits if CALLER<=pc<CALLER+44};maxaccess=max(maxaccess,models[0].all_accesses)
 proof=json.loads((O/'role-proof.json').read_bytes());assert set(range(130))-coverage==set(proof['retained_unreachable_indices']) and caller_coverage==set(range(11))
 q=dict(cases=len(rows),streams=3,executions=len(rows)*3,complete_original_caller_cases=sum(c.caller for c in rows),all126_CFG_words_executed=len(coverage)==126,all11_caller_words_executed=True,retained_unreachable_indices=sorted(set(range(130))-coverage),all_byte_counts=True,actual_retail_list_modes=24,alias_classes=9,complete_memory_calls_V0_all_FPR_FCSR_and_ordered_accesses_equal=True,original_normalized_complete_register_and_event_states_equal=True,raw_scratch_GPR_fault_parity_claimed=False,maximum_accesses=maxaccess,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
