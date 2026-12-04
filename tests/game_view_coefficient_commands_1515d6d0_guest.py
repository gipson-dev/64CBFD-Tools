"""Independent view-command RAM reference and original/raw/padded MIPS cases."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json
from tools.experiments import game_view_coefficient_commands_1515d6d0_match as p
from tools.experiments.game_view_coefficient_commands_1515d6d0_registers import bound,SYMS
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
ENTRY=0x1515d6d0;OUTPUT=0x50000;MATRIX=0x40000;MARK=0x70000;FRAME=24;HELPER=0x1515ef74
U=lambda v:v&0xffffffff
PATTERNS=((0,0,0,0),(1,0xffff,0x80000000,0xffffffff),(0x12345678,0x9abcdef0,0x13579bdf,0x2468ace0),(0x7fffffff,0x80000000,0xffffffff,1),(0xffffffff,0xffffffff,0xffffffff,0xffffffff),(0x00010000,0xffff0000,0x80008000,0x7fff8000),(0x5555aaaa,0xaaaa5555,0x8000ffff,0xffff8000),(0x12340000,0x56780001,0xffff0001,0x80010000))
@dataclass(frozen=True)
class Case:
 view:int=0
 page:int=0
 pattern:int=2
 mutation:int=0
 phase:int=0
 alias:int=0
 fault:int=-1
def context(c):
 s=dict(SYMS);out=OUTPUT;frame=STACK+c.phase-FRAME
 if c.alias in (1,2,3,12):s['D_800DCD10']=out+{1:16,2:20,3:48,12:8}[c.alias]
 elif c.alias==4:s['D_800BE628']=out
 elif c.alias==5:s['D_800BE9C0']=out+8
 elif c.alias==6:out=frame+4
 elif c.alias==7:s['D_800DCD10']=frame+24
 elif c.alias==8:s['D_800BE628']=frame+20
 elif c.alias==9:s['D_800BE9C0']=frame+24
 elif c.alias==10:s['D_800DCD10']=frame
 elif c.alias==11:s['D_800BE9C0']=s['D_800DCD10']+4
 return s,out
def fixture(c,s,out):
 m={U(STACK+i):(i*17+165)&255 for i in range(-256,512)}
 for base,n in ((OUTPUT-32,2048),(MARK,16),(MATRIX,1024)):
  m.update({base+i:(i*29+91)&255 for i in range(n)})
 if c.alias==9 and c.mutation&1:
  # The byte-sized page aliases the most significant byte of the saved
  # cursor home. Back the resulting guest address explicitly, rather than
  # claiming this stack/global alias is a portable native-C case.
  redirected=((OUTPUT+16)&0xffffff)|(((c.page^255)&255)<<24)
  m.update({U(redirected+i):(i*29+91)&255 for i in range(128)})
 for base,n in ((s['D_800BE628'],4),(s['D_800BE9C0'],1),(s['D_800DCD10'],16)):
  for i in range(n):m.setdefault(U(base+i),165)
 put(m,s['D_800BE628'],MATRIX);put(m,s['D_800BE9C0'],c.page,1)
 for i,v in enumerate(PATTERNS[(c.pattern+3)%len(PATTERNS)]):put(m,s['D_800DCD10']+4*i,v)
 return m
def service(m,c,s,address,frame):
 for i in range(4):put(m,U(frame+4*i),0xbeef0000+i)
 values=list(PATTERNS[c.pattern])
 if c.alias==7:values[0]=OUTPUT+256
 for i,v in enumerate(values):put(m,U(s['D_800DCD10']+4*i),v)
 put(m,MARK,address);put(m,MARK+4,0x13579bdf)
 if c.mutation&1:put(m,s['D_800BE628'],MATRIX+128);put(m,s['D_800BE9C0'],c.page^255,1)
 if c.mutation&2:put(m,U(frame+24),OUTPUT+512)
 if c.mutation&4:put(m,U(frame+20),0x12345678)
 if c.fault>=0:del m[U(s['D_800DCD10']+c.fault)]
 return 0xdeadbeef
def reference(initial,c,s,out,ra):
 m=dict(initial);frame=STACK+c.phase-FRAME;cursor=out;put(m,U(frame+20),ra)
 put(m,cursor,0xdb020000);put(m,U(cursor+4),0);put(m,U(cursor+12),0x20000);put(m,U(cursor+8),0xd9ffffff)
 page=read(m,s['D_800BE9C0'],1);root=read(m,s['D_800BE628']);address=U(root+U(c.view*0x180)+page*64+256)
 put(m,U(frame+24),U(cursor+16));service(m,c,s,address,frame);cursor=read(m,U(frame+24))
 offsets=(0,8,4,12,16,24,20,28,32,36,40,44)
 for offset in offsets:
  put(m,cursor,0xdb100000|offset)
  if offset in (0,8):value=(read(m,s['D_800DCD10'])&0xffff0000)|((read(m,s['D_800DCD10']+4)>>16)&65535)
  elif offset in (4,12):value=read(m,s['D_800DCD10']+8)&0xffff0000
  elif offset in (16,24):value=U(read(m,s['D_800DCD10'])<<16)|(read(m,s['D_800DCD10']+4)&65535)
  elif offset in (20,28):value=U(read(m,s['D_800DCD10']+8)<<16)
  elif offset in (36,44):value=U(read(m,s['D_800DCD10']+12)<<16)
  else:value=0
  put(m,U(cursor+4),value);cursor=U(cursor+8)
 return m,cursor,[(s['func_1515EF74'],(address,))]
class Unmapped(AssertionError):pass
class Machine(FactoryOracle):
 def __init__(self,words,c):
  self.s,self.output=context(c)
  super().__init__(words,fixture(c,self.s,self.output),c,entry=ENTRY,s=self.s,arguments=(self.output,c.view))
  self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:]
  self.hi,self.lo=0x89abcdef,0x76543210
 def get(self,a,n):
  if any(U(a+i) not in self.memory for i in range(n)):raise Unmapped(('read',hex(a),n))
  return super().get(a,n)
 def put(self,a,v,n):
  if hasattr(self,'memory') and any(U(a+i) not in self.memory for i in range(n)):raise Unmapped(('write',hex(a),n))
  return super().put(a,v,n)
 def record_call(self,target):
  assert target==self.s['func_1515EF74'];a=tuple(U(v) for v in self.arguments(1));self.calls.append((target,a));self.events.append(('CALL',target,a))
 def hook(self,target):
  value=service(self.memory,self.case,self.s,self.calls[-1][1][0],self.r[29])
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa6000000+i for i in range(20)];self.hi,self.lo=0x87654321,0x12345678;self.r[2]=value
@lru_cache(maxsize=32)
def _streams(items):return [bound(*p.payload(p.O/n,p.FN),dict(items)) for n in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def streams(c):return _streams(tuple(sorted(context(c)[0].items())))
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.trace,m.current_pc,m.delay_of,m.all_accesses,getattr(m,'dispatched_word',None)
def observable(m):return m.memory,m.r[2],m.r[16:24],m.r[28:],m.f[20:],m.calls,m.trace
def verify(words,c):
 m=Machine(words,c);want,cursor,calls=reference(m.initial,c,m.s,m.output,m.initial_regs[31])
 try:m.run()
 except AssertionError as e:
  assert read(want,STACK+c.phase-FRAME+20)!=m.initial_regs[31],('Unexpected return escape',c,e)
  assert e.args==(('unowned jump',read(want,STACK+c.phase-FRAME+20)),),e.args
 assert (m.memory,m.r[2],m.calls)==(want,cursor,calls),('RAM/cursor/helper mismatch',c,[hex(a) for a in want if m.memory.get(a)!=want[a]][:12])
 assert m.r[29]==STACK+c.phase and m.r[31]==read(want,STACK+c.phase-FRAME+20)
 assert m.r[16:24]==m.initial_regs[16:24] and m.r[28]==m.initial_regs[28] and m.r[30]==m.initial_regs[30] and m.f[20:]==m.initial_fprs[20:]
 return m
def cases():
 for view,page,pattern,phase,mutation in itertools.product((0,1,-1,2,0x80000000,0x7fffffff,0x12340001),(0,1,127,255),range(8),(0,8),(0,1)):
  yield Case(view=view,page=page,pattern=pattern,phase=phase,mutation=mutation)
 for alias,view,phase,mutation in itertools.product(range(1,13),(0,1),(0,8),(0,1)):
  yield Case(alias=alias,view=view,phase=phase,mutation=mutation)
 for view,mutation in itertools.product((0,1,0xffffffff),(2,4,6)):yield Case(view=view,mutation=mutation)
def main():
 count=0;visited=set()
 for c in cases():
  programs=streams(c);runs=[verify(w,c) for w in programs]
  assert programs[0]==programs[2]==programs[3] and all(observable(m)==observable(runs[0]) for m in runs)
  visited.update(at for at in runs[0].visits if ENTRY<=at<ENTRY+580);count+=1
  if count%512==0:print(json.dumps(dict(guest_cases=count)),flush=True)
 assert visited==set(range(ENTRY,ENTRY+580,4));prefixes=faults=0
 for c in (Case(),Case(alias=1),Case(alias=2),Case(alias=6),Case(alias=7),Case(mutation=2)):
  programs=streams(c);done=verify(programs[0],c)
  for cut in range(done.all_accesses):
   runs=[]
   for words in programs:
    m=Machine(words,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError('Missing target access boundary')
    runs.append(m)
   assert state(runs[0])==state(runs[2])==state(runs[3])
   assert (runs[0].memory,runs[0].calls,runs[0].trace)==(runs[1].memory,runs[1].calls,runs[1].trace)
   prefixes+=1
 for c,address in [(Case(),SYMS['D_800BE628']),(Case(),SYMS['D_800BE9C0']),(Case(),OUTPUT),(Case(),OUTPUT+12),(Case(),STACK-FRAME+20)]:
  states=[]
  for words in (streams(c)[i] for i in (0,2,3)):
   m=Machine(words,c);del m.memory[address]
   try:m.run()
   except Unmapped as e:states.append((e.args,state(m)));faults+=1
   else:raise AssertionError('Missing backing fault')
  assert all(s==states[0] for s in states)
 for field in (0,4,8,12):
  states=[];c=Case(fault=field)
  for words in (streams(c)[i] for i in (0,2,3)):
   m=Machine(words,c)
   try:m.run()
   except Unmapped as e:states.append((e.args,state(m)));faults+=1
   else:raise AssertionError('Missing coefficient backing fault')
  assert all(s==states[0] for s in states)
 report=dict(function=p.FN,cases=count,executions=count*4,words=145,frame=24,guard_words=45,raw_byte_exact=False,reachable_body_words=145,full_RAM_cursor_frame_helper_packets_and_callee_saved_checked=True,twelve_alias_classes=True,arbitrary_helper_coefficients_and_home_clobbers=True,helper_return_ignored=True,original_and_both_padded_literal_prefix_triples=prefixes,raw_memory_call_access_prefixes=prefixes,literal_backing_faults=faults,raw_CPU_temporary_fault_state_identity_not_claimed=True,full_FP_helper_hardware_and_rendering_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'guest-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
