"""Independent HUD-list model and emitted-code execution with real text/color helpers."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_hud_text_list_151eb96c_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
ENTRY,COLOR,TEXT,DECODE=0x151EB96C,0x1504332C,0x15042D94,0x15042ECC
A,B,STR,MARK=0x50000,0x90000,0x110000,0x130000
SYMS={n:r[1] for _,n,r,_ in symbol_rows((p.B/'conker/build/conker.us.elf').read_bytes()) if n}
INDEX,TIMER,TABLE=(SYMS[n] for n in ('D_800E0A80','D_800E0A90','D_800E0BD8'))
U=lambda x:x&0xffffffff
S=lambda x:((x&0xffffffff)^0x80000000)-0x80000000
H=lambda x:((x&65535)^32768)-32768
TIMES=(-2147483648,-65537,-8193,-1,0,1,63,64,359,360,361,400,424,425,426,8191,8192,16383,16384,2147483647)
class Mismatch(AssertionError):pass
class Unmapped(AssertionError):pass
@dataclass(frozen=True)
class Case:
 index:int=0;rows:int=1;timer:int=0;mode:int=0;connected:int=0;phase:int=0;seed:int=0
 @property
 def commands(self):return U(0x60123400+self.seed*8)
def cases():
 for i,(index,rows,timer,mode,connected) in enumerate(itertools.product((0,1,32767),(0,1,2,13,14,15,31),TIMES,range(4),range(2))):
  yield Case(index,rows,timer,mode,connected,(i%2)*8,i%7)
 for index in (-32768,-1):
  for connected in range(2):yield Case(index,31,2147483647,3,connected)
def data(m,a,n):return bytes(m[a+i] for i in range(n))
def public(m):return {a:b for a,b in m.items() if not STACK-2048<=a<STACK+2304}
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-2048,2304)}
 for base,size in ((INDEX,2),(TIMER,4),(TABLE,4),(MARK,16),(0x800CBD60,24)):
  m.update({base+i:(i*29+c.seed*11+0x5a)&255 for i in range(size)})
 put(m,INDEX,c.index,2);put(m,TIMER,c.timer);put(m,TABLE,A)
 for table,start,count,tag in ((A,c.index,c.rows,0),(B,H(c.index+1),max(0,c.rows-1),1)):
  for j in range(count+1):
   at=STR+tag*0x10000+j*16;put(m,table+4*H(start+j),at)
   m.update({at+k:((65+j+tag+k)%26)+65 for k in range(16)})
   m[at]=42 if j==count else 65+j%26
 return m
def effect(m,c,target,ordinal,home):
 if target==COLOR and ordinal==1 and c.mode==1 and not c.connected:
  put(m,INDEX,H(c.index+1),2);put(m,TABLE,B)
 if target==TEXT and ordinal==1:
  if c.mode==2:put(m,INDEX,-123,2);put(m,TABLE,B)
  if c.mode==3:put(m,home,0x76543210)
 if target==TEXT:put(m,MARK,0x13579bdf^ordinal)
def service(m,c,t,args,ordinal,home):
 if t==COLOR:
  for i,v in enumerate(args):m[0x800CBD60+i]=v&255
 else:
  put(m,0x800CBD70,args[0],2);put(m,0x800CBD72,args[1],2);m[0x800CBD74]=args[2]&255
 effect(m,c,t,ordinal,home)
def reference(initial,c,home=None,commands=None):
 m=dict(initial);calls=[];home=STACK+c.phase if home is None else home
 commands=c.commands if commands is None else commands
 if H(read(m,INDEX,2))<0:return m,calls,commands
 timer=S(read(m,TIMER))
 if timer<360:alpha=min(H(U(timer)*4),255)&255
 else:alpha=max(0,min(H(U(425-timer)*4),255))&255
 index=H(read(m,INDEX,2));rows=0;table=read(m,TABLE)
 while m[read(m,table+index*4)]!=42:
  rows+=1;index=H(index+1);assert rows<=65535
 spacing=11 if rows>=14 else 17
 ordinal={COLOR:0,TEXT:0}
 def call(t,*args):
  args=tuple(map(U,args));ordinal[t]+=1;calls.append((t,args));service(m,c,t,args,ordinal[t],home)
 call(COLOR,255,0,0,alpha)
 index=H(read(m,INDEX,2));y=(208-rows*spacing)>>1;initial_y=y
 while True:
  text=read(m,read(m,TABLE)+4*index)
  if m[text]==42:break
  call(TEXT,148,y,1,text);call(COLOR,255,255,255,alpha)
  if y==initial_y:y=S(U(y+12))
  index=H(index+1);y=S(U(y+spacing));assert ordinal[TEXT]<=100
 result=0x76543210 if c.mode==3 and ordinal[TEXT] else commands
 return m,calls,result
def helper_code():
 out={}
 for entry,name in ((COLOR,'func_1504332C'),(TEXT,'func_15042D94')):
  blob=(p.O/('original-helper-'+name+'.bin')).read_bytes()
  out.update(zip(range(entry,entry+len(blob),4),struct.unpack('>%dI'%(len(blob)//4),blob)))
 return out
class Machine(FactoryOracle):
 def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None):
  self.c=c;self.root_calls=[];self.text_payloads=[];self.decoder_payloads=[];self.counts={COLOR:0,TEXT:0,DECODE:0}
  code=helper_code() if c.connected else {}
  if connected:code.update(connected)
  super().__init__(words,fixture(c) if memory is None else memory,c,entry=entry,s=SYMS,
   arguments=(c.commands,) if arguments is None else arguments,connected=code)
  self.counts={COLOR:0,TEXT:0,DECODE:0}
  self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:]
 def get(self,a,n):
  if hasattr(self,'memory') and any(a+i not in self.memory for i in range(n)):raise Unmapped(('read',hex(a),n))
  return super().get(a,n)
 def put(self,a,v,n):
  if hasattr(self,'memory') and any(a+i not in self.memory for i in range(n)):raise Unmapped(('write',hex(a),n))
  return super().put(a,v,n)
 def record_call(self,t):
  assert t in self.counts,('Unexpected service',hex(t));args=tuple(map(U,self.arguments(2 if t==DECODE else 4)))
  self.counts[t]+=1;self.calls.append((t,args));self.events.append(('CALL',t,args))
  if t!=DECODE:self.root_calls.append((t,args))
  if t==TEXT:
   self.text_payloads.append((args[3],tuple(read(self.memory,self.r[29]+16+4*i) for i in range(16))))
  if t==DECODE:
   observed=(args[0],tuple(read(self.memory,args[1]+4*i) for i in range(16)))
   assert observed==self.text_payloads[-1],('Actual helper changed 16-word payload',observed,self.text_payloads[-1])
   self.decoder_payloads.append(observed)
 def hook(self,t):
  args=self.calls[-1][1]
  if t==DECODE:
   effect(self.memory,self.c,TEXT,self.counts[DECODE],self.target_home)
  else:service(self.memory,self.c,t,args,self.counts[t],self.target_home)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0x87654321,0x12345678
def streams():return [bound_blob(*p.payload(p.O/n,p.FN),SYMS) for n in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def state(m):return (m.r,m.f,m.memory,m.trace,m.calls,m.hi,m.lo,m.current_pc,m.delay_of,getattr(m,'dispatched_word',None),m.text_payloads,m.decoder_payloads)
def observable(m):return (public(m.memory),m.r[2],m.r[16:24],m.r[28:],m.f[20:],m.root_calls,m.text_payloads,m.decoder_payloads)
def verify(words,c):
 m=Machine(words,c,entry=ENTRY).run();expected,calls,result=reference(m.initial,c)
 if m.root_calls!=calls:raise Mismatch(('service sequence',c,m.root_calls,calls))
 if public(m.memory)!=public(expected):raise Mismatch(('public memory',c,[hex(a) for a in public(expected) if m.memory.get(a)!=expected[a]][:20]))
 if m.r[2]!=result:raise Mismatch(('Gfx return',c,hex(m.r[2]),hex(result)))
 if c.connected:assert len(m.decoder_payloads)==len(m.text_payloads)
 assert m.r[16:24]==m.initial_regs[16:24] and m.r[28:]==m.initial_regs[28:] and m.f[20:]==m.initial_fprs[20:]
 return m
def main():
 programs=streams();assert programs[0]==programs[2]==programs[3] and programs[1]!=programs[0]
 assert struct.pack('>121I',*programs[0])==(p.O/'original-target.bin').read_bytes()
 corpus=list(cases());seen=set();count=0;helper_words=set();payloads=0
 for c in corpus:
  first=verify(programs[0],c);seen.update(first.visits);payloads+=len(first.decoder_payloads)
  for words in programs[1:]:assert observable(verify(words,c))==observable(first)
  count+=1
  if count%512==0:print(json.dumps(dict(guest_cases_completed=count)),flush=True)
 controls=[]
 for label,index,wrong in [('negative_gate',14,0x04A00003),('fade_rise_cap',30,0x240800FE),('fade_end',32,0x241801AA),
  ('spacing_threshold',65,programs[0][65]^1),('short_spacing',70,0x24150010),('text_x',88,0x24040095),
  ('first_gap',99,0x2610000D),('cursor_step',98,0x26310002)]:
  bad=programs[0][:];assert bad[index]!=wrong;bad[index]=wrong
  for c in corpus:
   try:verify(bad,c)
   except (Mismatch,Unmapped):controls.append(dict(label=label,index=index,case=vars(c)));break
  else:raise AssertionError(('ineffective mutation',label))
 cuts=0
 for c in (Case(index=-1),Case(rows=0),Case(index=32767,rows=2,timer=-1,mode=2,connected=1)):
  full=Machine(programs[0],c).run()
  for cut in range(full.all_accesses):
   runs=[]
   for words in (programs[0],programs[2],programs[3]):
    m=Machine(words,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError(('unfired cut',cut))
    runs.append(m)
   assert all(state(m)==state(runs[0]) for m in runs);cuts+=1
 target_seen=seen&set(range(ENTRY,ENTRY+484,4));assert len(target_seen)==121
 report=dict(function=p.FN,cases=count,executions=count*4,streams=4,target_words_visited=len(target_seen),
  actual_color_helper_words_visited=len(seen&set(range(COLOR,COLOR+88,4))),actual_text_helper_words_visited=len(seen&set(range(TEXT,TEXT+168,4))),
  actual_text_decoder_calls_and_16word_payloads=payloads,actual_decoder_body_executed=False,
  raw_and_padded_public_RAM_arguments_returns_and_private_payloads_equal=True,literal_padded_fault_prefix_triples=cuts,
  timer_boundary_values=list(TIMES),signed16_cursor_wrap=True,helper_global_reload_mutations=True,
  incoming_home_mutations_are_guest_only=True,semantic_negative_controls=controls,source_installed=False,matching_credit=0)
 (p.O/'guest-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
