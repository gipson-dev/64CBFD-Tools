"""Independent display-pass memory/cursor model with three bounded services."""
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,struct,re
from tools.experiments import game_view_actor_display_pass_151135c4_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
ENTRY=0x151135c4;OUTPUT=0x50000;MARK=0x70000;FRAME=80
SETUP=0x151733d8;LIGHTS=0x1515e544;DRAW=0x151137d4
COUNTS={SETUP:2,LIGHTS:5,DRAW:6}
SYMS=dict(D_800BE9C0=0x800be9c0,D_800D9BD0=0x800d9bd0,D_800D9E10=0x800d9e10,D_800D9E20=0x800d9e20,D_800D9E21=0x800d9e21,D_800DBEE8=0x800dbee8,D_80089240=0x80089240,D_80089250=0x80089250,D_800DBEF4=0x800dbef4,D_80089470=0x80089470,func_151733D8=SETUP,func_1515E544=LIGHTS,func_151137D4=DRAW)
U=lambda v:v&0xffffffff
H=lambda v:((v&65535)^32768)-32768
SAVES=[(16+i,0x20+4*i) for i in range(8)]+[(30,0x40),(31,0x44)]
@dataclass(frozen=True)
class Case:
 mode:int=1
 view:int=0
 count:int=2
 page:int=0
 pattern:int=0
 mutation:int=0
 phase:int=0
 alias:int=0
 real_setup:int=0

def context(c,s=None):
 s=dict(SYMS if s is None else s);out=OUTPUT
 if c.alias==1:s['D_800D9E20']=out+16;s['D_800D9E21']=out+17
 elif c.alias==2:s['D_800DBEF4']=out+16
 elif c.alias==3:out=STACK+c.phase-FRAME+8
 elif c.alias==5:s['D_800D9E10']=STACK+c.phase-FRAME+0x10-4*H(c.view)
 return s,out

def fixture(c,s,out):
 m={U(STACK+i):(i*17+165)&255 for i in range(-512,256)};m.update({U(out+i):(i*29+91)&255 for i in range(-32,4096)})
 for base,size in ((MARK,16),(0x30000,256),(0x32000,8192),(0x36000,8192),(0x3a000,1024)):m.update({base+i:(i*13+37)&255 for i in range(size)})
 for name,value,n in [('D_800BE9C0',c.page,1),('D_800D9E20',0x87,1),('D_800D9E21',0xe1,1),('D_800DBEF4',0x80300000,4)]:put(m,s[name],value,n)
 views=sorted(set((-2,-1,0,1,2,3,H(c.view))))
 for n,view in enumerate(views):
  cell=0x30000+16*n;first=0x32000+0x400*n;other=0x36000+0x400*n
  put(m,U(s['D_80089240']+4*view),cell);put(m,cell,first);put(m,cell+4,other)
  put(m,U(s['D_800DBEE8']+2*view),c.count,2);put(m,U(s['D_800D9E10']+4*view),0x13570000+view)
  for i in range(16):
   actor=(i*3+c.pattern)%64 if c.pattern<4 else (0,1,0x7fff,0xffff)[i%4]
   put(m,first+4*i,actor,2);put(m,first+4*i+2,(0,1,0x8000,0xffff)[(i+c.pattern)%4],2)
   put(m,other+4*i,(actor+5)&65535,2);put(m,other+4*i+2,0xa000+i,2)
  if c.alias==4 and view==H(c.view):put(m,cell,STACK+c.phase-FRAME+0x48)
 for page in range(256):
  cell=0x3a000+page*4;put(m,U(s['D_80089250']+4*page),cell);put(m,cell,0x81000000+page*0x10000)
 put(m,MARK,0);put(m,MARK+4,0)
 return m

