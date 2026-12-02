"""Complete retail/raw/two-padder guest executions and connected callback window."""
from dataclasses import dataclass
import itertools,json,math,struct
from tools.experiments import game_weighted_channel_state8_1500bab8_compile as r
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests import test_game_actor_burst_consumer_match as faults
ENTRY,HELPER,WEIGHTS,POINTS,MARK=0x1500bab8,0x1500af08,0x80095c64,0x30000,0x50000
STATE=0x800ddbd0
VECTORS=(0x31000,0x32000,0x33000)
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
H=lambda v:((v&65535)^32768)-32768
F=lambda v:struct.unpack('>f',struct.pack('>f',v))[0]
data=lambda m,p,n:bytes(m[p+i]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-512<=p<STACK+512}
@dataclass(frozen=True)
class Case:
 count:int=3;flags:int=0x123456e1;channel:int=7;texture:int=2;index:int=0;pattern:int=0;mutation:int=0;outcome:int=0;phase:int=0;alias:int=0
def pointers(c):return(VECTORS[0],VECTORS[c.alias%3],VECTORS[(c.alias+1)%3])
def fixture(c):
 m={STACK+c.phase+i:(i*17+165)&255 for i in range(-512,512)}
 for base in(POINTS,*VECTORS,MARK):m.update({base-8+i:(i*29+c.pattern*13+90)&255 for i in range(40)})
 m.update({WEIGHTS+i:b for i,b in enumerate((r.O/'original-weight-data.bin').read_bytes())})
 values=((-32768,0,32767),(32767,-32768,-1),(1,32767,-32768))
 for j,base in enumerate(VECTORS):
  for axis,v in enumerate(values[j]):put(m,base+2*axis,v if c.pattern%2==0 else H(v+c.pattern*(axis+1)*37),2)
 for j,p in enumerate(pointers(c)):put(m,POINTS+4*j,p)
 m.update({STATE+i:(c.pattern*13+i*7+11)&255 for i in range(16)})
 return m
def effect(m,c,number,current):
 put(m,MARK,number+1)
 for i in range(16):put(m,STATE+i,(i+number*7)&255,1)
 if c.mutation&1:
  for j,base in enumerate(VECTORS):
   for axis in range(3):put(m,base+2*axis,H(read(m,base+2*axis,2)+number*13+j*101+axis*37),2)
 if c.mutation&2:
  ps=[read(m,POINTS+4*j)for j in range(3)]
  for j in range(3):put(m,POINTS+4*j,ps[(j+1)%3])
 if c.outcome==0:return U(current+1)
 if c.outcome==1:return min(U(current+1),11)
 return U(current^0x87654321^(number*0x1020304))
def reference(initial,c):
 m=dict(initial);calls=[];index=U(c.index)
 for number in range(H(c.count)):
  ps=[read(m,POINTS+4*j)for j in range(3)];edge=struct.unpack('>f',data(m,WEIGHTS+8*number,4))[0];blend=struct.unpack('>f',data(m,WEIGHTS+8*number+4,4))[0];coords=[]
  for axis in range(3):
   first,second,third=[H(read(m,p+2*axis,2))for p in ps];base=F(F(F(float(second-first))*edge)+F(float(first)));v=math.trunc(F(F(F(F(float(third))-base)*blend)+base));coords.append(v)
  args=tuple(map(U,(index,c.channel,c.texture,H(coords[0]),coords[1],coords[2],0,c.flags&255,index)));calls.append((HELPER,args));index=effect(m,c,number,index)
 put(m,STATE+c.channel,0x08,1)
 return m,calls,index
class Oracle(FactoryOracle):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=tuple(map(U,(c.count,c.flags,c.channel,c.texture,c.index,POINTS if H(c.count)else 0))));self.c=c;self.visits=set()
 def execute(self,w):self.visits.add(self.current_pc);super().execute(w)
 def record_call(self,t):
  assert t in(ENTRY,HELPER),hex(t);args=tuple(map(U,self.arguments(6 if t==ENTRY else 9)));self.calls.append((t,args));self.events.append(('CALL',t,args))
 def hook(self,t):
  assert t==HELPER;number=sum(t==HELPER for t,_ in self.calls)-1;args=self.calls[-1][1];value=effect(self.memory,self.c,number,args[0])
  for i in range(9):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value
