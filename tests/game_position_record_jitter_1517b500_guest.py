"""N191 guest oracle, opaque/actual RNG, aliases and original callback window."""
from dataclasses import dataclass,replace
import itertools,struct
from tools.experiments import game_position_record_jitter_1517b500_compile as q
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

ENTRY=q.ENTRY;BASE=0x60000;OUTPUT=0x62000;COUNTER=0x64000;MARK=0x70000
TABLE=0x80095ce1;RNGSTATE=0x80091970;RNG=0x151ef610
REGIONS=((BASE,64),(OUTPUT,64),(COUNTER,4),(TABLE,2560),(MARK,4),(RNGSTATE,4))
U=q.U;S=q.S
H=lambda x:((x&65535)^32768)-32768
B=lambda x:((x&255)^128)-128

@dataclass(frozen=True)
class Case:
 byte:int=41;index:int=0;limit:int=6;counter:int=100;r1:int=0;r2:int=0
 mode:int=0;out_alias:int=0;counter_alias:int=0;seed:int=0;phase:int=0;real:int=0;caller:int=0

def inp(c):return BASE+(14*(c.seed&1) if c.caller else 0)
def output(c):return OUTPUT if c.out_alias==0 else inp(c)+(0,0,2,8,12)[c.out_alias]
def counter(c):return STACK+c.phase+0xbc if c.caller else (COUNTER,inp(c),OUTPUT,inp(c)+8,inp(c)+12,TABLE&~3)[c.counter_alias]

def fixture(c):
 ranges=[(a-4,a+n+4) for a,n in REGIONS]+[(STACK-256,STACK+512)]
 assert all(x[1]<=y[0] or y[1]<=x[0] for i,x in enumerate(ranges) for y in ranges[i+1:])
 m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-256,512)}
 for a,n in REGIONS:m.update({a+j:(j*29+c.seed*11+90)&255 for j in range(-4,n+4)})
 p=inp(c)
 for i,v in enumerate((-32768+c.seed,32767-c.seed,S(c.r1))):put(m,p+2*i,v,2)
 m[p+8]=c.index;m[p+10]=0;m[p+13]=c.byte&255;m[TABLE+10*c.index]=c.limit
 put(m,counter(c),c.counter);put(m,MARK,0);put(m,RNGSTATE,c.seed)
 return m

def public(m):return {a:b for a,b in m.items() if not STACK-256<=a<STACK+512}

def observation(m,c):
 return (*[read(m,output(c)+i,2) for i in (0,2,4)],m[inp(c)+13],m[inp(c)+8],
         read(m,counter(c)),m[output(c)+15],read(m,MARK))

def provider(m,c,ordinal):
 if c.real:
  value=read(m,RNGSTATE);a=U((value<<2)+2);b=U((value<<2)+3);value=U(a*b)>>2;put(m,RNGSTATE,value);return value
 observed=observation(m,c);h=read(m,MARK)
 for v in (ordinal,*observed):h=U((h^v)*16777619)
 put(m,MARK,h);p=inp(c);out=output(c)
 if c.mode&1:
  for i in (0,2,4):put(m,p+i,read(m,p+i,2)+0x101+ordinal+i,2)
  m[p+13]=(m[p+13]+113+ordinal)&255;m[p+8]^=0xff;m[TABLE+10*m[p+8]]^=0x80
 if c.mode&2:put(m,counter(c),0x80000100+ordinal)
 if c.mode&4:
  for i in (0,2,4):put(m,out+i,read(m,out+i,2)^0xa55a,2)
  m[out+15]^=0x80;m[p+7]^=0x51
 if c.mode&8:
  for i in range(4):put(m,STACK+c.phase+4*i,0xb4000000+i)
 return U(c.r1 if ordinal==1 else c.r2)

