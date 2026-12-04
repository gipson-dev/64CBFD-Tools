"""Independent tiled-command model, full RAM/frame/cursor and literal prefixes."""
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_framebuffer_tile_blit_151d5e90_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
ENTRY=0x151d5e90;OUTPUT=0x50000;FRAME=152
SYMS=dict(D_800BE620=0x800be620,D_800BE624=0x800be624)
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
SAVES=[(20,24),(31,44),(30,40),(23,36),(22,32),(21,28),(19,20),(18,16),(17,12),(16,8)]
@dataclass(frozen=True)
class Case:
 width:int=129
 height:int=17
 texture:int=0x80008000
 unused0:int=0
 unused1:int=1
 phase:int=0
 alias:int=0
def context(c,s=None):
 s=dict(SYMS if s is None else s);output=OUTPUT
 if c.alias==1:s['D_800BE620']=output
 elif c.alias==2:s['D_800BE624']=output+4
 elif c.alias==3:output=s['D_800BE620']
 elif c.alias==4:output=STACK+c.phase-FRAME+56
 elif c.alias==5:output=STACK+c.phase+4
 elif c.alias==6:output=STACK+c.phase-FRAME+128
 return s,output
def fixture(c,s,output):
 m={STACK+i:(i*17+165)&255 for i in range(-512,256)};m.update({U(output+i):(i*29+91)&255 for i in range(-32,8192)})
 put(m,s['D_800BE620'],c.width);put(m,s['D_800BE624'],c.height);return m
def reference(initial,args,registers,s,home=None):
 m=dict(initial);home=STACK if home is None else home;frame=U(home-FRAME)
 for reg,offset in SAVES:put(m,U(frame+offset),registers[reg])
 for i in (1,2,3):put(m,U(home+4*i),args[i])
 width=read(m,s['D_800BE620']);height=read(m,s['D_800BE624']);cursor=U(args[0]);writes=[]
 def emit(a,b,reverse=False):
  nonlocal cursor
  a,b=U(a),U(b)
  for at,v in ((cursor+4,b),(cursor,a)) if reverse else ((cursor,a),(cursor+4,b)):put(m,U(at),v)
  writes.append((cursor,a,b));cursor=U(cursor+8)
 def emit_image(a):
  nonlocal cursor
  put(m,cursor,a);texture=read(m,U(home+4));put(m,U(cursor+4),texture);writes.append((cursor,U(a),texture));cursor=U(cursor+8)
 emit(0xe7000000,0);emit(0xfcffffff,0xfffcf279);emit(0xef000cff,0x0f0a4000);emit(0xd9000000,0);emit(0xd7000002,0xffffffff,True)
 y=0;rows=16;tiles=0
 while y<height:
  end=U(y+rows)
  if height<end:rows=U(height-y);end=U(y+rows)
  x=0;columns=128
  if width:
   # These cached fields are formed before the original spill stores.
   image=0xfd100000|((width-1)&4095);top=(y*4)&4095;bottom=(end*4)&4095;lastrow=((end-1)*4)&4095;t=(y*32)&65535
   put(m,U(frame+132),rows);put(m,U(frame+140),height);put(m,U(frame+52),end)
   while x<width:
    right=U(x+columns)
    if width<right:columns=U(width-x);right=U(x+columns)
    line=((U(U(U(right-1)-x)*2+9)>>3)&511)<<9;left=(x*4)&4095;last=((right-1)*4)&4095;rightfield=(right*4)&4095
    # The texture argument is deliberately reloaded from its incoming home.
    emit_image(image);emit(0xf5100000|line,0x07000000);emit(0xe6000000,0)
    emit(0xf4000000|(left<<12)|top,0x07000000|(last<<12)|lastrow);emit(0xe7000000,0)
    emit(0xf5100000|line,0);emit(0xf2000000|(left<<12)|top,(last<<12)|lastrow,True)
    emit(0xe4000000|(rightfield<<12)|bottom,(left<<12)|top,True)
    emit(0xe1000000,U(x<<21)|t);emit(0xf1000000,0x04000400);emit(0xe7000000,0)
    x=right;tiles+=1;assert tiles<=64,'Independent model escaped bounded tile domain'
   end=read(m,U(frame+52));rows=read(m,U(frame+132));height=read(m,U(frame+140))
  y=end
 emit(0xef080c3f,0x0f0a4000);return m,cursor,writes
class Unmapped(AssertionError):pass
class Machine(FactoryOracle):
 def __init__(self,words,c,s=None,entry=ENTRY,initial=None,args=None,connected=None):
  self.s,self.output=context(c,s);a=(self.output,U(c.texture),U(c.unused0),U(c.unused1)) if args is None else args
  super().__init__(words,fixture(c,self.s,self.output) if initial is None else initial,c,entry=entry,s=self.s,arguments=a,connected=connected)
  self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:];self.initial_hi_lo=(0x89abcdef,0x76543210);self.hi,self.lo=self.initial_hi_lo
 def get(self,a,n):
  if any(U(a+i) not in self.memory for i in range(n)):raise Unmapped(('read',hex(a),n))
  return super().get(a,n)
 def put(self,a,v,n):
  if hasattr(self,'memory') and any(U(a+i) not in self.memory for i in range(n)):raise Unmapped(('write',hex(a),n))
  return super().put(a,v,n)
 def record_call(self,t):raise AssertionError(('Unexpected leaf helper',hex(t)))
 def hook(self,t):raise AssertionError(('Unbounded leaf helper',hex(t)))
