"""Complete instruction streams, menu/button aliases and both actual call windows."""
from dataclasses import dataclass
import itertools,json,struct
from tools.experiments import game_menu_action_dispatch_151e4bd8_compile as r
from tools.experiments import game_menu_action_dispatch_151e4bd8_block as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests import test_game_actor_burst_consumer_match as faults
ENTRY,SCENE,FINISH,MENU,OTHER,MARK=0x151e4bd8,0x1501c730,0x151e557c,0x30000,0x40000,0x50000
SYMS={n:f[1] for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes()) if n}
U=p.U;S=p.S;H=lambda v:((v&65535)^32768)-32768;B8=lambda v:((v&255)^128)-128
FIELDS=(('D_8008FE2C',1),('D_800BEAC1',1),('D_8008FDA4',1),('D_800E0A90',4),('D_8008FDC0',2),('D_800E0B94',1),('D_8008FD80',1),('D_800D2E40',1),('D_8008FD8C',1),('D_8008FD90',1),('D_800E0A86',1),*[(f'D_800E0AC{i}',1) for i in range(4)])
@dataclass(frozen=True)
class Case:
 selector:int=0;mask:int=0;defer:int=0;alias:int=0;mutation:int=0;phase:int=0;seed:int=0;sequence_pattern:int=0
def statuses(c):return tuple(1 if c.mask>>i&1 else (0,255,128,2,127)[(c.selector+i+c.seed)%5] for i in range(4))
def buttons(c):return ((c.selector<<8)|((c.seed*37+0xa5)&255)) if c.alias else (0x8765^(c.seed*173))&65535
def seq_values(c):return tuple(H(read({i:b for i,b in enumerate(p.SEQUENCE_DATA)},4*j,2)) for j in range(6)) if not c.sequence_pattern else (-32768,-1,0,1,12345,32767)
def fixture(c):
 m={STACK+c.phase+i:(i*17+165)&255 for i in range(-512,512)}
 for base,n in ((MENU,0x80),(OTHER,0x80),(MARK,16)):
  m.update({base+i:(i*29+c.seed*13+90)&255 for i in range(n)})
 for name,n in (*FIELDS,('D_8008FDD4',4),('D_800E0A88',4)):
  a=SYMS[name];m.update({a+i:(i*11+c.seed*7+91)&255 for i in range(-8,n+8)})
 m.update({SYMS['D_800AB68C']+i:b for i,b in enumerate(p.MENU_DATA)})
 m.update({SYMS['D_800AB7BC']+i:b for i,b in enumerate(p.SEQUENCE_DATA)})
 for i,v in enumerate(seq_values(c)):put(m,SYMS['D_800AB7BC']+4*i,v,2)
 put(m,MENU+0x42,c.selector,1);put(m,OTHER+0x42,19,1)
 for i,v in enumerate(statuses(c)):put(m,SYMS[f'D_800E0AC{i}'],v,1)
 put(m,SYMS['D_8008FDC0'],buttons(c),2);put(m,SYMS['D_800E0A86'],c.defer,1)
 put(m,SYMS['D_8008FDD4'],SYMS['D_8008FDC0']-0x42 if c.alias else MENU)
 return m
def public(m):return {a:b for a,b in m.items() if not STACK-512<=a<STACK+512}
def effect(m,c,ordinal):
 if c.mutation:
  for j,(name,n) in enumerate(FIELDS):put(m,SYMS[name],0x12345680+ordinal*17+j,n)
  put(m,SYMS['D_8008FDD4'],OTHER);put(m,OTHER+0x42,11+ordinal,1)
 put(m,MARK,ordinal+1)
def reference(initial,c):
 m=dict(initial);calls=[]
 for name,n in FIELDS[:4]:put(m,SYMS[name],0,n)
 menu=read(m,SYMS['D_8008FDD4']);selector=B8(read(m,menu+0x42,1));action=B8(read(m,SYMS['D_800AB68C']+selector*10+7,1));put(m,SYMS['D_8008FDC0'],read(m,SYMS['D_8008FDC0'],2)&0xf369,2)
 selector2=B8(read(m,menu+0x42,1));gate=B8(read(m,SYMS['D_800AB68C']+selector2*10+5,1));multiple=gate>=0 and sum(read(m,SYMS[f'D_800E0AC{i}'],1)==1 for i in range(4))>=2
 if action==-2 and read(m,SYMS['D_800E0A86'],1)==0:
  put(m,SYMS['D_800E0B94'],6,1);put(m,SYMS['D_8008FD80'],2,1);put(m,SYMS['D_8008FDC0'],0,2);return m,calls
 if action<0 or multiple:
  sequence=29;put(m,SYMS['D_800E0B94'],6 if multiple else 3,1)
  if multiple:put(m,SYMS['D_8008FD80'],4,1)
 else:
  sequence=H(read(m,SYMS['D_800AB7BC']+action*4,2));put(m,SYMS['D_800E0B94'],6,1);put(m,SYMS['D_8008FD80'],1,1)
 put(m,SYMS['D_800D2E40'],0,1);calls.append((SCENE,(6,U(sequence),0,0,1)));effect(m,c,0);calls.append((FINISH,()));effect(m,c,1)
 put(m,SYMS['D_8008FD8C'],1,1);put(m,SYMS['D_8008FD90'],1,1);return m,calls