def streams():
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};out=[('original',struct.unpack('>113I',(r.O/('original-'+r.FN+'.bin')).read_bytes()))]
 for label,n in(('raw','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=r.payload(r.O/n,r.FN);out.append((label,tuple(r.bound_blob(b,refs,syms))))
 return out
def corpus():
 for count,flags,mutation,outcome,phase in itertools.product(range(1,8),(0,255,0x123456e1,0xffffff00),range(4),range(3),(0,8)):
  p=count+flags+mutation+outcome;yield Case(count|(0xa5a50000 if p&1 else 0),flags,p%16,S(0x12345678-p),[0,10,0x7fffffff,0xffffffff][p%4],p%19,mutation,outcome,phase,p%3)
 for n in range(64):yield Case(1+n%7,0xdeadbe00+n,n%16,-n,U(0x80000000+n),n,3,n%3,0,n%3)
def full(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.current_pc,m.delay_of,m.all_accesses)
def visible(m):return(public(m.memory),U(m.r[2]),tuple(m.r[i]for i in(*range(16,24),28,29,30,31)),m.f[20:],m.calls)
def caller_windows(ss):
 words=struct.unpack_from('>26I',(r.O/'original-caller-func_1500BEC0.bin').read_bytes(),0x1500c014-0x1500bec0);end=0x1500c07c;execs=0
 for count,selector in((1,0),(2,1),(3,2),(4,3),(5,4),(6,5),(7,6)):
  c=Case(count=count,flags=selector,channel=2,texture=2,mutation=3,index=10);initial=fixture(c)
  # Actual dispatch starts with selector extraction: t0 bits choose flags/texture.
  put(initial,0x8008cf00+selector*4,3,2);put(initial,0x8008cf02+selector*4,count,2);put(initial,0x800dbe3c,POINTS);put(initial,0x800ddd20,c.index);put(initial,0x8008ceb8+36,ENTRY)
  expected,calls,answer=reference(initial,c)
  for _,body in ss:
   m=Oracle(words,initial,c,entry=0x1500c014,connected=dict(zip(range(ENTRY,ENTRY+4*len(body),4),body)));m.r[8]=(selector<<20)|0x30020;m.r[2]=selector;m.r[25]=0;m.r[22]=0x8008cf00;m.r[20]=12;m.r[16]=0;m.r[17]=c.channel;m.r[23]=0x800ddc80;m.r[30]=0x800dbe3c;m.r[19]=0x800ddd20;m.lo=0
   saved=m.r[:];saved_f=m.f[:]
   # The actual window overwrites the function's incoming homes; expected public
   # state includes the four externally seeded dispatcher cells too.
   m.code[end]=0;m.code=WindowCode(m.code,m);m.code.ends=(end,)
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Callback boundary not reached')
   assert m.calls[0]==(ENTRY,tuple(map(U,(count,selector,c.channel,2,c.index,POINTS)))),m.calls[0]
   assert m.calls[1:]==calls and U(m.r[2])==answer
   assert public(m.memory)==public(expected)and all(m.r[i]==saved[i]for i in(*range(16,24),28,29,30))and m.r[31]==end and m.f[20:]==saved_f[20:]
   execs+=1
 return execs
def fault_prefixes(ss):
 executions=0
 for c in(Case(count=0),Case(count=2,mutation=3,outcome=2,phase=8)):
  initial=fixture(c);original=Oracle(ss[0][1],initial,c);original.run()
  for cut in range(original.all_accesses+1):
   models=[]
   for j in(0,2,3):
    m=Oracle(ss[j][1],initial,c);m.cut=cut
    try:m.run()
    except faults.AccessBoundary:assert m.all_accesses==cut
    else:assert cut==original.all_accesses
    models.append(m);executions+=1
   assert full(models[0])==full(models[1])==full(models[2])
 return executions
def main():
 ss=streams();coverage=[set()for _ in ss];cases=executions=0
 for c in corpus():
  initial=fixture(c);expected,calls,answer=reference(initial,c);models=[]
  for j,(label,words)in enumerate(ss):
   m=Oracle(words,initial,c);before=m.r[:];bf=m.f[:];m.run();assert public(m.memory)==public(expected)and U(m.r[2])==answer and m.calls==calls,(cases,label,'public/return/calls',m.calls,calls);assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==bf[20:];models.append(m);coverage[j]|={p for p in m.visits if ENTRY<=p<ENTRY+4*len(words)};executions+=1
  assert all(visible(m)==visible(models[0])for m in models[1:]);assert full(models[0])==full(models[2])==full(models[3]);cases+=1
  if cases%256==0:print(json.dumps(dict(stage='guest',cases=cases,executions=executions)),flush=True)
 connected=caller_windows(ss);faults_count=fault_prefixes(ss);q=dict(function=r.FN,cases=cases,executions=executions,coverage_words=[len(x)for x in coverage],original_JALR_callback_window_executions=connected,padded_original_fault_prefix_executions=faults_count,all_nine_helper_words_public_bytes_return_and_saved_registers_equal=True,original_and_both_padders_complete_machine_equal=True,provider_mutates_points_and_descriptor=True,provider_clobbers_nine_outgoing_homes=True,fixed_weight_table_first_seven_pairs=True,qualified_counts=list(range(1,8)),qualified_channels=list(range(16)),final_channel_state_after_helper_mutations=True,zero_count_C_return_equivalence_claimed=False,source_installed=False,matching_credit=0);(r.O/'semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
