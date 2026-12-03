"""N193 guest memory, eight physical arguments and real caller continuation."""
from dataclasses import dataclass,replace
import itertools,math,struct
from tools.experiments import game_resource_slot_activity_1517de5c_compile as q
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
U=q.U;S=q.S;ENTRY=q.ENTRY;HELPER=0x1517bbac
DEST=0x800dd478;SLOTS=0x800dda90;COUNT=0x800ddd20;ACTOR=0x800cc2d0;VIEWPTR=0x800dbff0
VIEW=0x60000;OTHER=0x62000
REGIONS=((DEST,1800),(COUNT,4),(ACTOR,0x32c),(VIEWPTR,4),(VIEW,0x9a0),(OTHER,0x9a0))
@dataclass(frozen=True)
class Case:
 gate:int=1;pattern:int=0;state:int=0;mode:int=0;seed:int=0;phase:int=0;float_case:int=0
FLOATS=(0.,-0.,1.75,-1.75,32768.75,-65537.5,2147483520.,-2147483648.,1.e-40,-1.e-40,1234567.875)
ANGLES=(0,0x80000000,0x3fc00000,0xbf800000,0x7f800000,0xff800000,0x7fc12345,0x00000001)
def digest(m):
 h=2166136261
 for base,n in REGIONS:
  for p in range(base-4,base+n+4):h=U((h^m[p])*16777619)
 return h
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-256,512)}
 for base,n in REGIONS:m.update({base+j:(j*29+c.seed*11+90)&255 for j in range(-4,n+4)})
 for i in range(15):
  destination=(0,0x12348001,0x80000000,0xffffffff)[(i+c.pattern)%4]
  put(m,DEST+104*i,destination);put(m,SLOTS+16*i+8,(0x90000000+4*i) if (i+c.seed)%3 else 0)
  m[SLOTS+16*i+12]=(c.state+i*17)&255
 put(m,COUNT,c.gate);put(m,VIEWPTR,VIEW)
 for i in range(3):put(m,ACTOR+20+4*i,bits(FLOATS[(c.float_case+i)%len(FLOATS)]))
 for base in (VIEW,OTHER):
  for i in range(3):put(m,base+0x2f8+4*i,bits(FLOATS[(c.float_case+i+3)%len(FLOATS)]))
  put(m,base+0x380,ANGLES[c.float_case%len(ANGLES)])
 return m
def public(m):return {a:b for a,b in m.items() if not STACK-256<=a<STACK+512}
def arguments(m):
 camera=read(m,VIEWPTR)
 return tuple(U(math.trunc(floating(read(m,ACTOR+20+4*i)))) for i in range(3))+(1500,read(m,camera+0x380))+tuple(U(math.trunc(floating(read(m,camera+0x2f8+4*i)))) for i in range(3))
def provider(m,c):
 if c.mode&1:
  for i in range(15):m[SLOTS+16*i+12]=(0,c.state,1,128,255)[(i+c.pattern)%5]
 if c.mode&2:
  for i in range(15):
   put(m,DEST+104*i,0 if (i+c.seed)%3==0 else 0xa0000001+8*i)
   put(m,SLOTS+16*i+8,0xb0000003+4*i)
 if c.mode&4:
  put(m,COUNT,0);put(m,VIEWPTR,OTHER)
  for i in range(3):put(m,ACTOR+20+4*i,bits(float(i+12345)))
  put(m,VIEW+0x380,0xffc54321)
 if c.mode&8:
  for i in range(15):
   m[SLOTS+16*i+13]^=0xa5;m[DEST+104*i+4]^=0x5a
def reference(initial,c):
 m=dict(initial);calls=[];observations=[]
 if read(m,COUNT):
  for i in range(15):m[SLOTS+16*i+12]=0
  calls.append((HELPER,arguments(m)));observations.append(digest(m));provider(m,c)
  for i in range(15):
   if read(m,DEST+104*i) and m[SLOTS+16*i+12]==0:put(m,DEST+104*i,0);put(m,SLOTS+16*i+8,0)
 return m,calls,observations
class Oracle(FactoryOracle):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=(0x12340001,0x81234567,0xaabbccdd,0xdeadbeef))
  self.c=c;self.observations=[];self.visits=set()
 def execute(self,w):
  self.visits.add(self.current_pc)
  if w>>26==17 and (w>>21&31)==16 and w&63==13:
   value=floating(self.f[w>>11&31]);assert math.isfinite(value) and -2147483648<=value<2147483648
   self.f[w>>6&31]=U(math.trunc(value));return
  super().execute(w)
 def record_call(self,t):
  assert t in (ENTRY,HELPER),hex(t)
  args=tuple(map(U,self.arguments(8))) if t==HELPER else ()
  self.calls.append((t,args));self.events.append(('CALL',t,args))
  if t==HELPER:self.observations.append(digest(self.memory))
 def hook(self,t):
  assert t==HELPER;provider(self.memory,self.c)
  for i in range(8):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
def streams():
 out=[('original',struct.unpack('>128I',(q.O/'original-func_1517DE5C.bin').read_bytes()))]
 for label in ('selected','selected-generic','selected-generated'):
  blob,refs=q.payload(q.O/(label+'-owner.o'),q.FN);out.append((label,tuple(q.bound_blob(blob,refs,q.symbols()))))
 assert out[0][1]==out[2][1]==out[3][1];return out
