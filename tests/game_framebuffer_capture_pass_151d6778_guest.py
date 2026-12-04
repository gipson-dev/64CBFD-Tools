"""Independent capture-pass model, four bounded services and complete guest state."""
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_framebuffer_capture_pass_151d6778_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
ENTRY=0x151d6778;OUTPUT=0x50000;FRAME=32
ALLOC=0x10003c40;STRIPS=0x151d6418;TILE=0x151d5e90;RESTORE=0x1501a680
COUNTS={ALLOC:4,STRIPS:4,TILE:4,RESTORE:1}
SYMS=dict(D_800BE574=0x800be574,D_800BE9F0=0x800be9f0,D_800BEAC0=0x800beac0,D_800BE570=0x800be570,D_800BE620=0x800be620,D_800BE624=0x800be624,D_800BE9C0=0x800be9c0,D_8002AAE8=0x8002aae8,allocate_memory=ALLOC,func_151D6418=STRIPS,func_151D5E90=TILE,func_1501A680=RESTORE)
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
SAVES=[(16,24),(31,28)]
@dataclass(frozen=True)
class Case:
 width:int=320
 height:int=240
 mode:int=0
 alpha:int=255
 disabled:int=0
 capture:int=1
 allocation:int=1
 view:int=0
 mutation:int=0
 phase:int=0
 alias:int=0
def context(c,s=None):
 s=dict(SYMS if s is None else s);output=OUTPUT
 if c.alias==1:s['D_800BE570']=output
 elif c.alias==2:output=s['D_800BE570']
 elif c.alias==3:s['D_800BE574']=output
 elif c.alias==4:s['D_800BE570']=STACK+c.phase-FRAME+4
 elif c.alias==5:s['D_800BE620']=output
 return s,output
def fixture(c,s,output):
 m={STACK+i:(i*17+165)&255 for i in range(-512,256)};m.update({U(output+i):(i*29+91)&255 for i in range(-32,2048)})
 for name,v,n in [('D_800BE574',c.alpha,1),('D_800BE9F0',c.mode,4),('D_800BEAC0',c.disabled,1),('D_800BE570',0x80300000 if c.capture else 0,4),('D_800BE620',c.width,4),('D_800BE624',c.height,4),('D_800BE9C0',c.view,1)]:put(m,s[name],v,n)
 for i in range(2):put(m,s['D_8002AAE8']+4*i,0x80700000+i*0x100000)
 return m
def service(m,c,s,target,args,home):
 stage={s['allocate_memory']:1,s['func_151D6418']:2,s['func_151D5E90']:3,s['func_1501A680']:4}[target]
 for i in range(4):put(m,U(home+4*i),0xbeef0000+stage*0x100+i)
 if stage==1 and c.mutation&1:put(m,s['D_800BE620'],1);put(m,s['D_800BE624'],2);put(m,s['D_800BE9C0'],c.view^1,1)
 if stage==2 and c.mutation&2:
  put(m,s['D_800BE570'],0x80500000);put(m,s['D_800BE620'],7);put(m,s['D_800BE624'],3);put(m,s['D_800BE9C0'],c.view^1,1);put(m,s['D_800BE574'],0,1)
 if stage==3 and c.mutation&4:put(m,s['D_800BE570'],0x80600000);put(m,s['D_800BE620'],3);put(m,s['D_800BE624'],1)
 if stage==4 and c.mutation&8:put(m,s['D_800BE570'],0x80f00000);put(m,s['D_800BE574'],127,1)
 if stage==1:return 0x80400000 if c.allocation else 0
 cursor=args[0];count=1 if stage==4 else 2;tag=0xfe000000+stage*0x10000
 for i in range(count):put(m,U(cursor+8*i),tag+i);put(m,U(cursor+8*i+4),U(args[1] if len(args)>1 else 0x13579bdf))
 return U(cursor+8*count)
