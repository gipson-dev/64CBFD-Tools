"""Retail/raw/two-padder executions, byte aliases and two actual caller windows."""
from dataclasses import dataclass
import itertools,json,struct
from tools.experiments import game_object_setup_mode_15083384_compile as r
from tools.experiments import game_object_setup_mode_15083384_block as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests import test_game_actor_burst_consumer_match as faults
ENTRY,OBJECT,CHILD,TABLE,MARK,HELPER=0x15083384,0x30000,0x40000,0x8009cd54,0x50000,0x15083568
U=p.U
MODES=(*range(9,39),0,8,39,255,256,0x7fffffff,0x80000000,0xffffffff)
FLAGS=(0,2,0x80000000,0x123456e1,0xffffffff)
CHILDREN=(0,CHILD,OBJECT,OBJECT+0x16c,OBJECT-0x11c)
RESET={17:0x3a,18:0x38,19:0x1a,20:0x18,21:0x36,22:0x34,23:0x16,24:0x14,25:0x2e,26:0x2c,27:0xe,28:0xc,29:0xa,30:0xa,31:0x14,32:0x14}
@dataclass(frozen=True)
class Case:
 mode:int=9;flags:int=0x123456e1;child:int=CHILD;mutation:int=0;phase:int=0;seed:int=0
def fixture(c,table):
 m={STACK+c.phase+i:(i*17+165)&255 for i in range(-512,512)}
 for base,n in ((OBJECT-0x200,0x600),(CHILD,0x1c0),(MARK,16)):
  m.update({base+i:(i*29+c.seed*13+90)&255 for i in range(n)})
 put(m,OBJECT+0x94,c.flags);put(m,OBJECT+0x31c,c.child)
 for i,w in enumerate(table):put(m,TABLE+4*i,w)
 return m
def public(m):return {a:b for a,b in m.items() if not(STACK-512<=a<STACK+512 or TABLE<=a<TABLE+120)}
def effect(m,c):
 if c.mutation:
  put(m,OBJECT+0x94,0x87654321);put(m,OBJECT+0x31c,CHILD)
  for i in range(5):put(m,CHILD+0x1b0+i,0xc0+i,1)
 put(m,MARK,0x12345678)
def reference(initial,c):
 m=dict(initial);mode=U(c.mode);calls=[]
 if mode in (9,15):put(m,OBJECT+0x94,read(m,OBJECT+0x94)|2)
 if mode in RESET:put(m,OBJECT+0x94,RESET[mode])
 if mode in (37,38):
  child=read(m,OBJECT+0x31c)
  if child:put(m,child+0x1b2,1,1)
 if mode in (13,14,15):
  calls.append((HELPER,(OBJECT,{13:118,14:120,15:119}[mode],0,0)));effect(m,c)
 return m,calls
class Oracle(FactoryOracle):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=(OBJECT,U(c.mode)));self.c=c;self.visits=set()
 def execute(self,w):self.visits.add(self.current_pc);super().execute(w)
 def record_call(self,t):
  assert t in (ENTRY,HELPER),hex(t);args=tuple(map(U,self.arguments(2 if t==ENTRY else 4)));self.calls.append((t,args));self.events.append(('CALL',t,args))
 def hook(self,t):
  assert t==HELPER;effect(self.memory,self.c)
  for i in range(4):self.put(self.r[29]+i*4,0xb5000000+i,4)
  for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
def streams():
 raw,truth,table,retail,syms=p.streams();out=[('original',truth,retail),('raw',raw,table)]
 for label in ('generated','generic'):
  b,refs=r.payload(r.O/('selected-'+label+'-owner.o'),r.FN);out.append((label,tuple(r.bound_blob(b,refs,syms)),retail))
 return out
def corpus():
 for mode,flags,child,mutation,phase in itertools.product(MODES,FLAGS,CHILDREN,range(2),(0,8)):
  yield Case(mode,flags,child,mutation,phase,(mode+flags+child+mutation)%23)