class Oracle(FactoryOracle):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=());self.c=c;self.visits=set()
 def execute(self,w):self.visits.add(self.current_pc);super().execute(w)
 def record_call(self,t):
  assert t in (ENTRY,SCENE,FINISH);args=tuple(map(U,self.arguments(5 if t==SCENE else 0)));self.calls.append((t,args));self.events.append(('CALL',t,args))
 def hook(self,t):
  assert t in (SCENE,FINISH);effect(self.memory,self.c,0 if t==SCENE else 1)
  for i in range(5):self.put(self.r[29]+i*4,0xb5000000+i,4)
  for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
def streams():
 raw,truth,_=p.streams();out=[('original',truth),('raw',raw)]
 for label in ('generated','generic'):
  b,refs=r.payload(r.O/('selected-'+label+'-owner.o'),r.FN);out.append((label,tuple(r.bound_blob(b,refs,SYMS))))
 return out
def corpus():
 for selector,mask,d,alias,mutation,phase in itertools.product(range(20),range(16),range(2),range(2),range(2),(0,8)):
  seed=(selector+mask+alias+mutation)%31;yield Case(selector,mask,0 if not d else (1,128,255)[seed%3],alias,mutation,phase,seed,(selector+mask)%2)
def full(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.current_pc,m.delay_of,m.all_accesses
def visible(m):return public(m.memory),tuple(m.r[i] for i in (*range(16,24),28,29,30,31)),m.f[20:],m.calls
def callers(ss):
 rom=(r.R/'conker/conker.us.bin').read_bytes();count=0
 for entry,offset,n,indirect in ((0x151e553c,0x2129ec,2,False),(0x151e5014,0x2124c4,4,True)):
  words=struct.unpack_from('>'+str(n)+'I',rom,offset);end=entry+n*4
  for selector,defer,mask in ((0,0,0),(0,1,15),(11,0,0),(11,255,15),(13,128,3),(19,0,1)):
   c=Case(selector=selector,defer=defer,mask=mask,alias=1,mutation=1);initial=fixture(c);put(initial,SYMS['D_800E0A88'],ENTRY);expected,calls=reference(initial,c)
   for label,body in ss:
    code=dict(zip(range(ENTRY,ENTRY+4*len(body),4),body));code[end]=0;m=Oracle(words,initial,c,entry=entry,connected=code);saved=m.r[:];m.code=WindowCode(m.code,m);m.code.ends=(end,)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('No caller continuation')
    assert m.calls==[(ENTRY,())]+calls and public(m.memory)==public(expected)
    assert all(m.r[i]==saved[i] for i in (*range(16,24),28,29,30)) and m.r[31]==end;count+=1
 return count
def fault_prefixes(ss):
 total=0
 for c in (Case(selector=0),Case(selector=11),Case(selector=2,mask=15,mutation=1),Case(selector=12,mask=15,defer=128,alias=1,mutation=1)):
  initial=fixture(c);base=Oracle(ss[0][1],initial,c);base.run()
  for cut in range(base.all_accesses+1):
   out=[]
   for j in (0,2,3):
    m=Oracle(ss[j][1],initial,c);m.cut=cut
    try:m.run()
    except faults.AccessBoundary:assert m.all_accesses==cut
    else:assert cut==base.all_accesses
    out.append(m);total+=1
   assert full(out[0])==full(out[1])==full(out[2])
 return total
def main():
 ss=streams();coverage=[set() for x in ss];cases=executions=0
 for c in corpus():
  initial=fixture(c);expected,calls=reference(initial,c);models=[]
  for j,(label,words) in enumerate(ss):
   m=Oracle(words,initial,c);saved=m.r[:];sf=m.f[:];m.run();assert public(m.memory)==public(expected) and m.calls==calls,(cases,label,c,m.calls,calls)
   assert all(m.r[i]==saved[i] for i in (*range(16,24),28,29,30,31)) and m.f[20:]==sf[20:];models.append(m);coverage[j]|={pc for pc in m.visits if ENTRY<=pc<ENTRY+len(words)*4};executions+=1
  assert all(visible(x)==visible(models[0]) for x in models[1:]);assert full(models[0])==full(models[2])==full(models[3]);cases+=1
  if cases%1024==0:print(json.dumps(dict(stage='guest',cases=cases,executions=executions)),flush=True)
 connected=callers(ss);cuts=fault_prefixes(ss);q=dict(function=r.FN,cases=cases,executions=executions,coverage_words=[len(x) for x in coverage],caller_window_executions=connected,padded_original_fault_prefix_executions=cuts,all_public_bytes_five_scene_words_and_saved_registers_equal=True,original_and_both_padders_complete_machine_equal=True,button_store_induced_selector_aliases=True,provider_mutations_and_five_outgoing_home_clobbers=True,signed_sequence_boundaries=True,void_return_not_compared=True,source_installed=False,matching_credit=0)
 (r.O/'semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
