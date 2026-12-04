"""Execute the complete original frame coordinator with bounded other services."""
import itertools,json,struct
from tools.experiments import game_object_group_callbacks_15113e54_match as p
from tools.tests import game_object_group_callbacks_15113e54_guest as g
CALLER=0x15019130
WORDS=list(struct.unpack('>185I',(p.O/'original-caller-func_15019130.bin').read_bytes()))
OTHER={((CALLER+4*i+4)&0xF0000000)|((w&0x3ffffff)<<2) for i,w in enumerate(WORDS) if w>>26==3}-{g.ENTRY}
GATE,DCD,VIEW,EXTRA,BE616,CC2,B9F0,B9C0,AGES=(g.SYMS[n] for n in ('D_800BEAC0','D_800DCD27','D_80082FA0','D_800D23A9','D_800BE616','D_800CC2B0','D_800BE9F0','D_800BE9C0','D_80043B40'))
VIEW_HELPERS={0x1510FC34,0x15094EA0}
def fixture(c,gate,flags,views):
 m=g.fixture(c)
 for address,value,size in ((GATE,gate,1),(DCD,0xFF,1),(VIEW,views,4),(EXTRA,0xFF if flags&1 else 0,1),(BE616,1 if flags&2 else 0,1),(CC2,0x80 if flags&4 else 0,1),(B9F0,0x12345678,4),(B9C0,0x34567890,4)):g.put(m,address,g.U(value),size)
 for i in range(508):g.put(m,AGES+i*8,0xA0000000+i);g.put(m,AGES+i*8+4,0xFFFFFFFF if i%7==0 else i*100+c.seed)
 return m
def helper_sequence(gate,flags,views):
 calls=[(t,()) for t in (0x1510D864,0x1509BA04,0x1509BBA0,0x10004250,0x1501E400,0x15034F20,0x1510B690,0x1510F800,0x15113180)]
 if not gate:calls.extend(((g.ENTRY,(1,)),(0x15114188,())))
 calls.extend((t,()) for t in (0x15044A28,0x15018DFC,0x150242F8,0x1501EC38,0x150242F8,0x15020EC4,0x1501E2F8))
 if flags&1:calls.append((0x15087CC0,()))
 calls.extend((t,()) for t in (0x15122AE0,0x1504ADD0,0x1510F800))
 calls.extend((0x1510FC34,(i,)) for i in range(max(views+1,0)));calls.append((0x1510B690,()));calls.extend((0x15094EA0,(i,)) for i in range(max(views+1,0)))
 calls.extend((t,()) for t in (0x15112A80,0x151749F8,0x1501C860,0x1511FC20,0x15188B74))
 if not gate:calls.extend((t,()) for t in (0x1516706C,0x151671E8))
 calls.append((0x1502BEE4,()))
 if not flags&2:calls.append((0x150A0D8C,()))
 calls.extend((t,()) for t in (0x15113218,0x15188B74,0x151738C4,0x1502C1A4,0x15113C88))
 if flags&4:calls.append((0x150636F0,()))
 if not gate:calls.extend((t,()) for t in (0x15183D28,0x151670C0,0x15177A94,0x151814FC))
 calls.extend((t,()) for t in (0x1517F75C,0x1517F7B4,0x15036148,0x1515D6C8));return calls
class Caller(g.Machine):
 def __init__(self,program,c,gate,flags,views,emulate=False,answer=None,provider_raw=False,caller_words=WORDS):
  self.emulate=emulate;self.answer=answer;self.override_hits=0;self.target_entries=0;self.other_calls=[];self.main_events=[]
  code={} if emulate else dict(zip(range(g.ENTRY,g.ENTRY+508,4),program))
  super().__init__(caller_words,c,memory=fixture(c,gate,flags,views),entry=CALLER,connected=code,arguments=(),provider_raw=provider_raw)
  self.target_home=g.STACK+c.phase-40
 def record_call(self,t):
  if t==g.ENTRY:
   args=tuple(map(g.U,self.arguments(1)))
   if args!=(1,):raise g.Mismatch(('Original main target argument',args))
   self.target_entries+=1;self.main_events.append((t,args));self.calls.append((t,args));self.events.append(('CALL',t,args))
  elif t in (g.SERVICE_A,g.SERVICE_B,g.PROVIDER):super().record_call(t)
  else:
   assert t in OTHER,('Unexpected coordinator service',hex(t));args=tuple(map(g.U,self.arguments(1))) if t in VIEW_HELPERS else ();self.other_calls.append((t,args));self.main_events.append((t,args));self.calls.append((t,args));self.events.append(('CALL',t,args))
 def hook(self,t):
  if t in (g.SERVICE_A,g.SERVICE_B):return super().hook(t)
  if t==g.ENTRY:
   assert self.emulate;expected,callbacks,value=g.reference(self.memory,self.c,home=self.target_home);self.memory.clear();self.memory.update(expected);self.callback_ordinal+=len(callbacks)
   for target,args in callbacks:self.calls.append((target,args));self.events.append(('CALL',target,args))
  else:value=0xC5000000+len(self.calls)
  for i in range(4):self.put(self.r[29]+4*i,0xC6000000+i,4)
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xC7000000+reg
  self.f[:20]=[0xC8000000+i for i in range(20)];self.hi,self.lo=0x87654321,0x12345678;self.r[2]=g.U(value)
 def execute(self,w):
  returning=w==0x27BD0040 and self.r[29]==self.target_home-64
  super().execute(w)
  if returning and self.answer is not None:self.r[2]=g.U(self.answer);self.override_hits+=1