def reference(initial,args,registers,c,s,home=None):
 m=dict(initial);home=STACK+c.phase if home is None else home;frame=U(home-FRAME)
 for reg,offset in SAVES:put(m,U(frame+offset),registers[reg])
 cursor=U(args[0]);calls=[];alpha=m[s['D_800BE574']]
 if (not alpha and read(m,s['D_800BE9F0']) not in (50,51)) or m[s['D_800BEAC0']] or not alpha:return m,cursor,calls
 def emit(a,b):
  nonlocal cursor
  put(m,cursor,a);put(m,U(cursor+4),b);cursor=U(cursor+8)
 emit(0xe7000000,0);capture=read(m,s['D_800BE570'])
 if capture:
  a=(cursor,capture,0,alpha);calls.append((s['func_151D6418'],a));cursor=service(m,c,s,s['func_151D6418'],a,frame)
 else:
  a=(U(read(m,s['D_800BE620'])*read(m,s['D_800BE624'])*2),1,3,1);calls.append((s['allocate_memory'],a));capture=service(m,c,s,s['allocate_memory'],a,frame);put(m,s['D_800BE570'],capture)
  if not capture:return m,cursor,calls
 width=read(m,s['D_800BE620']);put(m,cursor,0xff100000|((width-1)&4095));put(m,U(cursor+4),read(m,s['D_800BE570']));cursor=U(cursor+8)
 put(m,cursor,0xed000000);width=S(read(m,s['D_800BE620']));height=S(read(m,s['D_800BE624']));assert -4096<=width<=4096 and -4096<=height<=4096,'FP conversion domain outside this finite model'
 put(m,U(cursor+4),((width*4&4095)<<12)|(height*4&4095));cursor=U(cursor+8)
 a=(cursor,read(m,s['D_8002AAE8']+4*m[s['D_800BE9C0']]),0,4);calls.append((s['func_151D5E90'],a));cursor=service(m,c,s,s['func_151D5E90'],a,frame)
 emit(0xef082c3f,0x00552230);emit(0xd9ffffff,0x00220405);a=(cursor,);calls.append((s['func_1501A680'],a));cursor=service(m,c,s,s['func_1501A680'],a,frame);return m,cursor,calls
