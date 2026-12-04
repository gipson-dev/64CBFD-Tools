"""Complete authentic 126-word caller slot; three graphics/allocation services bounded."""
from dataclasses import dataclass
import itertools,json,struct
from tools.experiments import game_framebuffer_texture_strips_151d6418_match as p
from tools.tests import game_framebuffer_texture_strips_151d6418_guest as g
CALLER=0x151d6778;ALLOC=0x10003c40;DRAW=0x151d5e90;RESTORE=0x1501a680
CALLER_OUT=0x60000;CAPTURE=0x80300000;ALLOCATION=0x80400000
SYMS=g.SYMS|dict(D_800BE574=0x800be574,D_800BE9F0=0x800be9f0,D_800BEAC0=0x800beac0,D_800BE570=0x800be570,D_800BE9C0=0x800be9c0,D_8002AAE8=0x8002aae8)
@dataclass(frozen=True)
class Case(g.Case):
 mode:int=0
 disabled:int=0
 capture:int=1
 allocation:int=1
 view:int=0
 mutation:int=0
def fixture(c):
 m={g.STACK+i:(i*17+165)&255 for i in range(-256,256)};m.update({CALLER_OUT+i:(i*29+91)&255 for i in range(-32,2048)})
 for name,value,n in [('D_800BE620',c.width,4),('D_800BE624',c.height,4),('D_800BE574',c.alpha,1),('D_800BE9F0',c.mode,4),('D_800BEAC0',c.disabled,1),('D_800BE570',CAPTURE if c.capture else 0,4),('D_800BE9C0',c.view,1)]:g.put(m,SYMS[name],value,n)
 for i in range(2):g.put(m,SYMS['D_8002AAE8']+4*i,0x80700000+i*0x100000)
 return m
def effects(m,c,target,home):
 stage={ALLOC:1,DRAW:2,RESTORE:3}[target]
 for i in range(4):g.put(m,home+4*i,0xbeef0000+stage*0x100+i)
 if target==ALLOC and c.mutation&1:
  g.put(m,SYMS['D_800BE620'],c.width+1);g.put(m,SYMS['D_800BE624'],c.height+1)
 if target==DRAW and c.mutation&2:g.put(m,SYMS['D_800BE570'],0x80500000)
def service(m,c,target,args,home):
 effects(m,c,target,home)
 if target==ALLOC:return ALLOCATION if c.allocation else 0
 count=2 if target==DRAW else 1;cursor=args[0];tag=0xfe010000 if target==DRAW else 0xfe020000
 for i in range(count):g.put(m,cursor+8*i,tag+i);g.put(m,cursor+8*i+4,0x13579bdf if target==DRAW else 0x2468ace0)
 return g.U(cursor+8*count)
def reference(initial,c,regs):
 m=dict(initial);home=g.STACK+c.phase;parent=home-32;g.put(m,parent+24,regs[16]);g.put(m,parent+28,regs[31]);cursor=CALLER_OUT;calls=[]
 def emit(a,b):
  nonlocal cursor
  g.put(m,cursor,a);g.put(m,cursor+4,b);cursor=g.U(cursor+8)
 alpha=m[SYMS['D_800BE574']]
 if (not alpha and g.read(m,SYMS['D_800BE9F0']) not in (50,51)) or m[SYMS['D_800BEAC0']] or not alpha:return m,cursor,calls
 emit(0xe7000000,0);capture=g.read(m,SYMS['D_800BE570'])
 if capture:
  args=(cursor,capture,0,alpha);calls.append((g.ENTRY,args));saved=regs[:];saved[16]=cursor;saved[31]=0x151d680c
  m,cursor,_=g.reference(m,args,saved,SYMS,parent)
 else:
  args=(g.U(g.read(m,SYMS['D_800BE620'])*g.read(m,SYMS['D_800BE624'])*2),1,3,1);calls.append((ALLOC,args));capture=service(m,c,ALLOC,args,parent);g.put(m,SYMS['D_800BE570'],capture)
  if not capture:return m,cursor,calls
 width=g.read(m,SYMS['D_800BE620']);emit(0xff100000|((width-1)&4095),g.read(m,SYMS['D_800BE570']))
 height=g.read(m,SYMS['D_800BE624']);emit(0xed000000,((width*4&4095)<<12)|(height*4&4095))
 args=(cursor,g.read(m,SYMS['D_8002AAE8']+4*m[SYMS['D_800BE9C0']]),0,4);calls.append((DRAW,args));cursor=service(m,c,DRAW,args,parent)
 emit(0xef082c3f,0x00552230);emit(0xd9ffffff,0x00220405)
 args=(cursor,);calls.append((RESTORE,args));cursor=service(m,c,RESTORE,args,parent);return m,cursor,calls