def contract(m):return (g.public(m.memory),m.r[2],m.r[16:24],m.r[28:],m.f[20:],m.calls,m.main_events)
def verify(program,c,gate,flags,views,provider_raw=False,answer=None):
 m=Caller(program,c,gate,flags,views,provider_raw=provider_raw,answer=answer).run();model=Caller(program,c,gate,flags,views,emulate=True).run()
 assert contract(m)==contract(model),('Original caller/public/model mismatch',c,gate,flags,views)
 assert m.main_events==helper_sequence(gate,flags,views),('Coordinator service sequence',m.main_events,helper_sequence(gate,flags,views))
 assert m.target_entries==(0 if gate else 1) and m.r[2]==1 and m.memory[DCD]==0
 for i in range(508):assert g.read(m.memory,AGES+i*8)==g.read(m.initial,AGES+i*8) and g.read(m.memory,AGES+i*8+4)==g.U(g.read(m.initial,AGES+i*8+4)+1)
 assert m.r[16:24]==m.initial_regs[16:24] and m.r[28:]==m.initial_regs[28:] and m.f[20:]==m.initial_fprs[20:]
 if answer is not None:assert m.override_hits==1
 return m
def main():
 programs=g.streams();corpus=list(g.cases());selected=corpus[::37];cases=[(c,gate,flags,views) for c in selected for gate,flags,views in ((0,0,-1),(0,7,1),(1,0,0),(1,7,1))]+[(g.Case(groups=1,alias=alias),0,0,0) for alias in (1,2)]+[(g.Case(groups=1,provider=provider,extended=1),0,0,0) for provider in (0,1)];seen=set();entries=0
 for c,gate,flags,views in cases:
  original=verify(programs[0],c,gate,flags,views);seen.update(original.visits);entries+=original.target_entries
  for i,words in enumerate(programs[1:],1):assert contract(verify(words,c,gate,flags,views,provider_raw=i==1))==contract(original)
 controls=0
 for i in range(8):
  c=corpus[(i*127)%len(corpus)];original=verify(programs[0],c,0,0,0)
  for answer in (0,0xFFFFFFFF,0x80000000,0x7FFFFFFF):
   changed=verify(programs[0],c,0,0,0,answer=answer);assert (changed.r,changed.f,changed.memory,changed.calls,changed.trace)==(original.r,original.f,original.memory,original.calls,original.trace);controls+=1
 bad=WORDS[:];assert bad[27]==0x24040001;bad[27]^=1
 try:Caller(programs[0],g.Case(),0,0,0,caller_words=bad).run()
 except g.Mismatch:pass
 else:raise AssertionError('Wrong caller argument accepted')
 out=dict(function=p.FN,original_caller='func_15019130',complete_caller_words=185,caller_frame=40,cases=len(cases),executions=len(cases)*4,original_target_entries=entries,target_entries_all_streams=entries*4,caller_words_visited=len(seen&set(range(CALLER,CALLER+740,4))),explicit_arg0_one_checked=True,ignored_return_controls=controls,wrong_caller_argument_control_rejected=True,all508_software_page_counter_updates_checked=True,other_unique_coordinator_services=len(OTHER),other_services_are_bounded_and_their_bodies_and_full_ABIs_unclaimed=True,two_view_service_arguments_checked=True,actual_registered_callback_original_and_raw_C_connected=True,original_native_caller_and_hardware_acceptance_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'caller-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