class Unmapped(AssertionError):pass
class Machine(FactoryOracle):
 def __init__(self,words,c,s=None,entry=ENTRY,initial=None,args=None,connected=None):
  self.s,self.output=context(c,s);a=(self.output,) if args is None else args
  super().__init__(words,fixture(c,self.s,self.output) if initial is None else initial,c,entry=entry,s=self.s,arguments=a,connected=connected)
  self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:];self.initial_hi_lo=(0x89abcdef,0x76543210);self.hi,self.lo=self.initial_hi_lo
 def get(self,a,n):
  if any(U(a+i) not in self.memory for i in range(n)):raise Unmapped(('read',hex(a),n))
  return super().get(a,n)
 def put(self,a,v,n):
  if hasattr(self,'memory') and any(U(a+i) not in self.memory for i in range(n)):raise Unmapped(('write',hex(a),n))
  return super().put(a,v,n)
 def record_call(self,target):
  counts={self.s['allocate_memory']:4,self.s['func_151D6418']:4,self.s['func_151D5E90']:4,self.s['func_1501A680']:1};assert target in counts,('Unbounded capture-pass helper',hex(target));a=tuple(U(v) for v in self.arguments(counts[target]));self.calls.append((target,a));self.events.append(('CALL',target,a))
 def hook(self,target):
  value=service(self.memory,self.case,self.s,target,self.calls[-1][1],self.r[29])
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa6000000+i for i in range(20)];self.hi,self.lo=0x87654321,0x12345678;self.r[2]=value
def bound(blob,refs,s,entry=ENTRY):
 words=list(struct.unpack('>%dI'%(len(blob)//4),blob))
 for at,rows in refs.items():
  assert len(rows)==1;kind,name=rows[0];value=s[name];word=words[at//4]
  if kind=='R_MIPS_HI16':word=(word&0xffff0000)|((value+0x8000)>>16&65535)
  elif kind=='R_MIPS_LO16':word=(word&0xffff0000)|(value&65535)
  else:assert kind=='R_MIPS_26' and (entry+at+4)&0xf0000000==value&0xf0000000;word=(word&0xfc000000)|((value>>2)&0x3ffffff)
  words[at//4]=word
 return words
@lru_cache(maxsize=32)
def _streams(items):return [bound(*p.payload(p.O/n,p.FN),dict(items)) for n in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def streams(s):return _streams(tuple(sorted(s.items())))
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.trace,m.current_pc,m.delay_of,m.all_accesses,getattr(m,'dispatched_word',None)
def terminal(m):return m.memory,m.r,m.f,m.hi,m.lo,m.calls
def verify(words,c,s=None,entry=ENTRY):
 m=Machine(words,c,s,entry).run();want,cursor,calls=reference(m.initial,(m.output,),m.initial_regs,c,m.s)
 assert (m.memory,m.r[2],m.calls)==(want,cursor,calls),('Independent capture-pass RAM/cursor/helpers',c,[hex(a) for a in want if m.memory.get(a)!=want[a]][:12],hex(m.r[2]),hex(cursor),m.calls,calls)
 for reg,offset in SAVES:assert m.r[reg]==read(want,STACK+c.phase-FRAME+offset)
 assert m.r[29]==STACK+c.phase and m.r[28]==m.initial_regs[28] and m.f[20:]==m.initial_fprs[20:]
 return m
def cases():
 for mode,alpha,disabled,capture,allocation,view,phase in itertools.product((-1,0,6,50,51),(0,1,127,255),(0,1,128),(0,1),(0,1),(0,1),(0,8)):yield Case(mode=mode,alpha=alpha,disabled=disabled,capture=capture,allocation=allocation,view=view,phase=phase)
 for width,height,capture,allocation,mutation in itertools.product((-3,0,1,320,1023),(0,1,9),(0,1),(0,1),range(16)):yield Case(width=width,height=height,capture=capture,allocation=allocation,mutation=mutation)
 for width,height in itertools.product((0x3fffffff,0x40000000,0x7fffffff,0x80000000,0xffffffff),(1,3,0x80000000,0xffffffff)):yield Case(width=width,height=height,capture=0,allocation=0)
 for alias,capture,phase in itertools.product((1,2,3,4),(0,1),(0,8)):yield Case(width=7,height=3,alias=alias,capture=capture,phase=phase)
 for phase in (0,8):yield Case(width=7,height=3,alias=5,capture=0,allocation=0,phase=phase)
def main():
 visited=set();count=0
 for c in cases():
  s,_=context(c);programs=streams(s);assert all(w==programs[0] for w in programs);runs=[verify(w,c,s) for w in programs];assert all(state(m)==state(runs[0]) for m in runs);visited.update(at for at in runs[0].visits if ENTRY<=at<ENTRY+500);count+=1
  if count%512==0:print(json.dumps(dict(guest_cases=count)),flush=True)
 assert visited==set(range(ENTRY,ENTRY+500,4));prefixes=faults=0
 for c in (Case(alpha=0),Case(capture=0,allocation=0),Case(capture=0,mutation=1),Case(capture=1,mutation=14),Case(alias=2),Case(alias=4)):
  programs=streams(context(c)[0]);done=verify(programs[0],c)
  for cut in range(done.all_accesses):
   runs=[]
   for w in programs:
    m=Machine(w,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError('Expected capture-pass access boundary')
    runs.append(m)
   assert all(state(m)==state(runs[0]) for m in runs);prefixes+=1
 for address in (SYMS['D_800BE574'],SYMS['D_800BE570'],OUTPUT,STACK-32+28):
  runs=[]
  for w in streams(SYMS):
   m=Machine(w,Case());del m.memory[address]
   try:m.run()
   except Unmapped as error:runs.append((error.args,state(m)));faults+=1
   else:raise AssertionError('Missing capture-pass backing did not fault')
  assert all(r==runs[0] for r in runs)
 out=dict(function=p.FN,cases=count,executions=count*4,raw_words=125,retail_slot_words=126,retained_alignment_words=1,frame=32,raw_byte_exact=True,guards=0,reachable_body_words=125,full_RAM_frame_cursor_and_helper_arguments_checked=True,helper_effects_and_full_caller_saved_clobbers=True,allocation_size_modulo32_and_failure_checked=True,finite_FP_dimension_domain='signed -4096..4096; exercised selected values through1023',huge_dimensions_only_early_allocation_failure=True,aliases_guest_only=True,literal_access_prefix_quadruples=prefixes,literal_backing_faults=faults,full_helper_native_hardware_and_FP_exception_semantics_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'guest-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