def service(m,c,s,target,args,frame):
 stage={s['func_151733D8']:1,s['func_1515E544']:2,s['func_151137D4']:3}[target]
 if stage==1 and c.real_setup:
  put(m,U(frame+4),args[1]);return args[0]
 for i in range(4):put(m,U(frame+4*i),0xbeef0000+stage*0x100+i)
 put(m,MARK,0xfe000000+stage)
 if stage==1:put(m,MARK+4,0)
 ordinal=read(m,MARK+4)
 if stage==3:ordinal+=1;put(m,MARK+4,ordinal)
 view=H(read(m,U(frame+0x58)));count=U(s['D_800DBEE8']+2*view)
 if stage==1 and c.mutation&1:
  put(m,s['D_800BE9C0'],(c.page^1)&255,1);put(m,s['D_800D9E20'],0x19,1);put(m,s['D_800D9E21'],0x7f,1);put(m,U(s['D_800D9E10']+4*view),0xabcdef01)
 if stage==2 and c.mutation&2:put(m,count,3,2);put(m,s['D_800BE9C0'],(c.page^1)&255,1)
 if stage==2 and c.mutation&4:put(m,count,0,2)
 if stage==3 and ordinal==1:
  if c.mutation&8:put(m,count,0,2)
  if c.mutation&16:put(m,count,3,2)
  if c.mutation&32:
   cell=read(m,U(s['D_80089240']+4*view));put(m,cell,read(m,cell+4));put(m,s['D_800BE9C0'],(c.page^1)&255,1)
  if c.mutation&64:put(m,s['D_800DBEF4'],0x80500000)
 if c.mutation&128 and stage in (1,2):put(m,U(frame+0x58),1 if stage==1 else 0xffffffff)
 if c.mutation&256 and stage==3 and ordinal==1:put(m,U(frame+0x48),0x87654321);put(m,U(frame+0x58),0xffffffff)
 cursor=args[0];n=(2,1,2)[stage-1]
 for i in range(n):put(m,U(cursor+8*i),0xfe000000+stage*0x10000+i);put(m,U(cursor+8*i+4),U(sum(args[1:])))
 return U(cursor+8*n)

def reference(initial,args,registers,c,s,home=None):
 m=dict(initial);home=STACK+c.phase if home is None else home;frame=U(home-FRAME)
 for reg,offset in SAVES:put(m,U(frame+offset),registers[reg])
 put(m,U(home+8),args[2]);put(m,U(frame+0x48),16 if args[1] else 0)
 cursor=U(args[0]);calls=[]
 def invoke(target,a):
  calls.append((target,a));return service(m,c,s,target,a,frame)
 cursor=invoke(s['func_151733D8'],(cursor,0));view=H(read(m,U(home+8)))
 put(m,cursor,0xd9a3ffff);put(m,U(cursor+4),0);put(m,U(cursor+12),0x00020000);put(m,U(cursor+8),0xd9ffffff)
 setup=U(s['D_800D9BD0']+view*16+m[s['D_800BE9C0']]*8);shade=m[s['D_800D9E21']];light=m[s['D_800D9E20']];put(m,U(frame+0x10),setup);value=read(m,U(s['D_800D9E10']+4*view))
 cursor=invoke(s['func_1515E544'],(U(cursor+16),value,light,shade,setup))
 countptr=U(s['D_800DBEE8']+2*H(read(m,U(home+8))));root=U(s['D_80089240']+4*view);index=offset=0
 while index<read(m,countptr,2):
  assert index<16,'Bounded fixture loop exceeded its pair backing'
  cell=read(m,root);page=m[s['D_800BE9C0']];actors=read(m,s['D_800DBEF4']);pairs=read(m,cell);at=U(pairs+offset);actor=read(m,at,2);matrixcell=read(m,U(s['D_80089250']+4*page));parameter=read(m,U(at+2),2);flags=read(m,U(frame+0x48));matrices=read(m,matrixcell);drawview=U(H(read(m,U(home+8))))
  put(m,U(frame+0x10),parameter);put(m,U(frame+0x14),flags)
  cursor=invoke(s['func_151137D4'],(cursor,U(actor*0xa0+actors),U(actor*64+matrices),drawview,parameter,flags));index+=1;offset+=4
 put(m,cursor,0xda380003);put(m,U(cursor+4),s['D_80089470']);cursor=U(cursor+8)
 put(m,cursor,0xd9affdff);put(m,U(cursor+4),0);cursor=U(cursor+8)
 put(m,U(cursor+4),0x20000);put(m,cursor,0xd9ffffff);cursor=U(cursor+8)
 return m,cursor,calls