def remainder(n,d):
 n=S(n);assert d>0;return n-(abs(n)//d)*(-d if n<0 else d)

def reference(initial,c):
 m=dict(initial);calls=[];observations=[];p=inp(c);out=output(c);count=counter(c)
 product=S(U(read(m,count)*3));value=(abs(product)//2)*(-1 if product<0 else 1);put(m,count,value)
 limit=m[TABLE+10*m[p+8]]<<8
 if value>=limit:put(m,count,value-limit)
 for i in (0,2,4):put(m,out+i,read(m,p+i,2),2)
 distance=41-B(m[p+13])
 def call():
  calls.append((RNG,()));observations.append(observation(m,c));return provider(m,c,len(calls))
 if distance==0:
  first=call();m[p+13]=(B(m[p+13])-remainder(first,8)+4)&255
 else:
  first=call();second=call();offset=remainder(second,abs(distance))>>1
  m[p+13]=(B(m[p+13])+(-offset-remainder(first,8)+4 if distance<0 else offset+remainder(first,8)-4))&255
 for i in (0,2,4):put(m,out+i,read(m,p+i,2),2)
 return m,calls,observations

class Oracle(FactoryOracle):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  code=dict(connected or {})
  if c.real:
   rom=(q.R/'conker/conker.us.bin').read_bytes();code.update(zip(range(RNG,RNG+44,4),struct.unpack_from('>11I',rom,0x21cac0)))
  super().__init__(words,m,c,entry=entry,s={},connected=code,arguments=(inp(c),output(c),counter(c),output(c)+15))
  self.c=c;self.visits=set();self.observations=[]
 def execute(self,w):self.visits.add(self.current_pc);super().execute(w)
 def record_call(self,t):
  assert t in (ENTRY,RNG),hex(t)
  args=tuple(map(U,self.arguments(4))) if t==ENTRY else ()
  self.calls.append((t,args));self.events.append(('CALL',t,args))
  if t==RNG:self.observations.append(observation(self.memory,self.c))
 def hook(self,t):
  assert t==RNG;ordinal=sum(target==RNG for target,args in self.calls);answer=provider(self.memory,self.c,ordinal)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(answer)

def streams():
 out=[('original',struct.unpack('>122I',(q.O/'original-func_1517B500.bin').read_bytes()))]
 for label in ('selected','selected-generic','selected-generated'):
  blob,refs=q.payload(q.O/(label+'-owner.o'),q.FN);out.append((label,tuple(q.bound_blob(blob,refs,q.symbols()))))
 assert out[0][1]==out[2][1]==out[3][1] and len(out[1][1])==122;return out

def corpus():
 integers=(0,1,2,-1,-2,0x7fffffff,-0x80000000,0x55555555,0xaaaaaaaa)
 randoms=(-0x80000000,-9,-8,-7,-1,0,1,7,8,9,0x3fffffff,0x7fffffff)
 for value in range(256):
  for field in ('byte','index','limit'):
   c=Case(byte=(40,41,42,-128,127)[value%5],index=value if field=='index' else (value*17)&255,
          limit=value if field=='limit' else (0,1,6,255)[value%4],counter=integers[value%len(integers)],
          r1=randoms[value%len(randoms)],r2=randoms[(value*5)%len(randoms)],mode=value%16,seed=value%16,phase=(value&1)*8)
   yield replace(c,byte=value) if field=='byte' else c
 for byte,r1,r2 in itertools.product((-128,-1,0,40,41,42,127),randoms,randoms):
  seed=(byte+r1+r2)&15;limit=(0,1,6,255)[seed&3]
  yield Case(byte,index=seed*13,limit=limit,counter=(limit*256-1,limit*256,limit*256+1,integers[seed%len(integers)])[seed&3],r1=r1,r2=r2,mode=seed,seed=seed,phase=(seed&1)*8)
 for out_alias,counter_alias,byte,mode in itertools.product(range(5),range(6),(-128,40,41,42,127),(0,1,2,4,7,15)):
  seed=(out_alias+counter_alias+byte+mode)&15
  yield Case(byte,index=seed*13,limit=seed*17,counter=integers[seed%len(integers)],r1=randoms[seed%len(randoms)],r2=randoms[(seed+5)%len(randoms)],mode=mode,out_alias=out_alias,counter_alias=counter_alias,seed=seed,phase=(seed&1)*8)
 for byte,seed in itertools.product((-128,0,40,41,42,127),(0,1,2,0x7fffffff,0x80000000,0xffffffff)):
  yield Case(byte,counter=0x7fffffff,seed=seed,real=1)
 for byte,limit,delta in itertools.product((40,41,42),(0,1,6,255),(-1,0,1)):
  yield Case(byte,limit=limit,counter=(limit*512+2)//3+delta,r1=-9,r2=-7)

def full(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.current_pc,m.delay_of,m.all_accesses
def visible(m):return public(m.memory),tuple(m.r[i] for i in (2,*range(16,24),28,29,30,31)),m.f[20:],m.calls,m.observations

def caller(c,words):
 c=replace(c,caller=1,out_alias=0,counter_alias=0,index=0);m=fixture(c);p=inp(c);home=STACK+c.phase
 # Real dispatch table, row1/subtype0 selects callback entry1.
 rom=(q.R/'conker/conker.us.bin').read_bytes()
 for a,data in ((0x8008cebc,rom[0x23197c:0x2319c0]),(0x8008cf00,rom[0x2319c0:0x231a60])):
  m.update({a+i:b for i,b in enumerate(data)})
 put(m,0x800ddd18,BASE);m[0x800ddc80]=1;m[p+10]=0
 put(m,home+0xe4,1000);put(m,home+0xbc,c.counter)
 put(m,OUTPUT+0x26,B(m[p+12]),2);m[OUTPUT+15]=min(U(1000-100)>>1,255)
 expected,calls,observations=reference(m,c)
 # Undo the dispatch outputs in the input fixture: the original window must do them.
 initial=fixture(c)
 for a,b in m.items():
  if not (OUTPUT+0x26<=a<OUTPUT+0x28 or a==OUTPUT+15):initial[a]=b
 code=dict(zip(range(ENTRY,ENTRY+488,4),words));code[0x1517c730]=0;code[0x1517c864]=0
 window=struct.unpack_from('>45I',rom,0x1a9b08);oracle=Oracle(window,initial,c,entry=0x1517c658,connected=code)
 oracle.r[17]=OUTPUT;oracle.r[19]=p-BASE;oracle.r[20]=0;oracle.r[22]=100;oracle.r[23]=0x800ddd18;oracle.r[13]=0x12345678
 class CallerCode(WindowCode):
  def __getitem__(self,pc):
   if pc in self.ends:self.owner.window_end=pc
   return super().__getitem__(pc)
 oracle.before=oracle.r[:];oracle.window_end=None;oracle.code=CallerCode(oracle.code,oracle);oracle.code.ends=(0x1517c730,0x1517c864)
 try:oracle.run()
 except WindowBoundary:pass
 else:raise AssertionError('Original callback window did not reach continuation')
 assert oracle.window_end==0x1517c730 and oracle.calls==[(ENTRY,(p,OUTPUT,home+0xbc,OUTPUT+15))]+calls,(oracle.window_end,oracle.calls,calls)
 assert public(oracle.memory)==public(expected) and oracle.observations==observations
 assert oracle.r[2]==0 and oracle.r[13]==0x12345678 and oracle.r[31]==0x1517c6f0
 return oracle

def main():
 ss=streams();coverage=[set() for _ in ss];count=0;actual=0
 for c in corpus():
  initial=fixture(c);expected,calls,observations=reference(initial,c);models=[]
  for j,(label,words) in enumerate(ss):
   m=Oracle(words,initial,c);saved=m.r[:];sf=m.f[:];m.run()
   assert public(m.memory)==public(expected) and m.calls==calls and m.observations==observations,(count,c,label,m.calls,calls)
   assert m.r[2]==0 and all(m.r[i]==saved[i] for i in (*range(16,24),28,29,30,31)) and m.f[20:]==sf[20:]
   coverage[j]|={pc for pc in m.visits if ENTRY<=pc<ENTRY+488};models.append(m)
  assert all(visible(m)==visible(models[0]) for m in models[1:]);assert full(models[0])==full(models[2])==full(models[3])
  count+=1;actual+=c.real
  if count%512==0:print('guest cases',count,flush=True)
 connected=0
 for byte,mode,real,phase in itertools.product((40,41,42),(0,7),(0,1),(0,8)):
  c=Case(byte,counter=0x7fffffff,r1=-9,r2=-7,mode=mode,real=real,phase=phase,seed=1);models=[]
  for _,words in ss:models.append(caller(c,words));connected+=1
  assert all(visible(m)==visible(models[0]) for m in models[1:]);assert full(models[0])==full(models[2])==full(models[3])
 cuts=0
 for c in (Case(41,r1=-9,mode=7),Case(42,r1=-9,r2=-7,mode=15)):
  initial=fixture(c);baseline=Oracle(ss[0][1],initial,c);baseline.run()
  for cut in range(baseline.all_accesses+1):
   models=[]
   for j in (0,2,3):
    m=Oracle(ss[j][1],initial,c);m.cut=cut
    try:m.run()
    except AccessBoundary:assert m.all_accesses==cut
    else:assert cut==baseline.all_accesses
    models.append(m);cuts+=1
   assert full(models[0])==full(models[1])==full(models[2])
 return q.report('guest-screen',dict(function=q.FN,cases=count,executions=count*4,coverage_words=[len(v) for v in coverage],
  actual_RNG_cases=actual,actual_RNG_executions=actual*4,caller_window_executions=connected,fault_prefix_executions=cuts,
  all_public_bytes_call_observations_return_and_saved_state_equal=True,all256_signed_byte_index_and_limit_values=True,
  wrapped_counter_extremes_and_signed_remainder_floor_shift_boundaries=True,opaque_input_output_table_counter_mutations=True,
  guest_aliases_include_overlapping_coordinates_counter_record_and_table=True,all_four_outgoing_homes_and_volatile_GPR_FPR_clobbers=True,
  original_and_both_normalized_complete_machine_states_equal=True,source_installed=False,matching_credit=0))

if __name__=='__main__':main()
