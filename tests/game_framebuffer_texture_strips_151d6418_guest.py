"""Independent command-word model, complete RAM, frame and returned cursor."""
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_framebuffer_texture_strips_151d6418_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
ENTRY=0x151d6418;OUTPUT=0x50000
SYMS=dict(D_800BE620=0x800be620,D_800BE624=0x800be624)
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
SAVES=[(31,44),(30,40)]+[(r,8+4*(r-16)) for r in range(23,15,-1)]
@dataclass(frozen=True)
class Case:
 width:int=8
 height:int=5
 texture:int=0x80008000
 crop:int=0
 alpha:int=255
 phase:int=0
 alias:int=0
def context(c,s=None):
 s=dict(SYMS if s is None else s);output=OUTPUT
 if c.alias==1:s['D_800BE620']=output
 elif c.alias==2:s['D_800BE624']=output+4
 elif c.alias==3:output=s['D_800BE620']
 elif c.alias==4:output=STACK+c.phase-64-24
 return s,output
def fixture(c,s,output):
 m={STACK+i:(i*17+165)&255 for i in range(-256,256)}
 m.update({U(output+i):(i*29+91)&255 for i in range(-32,1100)})
 put(m,s['D_800BE620'],c.width);put(m,s['D_800BE624'],c.height);return m
def reference(initial,args,registers,s,home=None):
 m=dict(initial);home=STACK if home is None else home;frame=home-64
 for reg,offset in SAVES:put(m,frame+offset,registers[reg])
 width=read(m,s['D_800BE620']);height=read(m,s['D_800BE624']);cursor,texture,crop,alpha=args
 writes=[]
 def emit(a,b,reverse=False):
  nonlocal cursor
  a,b=U(a),U(b)
  for at,v in ((cursor+4,b),(cursor,a)) if reverse else ((cursor,a),(cursor+4,b)):put(m,U(at),v)
  writes.append((cursor,a,b));cursor=U(cursor+8)
 emit(0xfa000000,0xffffff00|(alpha&255));emit(0xfc11fe23,0xfffff7fb,True)
 emit(0xef000cff,0x00504340);emit(0xd9000000,0);emit(0xd7000002,0xffffffff,True)
 put(m,frame+52,height)
 if height:
  line=(U(width*2+7)>>3)&511;size=(((U(width-1)<<2)&4095)<<12)|12
  right=0xe4000000|(((U(width-crop)<<2)&4095)<<12)
  lrs=min(U(width*4-1),2047);denom=max(1,U(width*2)>>3);dxt=((denom+2047)//denom)&4095;y=0
  for _ in range(64):
   emit(0xfd100000,U(texture+0x80000000),True);emit(0xf5100000,0x07000000);emit(0xe6000000,0)
   emit(0xf3000000,0x07000000|(lrs<<12)|dxt);emit(0xe7000000,0)
   emit(0xf5100000|(line<<9),0);emit(0xf2000000,size)
   emit(right|((U(y+4)<<2)&4095),(y<<2)&4095);emit(0xe1000000,0);emit(0xf1000000,0x04000400);emit(0xe7000000,0)
   y=U(y+4);texture=U(texture+(width<<3))
   if not y<read(m,frame+52):break
  else:raise AssertionError('Independent model escaped bounded command domain')
 return m,cursor,writes
class Unmapped(AssertionError):pass
class Machine(FactoryOracle):
 def __init__(self,words,c,s=None,entry=ENTRY,initial=None,args=None,connected=None):
  self.s,self.output=context(c,s);a=(self.output,U(c.texture),U(c.crop),U(c.alpha)) if args is None else args
  super().__init__(words,fixture(c,self.s,self.output) if initial is None else initial,c,entry=entry,s=self.s,arguments=a,connected=connected)
  self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:];self.initial_hi_lo=(0x89abcdef,0x76543210);self.hi,self.lo=self.initial_hi_lo
 def execute(self,w):
  result=super().execute(w)
  if w==0x27bd0040 and self.case.alias==4:
   for reg,offset in SAVES:self.before[reg]=read(self.memory,STACK+self.case.phase-64+offset)
  return result
 def get(self,a,n):
  if any(U(a+i) not in self.memory for i in range(n)):raise Unmapped(('read',hex(a),n))
  return super().get(a,n)
 def put(self,a,v,n):
  if hasattr(self,'memory') and any(U(a+i) not in self.memory for i in range(n)):raise Unmapped(('write',hex(a),n))
  return super().put(a,v,n)
 def record_call(self,t):raise AssertionError(('Unexpected helper in leaf',hex(t)))
 def hook(self,t):raise AssertionError(('Unbounded helper',hex(t)))