class Unmapped(AssertionError):pass
class Machine(FactoryOracle):
 def __init__(self,words,c,s=None,entry=ENTRY,initial=None,args=None,connected=None):
  self.s,self.output=context(c,s);a=(self.output,c.mode,c.view) if args is None else args
  if c.real_setup:
   original_setup=(0xafa50004,0x03e00008,0x00801025);connected=dict(connected or {});connected.update({self.s['func_151733D8']+4*i:w for i,w in enumerate(original_setup)})
  super().__init__(words,fixture(c,self.s,self.output) if initial is None else initial,c,entry=entry,s=self.s,arguments=a,connected=connected)
  self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:];self.hi,self.lo=0x89abcdef,0x76543210
 def get(self,a,n):
  if any(U(a+i) not in self.memory for i in range(n)):raise Unmapped(('read',hex(a),n))
  return super().get(a,n)
 def put(self,a,v,n):
  if hasattr(self,'memory') and any(U(a+i) not in self.memory for i in range(n)):raise Unmapped(('write',hex(a),n))
  return super().put(a,v,n)
 def record_call(self,target):
  counts={self.s['func_151733D8']:2,self.s['func_1515E544']:5,self.s['func_151137D4']:6};assert target in counts,('Unbounded display-pass helper',hex(target));a=tuple(U(v) for v in self.arguments(counts[target]));self.calls.append((target,a));self.events.append(('CALL',target,a))
 def hook(self,target):
  value=service(self.memory,self.case,self.s,target,self.calls[-1][1],self.r[29])
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa6000000+i for i in range(20)];self.hi,self.lo=0x87654321,0x12345678;self.r[2]=value