def full(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.current_pc,m.delay_of,m.all_accesses
def visible(m):return public(m.memory),tuple(m.r[i] for i in (*range(16,24),28,29,30,31)),m.f[20:],m.calls
def caller_windows(ss):
 rom=(r.R/'conker/conker.us.bin').read_bytes();executions=0;rows=[]
 for entry,offset,count,kind in ((0x15083060,0xb0510,3,'provider-result-word'),(0x151e81ac,0x21565c,3,'unsigned-setup-byte')):
  words=struct.unpack_from('>'+str(count)+'I',rom,offset);end=entry+4*count
  modes=MODES if kind=='provider-result-word' else range(256)
  for mode in modes:
   c=Case(mode=mode,mutation=1);initial=fixture(c,ss[0][2]);put(initial,0x60006,U(mode)&255,1)
   expected,calls=reference(initial,c)
   for label,body,table in ss:
    initial=fixture(c,table);put(initial,0x60006,U(mode)&255,1)
    code=dict(zip(range(ENTRY,ENTRY+4*len(body),4),body));code[end]=0
    m=Oracle(words,initial,c,entry=entry,connected=code);m.r[4]=OBJECT;m.r[16]=OBJECT;m.r[2]=U(mode);m.r[8]=0x60000;m.code=WindowCode(m.code,m);m.code.ends=(end,)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Caller continuation missing')
    assert m.calls==[(ENTRY,(OBJECT,U(mode)))]+calls and public(m.memory)==public(expected),(kind,mode,label,m.calls,calls)
    assert m.r[29]==STACK and m.r[31]==end
    executions+=1
  rows.append(dict(kind=kind,original_entry=hex(entry),original_prepared_offset=hex(offset),instructions=count,mode_cases=len(modes)))
 return executions,rows
def fault_prefixes(ss):
 total=0
 for mode,child in ((9,CHILD),(15,CHILD),(28,CHILD),(31,CHILD),(37,0),(37,OBJECT+0x16c)):
  c=Case(mode=mode,child=child,mutation=1);initial=fixture(c,ss[0][2]);reference=Oracle(ss[0][1],initial,c);reference.run()
  for cut in range(reference.all_accesses+1):
   out=[]
   for j in (0,2,3):
    m=Oracle(ss[j][1],initial,c);m.cut=cut
    try:m.run()
    except faults.AccessBoundary:assert m.all_accesses==cut
    else:assert cut==reference.all_accesses
    out.append(m);total+=1
   assert full(out[0])==full(out[1])==full(out[2])
 return total
def main():
 ss=streams();cases=executions=0;coverage=[set() for x in ss]
 for c in corpus():
  models=[]
  for j,(label,words,table) in enumerate(ss):
   initial=fixture(c,table);expected,calls=reference(initial,c);m=Oracle(words,initial,c);before=m.r[:];bf=m.f[:];m.run()
   assert public(m.memory)==public(expected) and m.calls==calls,(cases,label,c,m.calls,calls)
   assert all(m.r[i]==before[i] for i in (*range(16,24),28,29,30,31)) and m.f[20:]==bf[20:]
   models.append(m);coverage[j]|={pc for pc in m.visits if ENTRY<=pc<ENTRY+4*len(words)};executions+=1
  assert all(visible(x)==visible(models[0]) for x in models[1:]);assert full(models[0])==full(models[2])==full(models[3]);cases+=1
  if cases%1024==0:print(json.dumps(dict(stage='guest',cases=cases,executions=executions)),flush=True)
 connected,windows=caller_windows(ss);cuts=fault_prefixes(ss)
 q=dict(function=r.FN,cases=cases,executions=executions,coverage_words=[len(x) for x in coverage],caller_window_executions=connected,caller_windows=windows,padded_original_fault_prefix_executions=cuts,all_public_bytes_four_helper_words_and_saved_registers_equal=True,original_and_both_padders_complete_machine_equal=True,provider_public_mutations_and_four_outgoing_home_clobbers=True,void_return_not_compared=True,source_installed=False,matching_credit=0)
 (r.O/'semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