def bound(blob,refs,s):
 words=list(struct.unpack('>%dI'%(len(blob)//4),blob))
 for at,rows in refs.items():
  assert len(rows)==1;kind,name=rows[0];v=s[name];assert kind in ('R_MIPS_HI16','R_MIPS_LO16')
  words[at//4]=(words[at//4]&0xffff0000)|(((v+0x8000)>>16)&65535 if kind=='R_MIPS_HI16' else v&65535)
 return words
@lru_cache(maxsize=64)
def _streams(items):
 s=dict(items);return [bound(*p.payload(p.O/name,p.FN),s) for name in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def streams(s):return _streams(tuple(sorted(s.items())))
def verify(words,c,s=None,entry=ENTRY):
 m=Machine(words,c,s,entry).run();args=(m.output,U(c.texture),U(c.crop),U(c.alpha));want,cursor,writes=reference(m.initial,args,m.initial_regs,m.s,STACK+c.phase)
 assert (m.memory,m.r[2])==(want,cursor),('Independent full RAM/cursor',c,[hex(a) for a in want if m.memory.get(a)!=want[a]][:12],hex(m.r[2]),hex(cursor))
 for reg,offset in SAVES:assert m.r[reg]==read(want,STACK+c.phase-64+offset)
 assert m.r[29]==STACK+c.phase and m.r[28]==m.initial_regs[28] and m.f==m.initial_fprs and not m.calls
 return m,writes
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.current_pc,m.delay_of,m.all_accesses,getattr(m,'dispatched_word',None)
def cases():
 for width,height,texture,crop,alpha,phase in itertools.product((0,1,3,4,7,8,511,512,1023,0x3fffffff,0x40000000,0x7fffffff,0x80000000,0xffffffff),(0,1,4,5,8,9),(0,0x80008000,0xffffffff),(0,1,7,0xffffffff),(0,255,0x12345678),(0,8)):
  yield Case(width,height,texture,crop,alpha,phase)
 for alias,width,height,phase in itertools.product((1,2,3),(0,8,513),(0,1,5),(0,8)):yield Case(width,height,0xfffffff8,1,0xabcdef80,phase,alias)
 for phase in (0,8):yield Case(8,0,0,0,255,phase,4)
def main():
 visited=set();count=0
 for c in cases():
  s,_=context(c);programs=streams(s);assert programs[0]==programs[1]==programs[2]==programs[3]
  runs=[verify(w,c,s=s)[0] for w in programs];assert state(runs[0])==state(runs[1])==state(runs[2])==state(runs[3]);visited.update(runs[0].visits);count+=1
  if count%4096==0:print(json.dumps(dict(guest_cases=count)),flush=True)
 reached=sorted((at-ENTRY)//4 for at in visited);assert reached==[i for i in range(182) if i!=124],set(range(182))-set(reached)
 prefixes=0
 for c in (Case(height=0),Case(width=0,height=1),Case(width=513,height=5),Case(alias=3,height=1),Case(alias=4,height=0)):
  programs=streams(context(c)[0]);done=verify(programs[0],c)[0]
  for cut in range(done.all_accesses):
   runs=[]
   for words in programs:
    m=Machine(words,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError('Expected access boundary did not fire')
    runs.append(m)
   assert all(state(m)==state(runs[0]) for m in runs);prefixes+=1
 faults=0
 for address in (SYMS['D_800BE620'],SYMS['D_800BE624'],OUTPUT,STACK-64+44):
  results=[]
  for words in streams(SYMS):
   m=Machine(words,Case());del m.memory[address]
   try:m.run()
   except Unmapped as error:results.append((error.args,state(m)));faults+=1
   else:raise AssertionError('Missing backing did not fault')
  assert all(r==results[0] for r in results)
 out=dict(function=p.FN,cases=count,executions=count*4,raw_words=182,retail_words=182,frame=64,raw_byte_exact=True,guards=0,insertions=0,omissions=0,reachable_words=181,unreachable_retained_indices=[124],all182_literal_words_and_bindings_equal=True,independent_full_RAM_frame_and_returned_cursor_checked=True,dimension_output_and_saved_slot_aliases_guest_only=True,guest_height_domain='0..9; oversized or nonterminating configurations not executed to return',literal_access_prefix_quadruples=prefixes,literal_backing_faults=faults,native_or_hardware_fault_semantics_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'guest-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