class Machine(g.Machine):
 def __init__(self,c,program,caller=None):
  raw=(p.O/'original-caller-func_151D6778.bin').read_bytes();assert p.hashlib.sha256(raw).hexdigest()=='6e25d6cd0dac3dd38b9c60fdf135e6eaea18ef04e6da47dd516ed2307c71960a'
  words=list(struct.unpack('>126I',raw)) if caller is None else caller;connected=dict(zip(range(g.ENTRY,g.ENTRY+4*len(program),4),program))
  super().__init__(words,c,SYMS,CALLER,initial=fixture(c),args=(CALLER_OUT,),connected=connected);self.target_entries=0
 def record_call(self,target):
  counts={g.ENTRY:4,ALLOC:4,DRAW:4,RESTORE:1};assert target in counts,hex(target);args=tuple(g.U(v) for v in self.arguments(counts[target]));self.calls.append((target,args));self.events.append(('CALL',target,args));self.target_entries+=int(target==g.ENTRY)
 def hook(self,target):
  assert target in (ALLOC,DRAW,RESTORE);value=service(self.memory,self.case,target,self.calls[-1][1],g.STACK+self.case.phase-32)
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value
def verify(c,program,caller=None):
 m=Machine(c,program,caller).run();want,cursor,calls=reference(m.initial,c,m.initial_regs)
 assert (m.memory,m.r[2],m.calls)==(want,cursor,calls),('Complete caller RAM/cursor/calls',c,hex(m.r[2]),hex(cursor),m.calls,calls,[hex(a) for a in want if m.memory.get(a)!=want[a]][:15])
 return m
def cases():
 for mode,alpha,disabled,capture,allocation,view,phase in itertools.product((0,6,50,51),(0,1,128,255),(0,1),(0,1),(0,1),(0,1),(0,8)):
  yield Case(width=8,height=5,alpha=alpha,mode=mode,disabled=disabled,capture=capture,allocation=allocation,view=view,phase=phase)
 for width,height,capture,allocation,mutation in itertools.product((0,1,513),(0,1,5),(0,1),(0,1),range(4)):
  yield Case(width=width,height=height,alpha=255,capture=capture,allocation=allocation,mutation=mutation)
def main():
 programs=g.streams(SYMS);count=entries=0;visited=set()
 for c in cases():
  runs=[verify(c,words) for words in programs];assert all(g.state(m)==g.state(runs[0]) for m in runs);visited.update(at for at in runs[0].visits if CALLER<=at<CALLER+504);entries+=sum(m.target_entries for m in runs);count+=1
 assert visited==set(range(CALLER,CALLER+500,4)),[hex(a) for a in set(range(CALLER,CALLER+500,4))-visited]
 controls=[];c=Case(width=8,height=5,alpha=255,capture=1)
 bad=programs[0][:];index=max(i for i,w in enumerate(bad) if w==0x00801025);bad[index]=0x24820008
 try:verify(c,bad)
 except AssertionError:controls.append(dict(name='target_return_cursor',index=index))
 else:raise AssertionError('Incorrect target return did not affect original caller')
 raw=(p.O/'original-caller-func_151D6778.bin').read_bytes();caller=list(struct.unpack('>126I',raw));index=(0x151d6808-CALLER)//4;assert caller[index]==0x00003025;caller[index]=0x24060001
 try:verify(c,programs[0],caller)
 except AssertionError:controls.append(dict(name='original_delay_crop',index=index))
 else:raise AssertionError('Changed authentic delay argument not detected')
 out=dict(function=p.FN,full_original_caller='func_151D6778',caller_slot_words=126,caller_executable_words=125,retained_alignment_words=1,all125_caller_instructions_reached=True,cases=count,executions=count*4,target_entries=entries,original_target_call_site='0x151d6804',four_word_Gfx_return_interface_qualified=True,returned_cursor_consumed_by_original_parent=True,full_parent_and_nested_frame_RAM_checked=True,bounded_service_addresses=[hex(x) for x in (ALLOC,DRAW,RESTORE)],bounded_service_effects_and_clobbers_checked=True,hardware_services_and_full_native_caller_not_claimed=True,controls=controls,source_installed=False,matching_credit=0)
 (p.O/'caller-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