def bound(blob,refs,s):
 words=list(struct.unpack('>%dI'%(len(blob)//4),blob))
 for at,rows in refs.items():
  assert len(rows)==1;kind,name=rows[0];v=s[name];assert kind in ('R_MIPS_HI16','R_MIPS_LO16');words[at//4]=(words[at//4]&0xffff0000)|(((v+0x8000)>>16)&65535 if kind=='R_MIPS_HI16' else v&65535)
 return words
@lru_cache(maxsize=64)
def _streams(items):return [bound(*p.payload(p.O/name,p.FN),dict(items)) for name in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def streams(s):return _streams(tuple(sorted(s.items())))
def verify(words,c,s=None,entry=ENTRY):
 m=Machine(words,c,s,entry).run();args=(m.output,U(c.texture),U(c.unused0),U(c.unused1));want,cursor,writes=reference(m.initial,args,m.initial_regs,m.s,STACK+c.phase)
 assert (m.memory,m.r[2])==(want,cursor),('Independent RAM/frame/cursor',c,[hex(a) for a in want if m.memory.get(a)!=want[a]][:12],hex(m.r[2]),hex(cursor))
 for reg,offset in SAVES:assert m.r[reg]==read(want,STACK+c.phase-FRAME+offset)
 assert m.r[29]==STACK+c.phase and m.r[28]==m.initial_regs[28] and m.f==m.initial_fprs and (m.hi,m.lo)==m.initial_hi_lo and not m.calls
 return m,writes
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.current_pc,m.delay_of,m.all_accesses,getattr(m,'dispatched_word',None)
def terminal(m):return m.memory,m.r,m.f,m.hi,m.lo,m.calls
def cases():
 for width,height,texture,unused,phase in itertools.product((0,1,2,127,128,129,255,256,257),(0,1,15,16,17,31,32,33),(0,0x80008000,0xffffffff),(0,0xabcdef01),(0,8)):yield Case(width,height,texture,unused,U(~unused),phase)
 for width,phase in itertools.product((0x3fffffff,0x7fffffff,0x80000000,0xffffffff),(0,8)):yield Case(width,0,0xffffffff,0x80000000,1,phase)
 for alias,width,height,phase in itertools.product((1,2,3),(0,1,129),(0,1,17),(0,8)):yield Case(width,height,0x80000000,3,4,phase,alias)
 for phase in (0,8):yield Case(129,0,0,0xffffffff,0,phase,4)
 for alias,width,height,phase in itertools.product((5,6),(1,129),(1,17),(0,8)):yield Case(width,height,0x80008000,0x87654321,4,phase,alias)
def main():
 visited=set();count=0
 for c in cases():
  s,_=context(c);programs=streams(s);assert programs[0]==programs[2]==programs[3];runs=[verify(w,c,s=s)[0] for w in programs]
  assert all(terminal(m)==terminal(runs[0]) for m in runs) and state(runs[0])==state(runs[2])==state(runs[3]);visited.update(runs[0].visits);count+=1
  if count%512==0:print(json.dumps(dict(guest_cases=count)),flush=True)
 assert visited==set(range(ENTRY,ENTRY+800,4)),[hex(v) for v in set(range(ENTRY,ENTRY+800,4))-visited]
 prefixes=0
 for c in (Case(height=0),Case(width=0,height=17),Case(width=129,height=17),Case(width=1,height=1,alias=3),Case(height=0,alias=4),Case(width=1,height=1,alias=5),Case(width=1,height=1,alias=6)):
  allprograms=streams(context(c)[0]);programs=[allprograms[i] for i in (0,2,3)];done=verify(programs[0],c)[0]
  for cut in range(done.all_accesses):
   runs=[]
   for words in programs:
    m=Machine(words,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError('Expected literal access boundary')
    runs.append(m)
   assert all(state(m)==state(runs[0]) for m in runs);prefixes+=1
 faults=0
 for address in (SYMS['D_800BE620'],SYMS['D_800BE624'],OUTPUT,STACK-FRAME+44):
  result=[]
  for index in (0,2,3):
   m=Machine(streams(SYMS)[index],Case());del m.memory[address]
   try:m.run()
   except Unmapped as error:result.append((error.args,state(m)));faults+=1
   else:raise AssertionError('Missing backing did not fault')
  assert all(v==result[0] for v in result)
 out=dict(function=p.FN,cases=count,executions=count*4,raw_words=200,retail_words=200,frame=152,raw_byte_exact=False,guards=2,insertions=0,omissions=0,reachable_words=200,all200_padded_literal_words_and_bindings_equal=True,full_RAM_frame_argument_homes_and_returned_cursor_checked=True,raw_and_retail_terminal_states_equal=True,adjacent_disjoint_stack_store_swap=True,dimension_output_stack_aliases_guest_only=True,full_return_domain='widths0..257/heights0..33 tile boundaries; huge widths with height0 only; oversized or wrapping loops not executed to return',literal_access_prefix_triples=prefixes,literal_backing_faults=faults,raw_fault_or_access_order_and_hardware_semantics_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'guest-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