def corpus():
 for value in range(256):yield Case(gate=(1,0x80000000,0xffffffff,0x100)[value%4],pattern=value%4,state=value,mode=value%16,seed=value%16,phase=(value&1)*8,float_case=value%len(FLOATS))
 for gate,pattern,mode in itertools.product((0,1,0x100,0x10000,0x80000000,0xffffffff),range(4),range(16)):
  yield Case(gate,pattern,(0,1,128,255)[pattern],mode,(mode+pattern)&15,(pattern&1)*8,(mode+pattern)%len(FLOATS))
 for index in range(len(FLOATS)):yield Case(1,3,255,15,7,8,index)
def full(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.current_pc,m.delay_of,m.all_accesses
def visible(m):return public(m.memory),tuple(m.r[i] for i in (*range(16,24),28,29,30,31)),m.f[20:],m.calls,m.observations
def caller(words,c,disabled):
 rom=(q.R/'conker/conker.us.bin').read_bytes();m=fixture(c);m[0x800be616]=disabled
 window=struct.unpack_from('>6I',rom,0x1a1f08);code=dict(zip(range(ENTRY,ENTRY+512,4),words));code.update({0x15174a70:0,0x15174a78:0})
 oracle=Oracle(window,m,c,entry=0x15174a58,connected=code);oracle.end=None
 class Code(WindowCode):
  def __getitem__(self,pc):
   if pc in self.ends:self.owner.end=pc
   return super().__getitem__(pc)
 oracle.code=Code(oracle.code,oracle);oracle.code.ends=(0x15174a70,0x15174a78)
 try:oracle.run()
 except WindowBoundary:pass
 else:raise AssertionError('Caller did not reach continuation')
 expected,calls,observations=reference(m,c) if not disabled else (m,[],[])
 assert oracle.end==(0x15174a78 if disabled else 0x15174a70)
 assert oracle.calls==([] if disabled else [(ENTRY,())]+calls) and oracle.observations==observations and public(oracle.memory)==public(expected)
 assert oracle.r[29]==STACK+c.phase and (disabled or oracle.r[31]==0x15174a70)
 return oracle
def helper_execution():
 data,refs=q.payload(q.O/'selected-owner.o',q.HELPER);assert not refs;words=struct.unpack('>7I',data);n=0
 for phase,seed in itertools.product((0,8),range(16)):
  c=Case(seed=seed,phase=phase);initial=fixture(c);m=Oracle(words,initial,c,entry=HELPER);saved=m.r[:];m.run();expected=dict(initial)
  for i in range(4):put(expected,STACK+phase+4*i,saved[4+i])
  assert m.memory==expected and m.r[2]==0 and all(m.r[r]==saved[r] for r in range(32) if r!=2) and not m.calls;n+=1
 return n
def main():
 ss=streams();coverage=[set() for _ in ss];count=0
 for c in corpus():
  initial=fixture(c);expected,calls,observations=reference(initial,c);models=[]
  for j,(label,words) in enumerate(ss):
   m=Oracle(words,initial,c);saved=m.r[:];sf=m.f[:];m.run()
   assert public(m.memory)==public(expected) and m.calls==calls and m.observations==observations,(count,c,label,m.calls,calls)
   assert all(m.r[i]==saved[i] for i in (*range(16,24),28,29,30,31)) and m.f[20:]==sf[20:]
   coverage[j]|={pc for pc in m.visits if ENTRY<=pc<ENTRY+512};models.append(m)
  assert all(visible(m)==visible(models[0]) for m in models[1:]);assert full(models[0])==full(models[2])==full(models[3]);count+=1
  if count%256==0:print('guest cases',count,flush=True)
 connected=0
 for gate,mode,phase,disabled in itertools.product((0,1,0x80000000),(0,15),(0,8),(0,1,255)):
  models=[caller(words,Case(gate=gate,mode=mode,phase=phase,state=255),disabled) for _,words in ss];connected+=len(models)
  assert all(visible(m)==visible(models[0]) for m in models[1:]);assert full(models[0])==full(models[2])==full(models[3])
 cuts=0
 for c in (Case(gate=0),Case(mode=0),Case(mode=15,state=128)):
  initial=fixture(c);base=Oracle(ss[0][1],initial,c);base.run()
  for cut in range(base.all_accesses+1):
   models=[]
   for j in (0,2,3):
    m=Oracle(ss[j][1],initial,c);m.cut=cut
    try:m.run()
    except AccessBoundary:assert m.all_accesses==cut
    else:assert cut==base.all_accesses
    models.append(m);cuts+=1
   assert full(models[0])==full(models[1])==full(models[2])
 return q.report('guest-screen',dict(function=q.FN,cases=count,executions=count*4,coverage_words=[len(v) for v in coverage],caller_window_executions=connected,helper_ABI_executions=helper_execution(),fault_prefix_executions=cuts,all_public_bytes_eight_argument_words_and_saved_state_equal=True,full_word_gate=True,all256_activity_bytes=True,all15_destinations_and_pending_slots=True,helper_observes_prior_clears=True,helper_mutations_reloaded_without_gate_recheck=True,all_eight_outgoing_homes_and_volatile_GPR_FPR_clobbers=True,original_and_both_normalized_full_machine_states_equal=True,float_cast_scope='Finite single values whose truncation is in s32 range; no FCSR or invalid-conversion equivalence claim',source_installed=False,matching_credit=0))
if __name__=='__main__':main()