def bound(blob,refs,s,entry=ENTRY):
 words=list(struct.unpack('>%dI'%(len(blob)//4),blob))
 for at,rows in refs.items():
  assert len(rows)==1;kind,name=rows[0];value=s[name];word=words[at//4]
  if kind=='R_MIPS_HI16':word=word&0xffff0000|((value+0x8000)>>16&65535)
  elif kind=='R_MIPS_LO16':word=word&0xffff0000|value&65535
  else:assert kind=='R_MIPS_26' and (entry+at+4)&0xf0000000==value&0xf0000000;word=word&0xfc000000|value>>2&0x3ffffff
  words[at//4]=word
 return words
@lru_cache(maxsize=32)
def _streams(items):return [bound(*p.payload(p.O/n,p.FN),dict(items)) for n in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def streams(s):return _streams(tuple(sorted(s.items())))
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.trace,m.current_pc,m.delay_of,m.all_accesses,getattr(m,'dispatched_word',None)
def observable(m):return m.memory,m.r[2],m.r[16:24],m.r[28:],m.f[20:],m.calls
def terminal(m):return observable(m)
def verify(words,c,s=None,entry=ENTRY):
 m=Machine(words,c,s,entry);want,cursor,calls=reference(m.initial,(m.output,c.mode,c.view),m.initial_regs,c,m.s)
 try:m.run()
 except AssertionError as error:
  # This explicit output/frame alias overwrites the saved return address.
  # Qualify the modeled escape rather than describing it as a normal return.
  assert c.alias==3 and error.args==(('unowned jump',read(want,STACK+c.phase-FRAME+0x44)),),('Unexpected display-pass control escape',c,error.args)
  m.alias_return_escape=True
 assert (m.memory,m.r[2],m.calls)==(want,cursor,calls),('Independent display-pass RAM/cursor/helpers',c,[hex(a) for a in want if m.memory.get(a)!=want[a]][:12],hex(m.r[2]),hex(cursor),m.calls,calls)
 for reg,offset in SAVES:assert m.r[reg]==read(want,STACK+c.phase-FRAME+offset)
 assert m.r[29]==STACK+c.phase and m.r[28]==m.initial_regs[28] and m.f[20:]==m.initial_fprs[20:]
 return m

def cases():
 for mode,view,count,page,pattern,phase in itertools.product((0,1,0x80000000,0xffffffff),(0,1,0x12340000,0xffff0001),(0,1,2,4),(0,1),(0,3),(0,8)):yield Case(mode=mode,view=view,count=count,page=page,pattern=pattern,phase=phase)
 for view,page,count,mutation,phase in itertools.product((-2,-1,0,1,3),(0,1,127,255),(0,1,4),(1,2,4,8,16,32,64,127,128,256),(0,8)):yield Case(view=view,page=page,count=count,mutation=mutation,phase=phase)
 for count,mutation in ((65535,8),(0,2),(1,16),(65535,4)):yield Case(count=count,mutation=mutation)
 for view,pattern in itertools.product((-32768,32767,0xffff8000),(4,5)):yield Case(view=view,pattern=pattern,count=2)
 for alias,mode,phase in itertools.product(range(1,6),(0,1),(0,8)):yield Case(alias=alias,mode=mode,count=1,phase=phase,mutation=8)
 for mode,view,count,mutation,phase in itertools.product((0,1),(0,1),(0,1,4),(0,8,32),(0,8)):yield Case(mode=mode,view=view,count=count,mutation=mutation,phase=phase,real_setup=1)

def main():
 text=(p.B/'conker/asm/1A0790.s').read_text().split('glabel func_151733D8\n',1)[1].split('endlabel func_151733D8',1)[0]
 assert tuple(int(w,16) for w in re.findall(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]+)\s+\*/',text))==(0xafa50004,0x03e00008,0x00801025)
 visited=set();count=0
 for c in cases():
  s,_=context(c);programs=streams(s);runs=[verify(w,c,s) for w in programs];assert programs[0]==programs[2]==programs[3] and all(observable(m)==observable(runs[0]) for m in runs);visited.update(at for at in runs[0].visits if ENTRY<=at<ENTRY+528);count+=1
  if count%512==0:print(json.dumps(dict(guest_cases=count)),flush=True)
 assert visited==set(range(ENTRY,ENTRY+528,4));prefixes=raw_prefixes=faults=0
 for c in (Case(count=0),Case(count=2,mutation=127),Case(count=1,mutation=256),Case(alias=1,count=1),Case(alias=3,count=1),Case(alias=5,count=1)):
  programs=streams(context(c)[0]);done=verify(programs[0],c)
  for cut in range(done.all_accesses):
   runs=[]
   for words in programs:
    m=Machine(words,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError('Expected display-pass access boundary')
    runs.append(m)
   assert state(runs[0])==state(runs[2])==state(runs[3]);assert (runs[0].memory,runs[0].calls,runs[0].trace)==(runs[1].memory,runs[1].calls,runs[1].trace);prefixes+=1;raw_prefixes+=1
 root_cell=read(fixture(Case(),SYMS,OUTPUT),SYMS['D_80089240'])
 for address in (SYMS['D_800BE9C0'],SYMS['D_800DBEE8'],OUTPUT+16,root_cell,STACK-80+0x44):
  runs=[]
  for words in (streams(SYMS)[i] for i in (0,2,3)):
   m=Machine(words,Case());del m.memory[address]
   try:m.run()
   except Unmapped as error:runs.append((error.args,state(m)));faults+=1
   else:raise AssertionError('Missing display-pass backing did not fault')
  assert all(r==runs[0] for r in runs)
 out=dict(function=p.FN,cases=count,executions=count*4,raw_words=132,frame=80,raw_byte_exact=False,guards=9,reachable_body_words=132,full_RAM_frame_cursor_and_helper_arguments_checked=True,helper_effects_and_full_caller_saved_clobbers=True,all23_bindings_and_original_linked_words_qualified=True,original_three_word_identity_setup_pinned_and_connected=True,aliases_guest_only=True,output_frame_alias_saved_RA_escape_explicitly_modeled=True,original_and_both_padded_literal_prefix_triples=prefixes,raw_memory_call_access_prefixes=raw_prefixes,literal_backing_faults=faults,raw_CPU_fault_state_identity_not_claimed=True,full_helper_native_hardware_and_rendering_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'guest-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
