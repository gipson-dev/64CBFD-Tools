"""Independent full-RAM setter model; signed byte truncation precedes clamps."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_player_status_setter_15085710_match as p
from tools.experiments import game_player_status_setter_15085710_objects as q
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
H=lambda n:((n&65535)^32768)-32768
B=lambda n:((n&255)^128)-128
ENTRY=0x15085710
OFFSETS={'D_800D2138':0,'D_800D213C':4,'D_800D2140':8,'D_800D2144':12,'D_800D2145':13,'D_800D2146':14,'D_800D2148':16}
@dataclass(frozen=True)
class Case:
 slot:int=0
 field:int=0
 value:int=0
 old:int=0x7f80fe01
 mode:int=0
 gate:int=0
 second:int=0
 phase:int=0
 alias:int=0

def symbols(base=0x800d2138,table=0x8009d970):
 return {name:U(base+offset) for name,offset in OFFSETS.items()}|dict(D_800D2340=0x800d2340,D_8008FDBC=0x8008fdbc,D_800BE616=0x800be616,D_800E0C20=0x800e0c20,jtbl_8009D970=table,jtbl_8009D9A0=U(table+48),**{'.rodata':table})
def context(c,s=None):
 s=dict(symbols() if s is None else s);home=STACK+c.phase
 if c.alias in (1,2):
  base=home-(12 if c.alias==1 else 8);s.update({n:U(base+off-H(c.slot)*28) for n,off in OFFSETS.items()})
 elif c.alias==3:s['D_8008FDBC']=home
 elif c.alias==4:s['D_800BE616']=home+4
 elif c.alias==5:s['D_800E0C20']=U(s['D_800D2138']+H(c.slot)*28+16)
 elif c.alias==6:
  base=s['D_8008FDBC']-12;s.update({n:U(base+off-H(c.slot)*28) for n,off in OFFSETS.items()})
 return s
def fixture(c,s,entry=ENTRY,raw=False):
 m={STACK+i:(i*17+165)&255 for i in range(-64,128)};record=U(s['D_800D2138']+H(c.slot)*28)
 for i in range(-16,48):m[U(record+i)]=(i*29+91)&255
 for off in (4,8,12,16):put(m,U(record+off),c.old)
 for n,v,width in [('D_8008FDBC',c.mode,2),('D_800BE616',c.gate,1),('D_800E0C20',c.second,1)]:put(m,s[n],v,width)
 for i,off in enumerate(q.SETTER_CASES):put(m,U(s['jtbl_8009D970']+4*i),U(entry+off-(4 if raw and i==11 else 0)))
 return m
def reference(initial,c,s,home=None):
 m=dict(initial);home=STACK+c.phase if home is None else home;put(m,home,c.slot);put(m,home+4,c.field)
 slot,field=H(c.slot),H(c.field)
 if slot>=255 or field not in range(12):return m
 at=U(s['D_800D2138']+slot*28);value=U(c.value)
 if field in (0,1,9):put(m,U(s[{0:'D_800D213C',1:'D_800D2140',9:'D_800D2148'}[field]]+slot*28),value)
 elif field in (2,5,8):
  if field==2 and read(m,s['D_8008FDBC'],2)&1:value=6
  put(m,U(s[{2:'D_800D2144',5:'D_800D2145',8:'D_800D2146'}[field]]+slot*28),value,1)
 elif field in (3,4,6,7):
  if field==4 and read(m,s['D_8008FDBC'],2)&1:return m
  loc=U(at+(12 if field in (3,4) else 13));old=B(read(m,loc,1));value=B(old+(value if field in (3,6) else -value))
  if field==3:value=min(value,100)
  elif field==6:value=min(value,99)
  elif field==7:value=max(value,0)
  put(m,loc,value,1)
 elif field==10:
  if not read(m,s['D_800BE616'],1) or not read(m,s['D_800E0C20'],1):put(m,U(at+16),U(read(m,U(at+16))+value))
 else:put(m,U(at+16),max(S(U(read(m,U(at+16))-value)),0))
 return m
class Unmapped(AssertionError):pass
class Machine(FactoryOracle):
 def __init__(self,program,c,s=None,entry=ENTRY,raw=False,initial=None,connected=None,args=None):
  self.s=context(c,s);super().__init__(program,fixture(c,self.s,entry,raw) if initial is None else initial,c,entry=entry,s=self.s,arguments=(U(c.slot),U(c.field),U(c.value)) if args is None else args,connected=connected)
  self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:];self.hi,self.lo=0x89abcdef,0x76543210
 def put(self,a,v,n):
  if hasattr(self,'memory') and any(U(a+i) not in self.memory for i in range(n)):raise Unmapped(('write',hex(a),n))
  return super().put(a,v,n)
 def get(self,a,n):
  if any(U(a+i) not in self.memory for i in range(n)):raise Unmapped(('read',hex(a),n))
  return super().get(a,n)
 def record_call(self,target):
  assert target==ENTRY,hex(target);a=tuple(U(v) for v in self.arguments(3));self.calls.append((target,a));self.events.append(('CALL',target,a))
 def hook(self,target):raise AssertionError(('Unexpected helper',hex(target)))
def bound(raw,refs,s):
 out=q.words(raw)
 for at,rows in refs.items():
  assert len(rows)==1;kind,name=rows[0];v=s[name]
  assert kind in ('R_MIPS_HI16','R_MIPS_LO16')
  out[at//4]=(out[at//4]&0xffff0000)|(((v+0x8000)>>16)&65535 if kind=='R_MIPS_HI16' else v&65535)
 return out
@lru_cache(maxsize=128)
def _streams(items):
 s=dict(items);return [bound(*p.payload(p.O/name,p.FN),s) for name in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def streams(s):return _streams(tuple(sorted(s.items())))
def verify(program,c,s=None,entry=ENTRY,raw=False):
 m=Machine(program,c,s,entry,raw).run();want=reference(m.initial,c,m.s);assert m.memory==want,('full RAM',c,[hex(a) for a in want if m.memory.get(a)!=want[a]][:12])
 assert m.f==m.initial_fprs and not m.calls and (m.hi,m.lo)==(0x89abcdef,0x76543210)
 for r in (*range(16,24),28,29,30,31):assert m.r[r]==m.initial_regs[r]
 return m
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.current_pc,m.delay_of,m.all_accesses,getattr(m,'dispatched_word',None)
def cases():
 for i,(field,old,value,flags,phase) in enumerate(itertools.product(range(-1,13),(0,99,100,127,128,255,0x7fffffff,0x80000000,0xffffffff),(0,1,127,128,255,0x7fffffff,0x80000000,0xffffffff),range(4),(0,8))):
  yield Case(slot=(0,1,254,255,65535)[i%5],field=U(field),old=old,value=value,mode=flags,gate=flags>>1,second=flags&1,phase=phase)
 for field,old,value in itertools.product((3,4,6,7),range(256),(1,127,128,255,0x80000000)):
  yield Case(field=field,old=old*0x01010101,value=value)
 for slot,field,upper in itertools.product((-32768,-257,-1,0,254,255,32767),(-32768,-1,0,3,6,10,11,12,32767),(0x7fff0000,0x80000000,0xffff0000)):
  yield Case(slot=upper|(slot&65535),field=upper|(field&65535),value=0xffffffff)
 for alias,field,mode in itertools.product(range(1,7),range(12),range(4)):
  yield Case(alias=alias,field=field,mode=mode,gate=mode>>1,second=mode&1,value=0x7fffffff,old=0x80000000)
def main():
 visited=set();count=0
 for c in cases():
  s=context(c);programs=streams(s);assert programs[0]==programs[2]==programs[3]
  runs=[verify(w,c,entry=ENTRY,raw=i==1) for i,w in enumerate(programs)];assert state(runs[0])==state(runs[2])==state(runs[3]);visited.update(runs[0].visits);count+=1
  # Only the private raw switch table's case-11 PC differs; data and homes agree.
  private=set(range(s['jtbl_8009D970'],s['jtbl_8009D970']+48));assert {a:v for a,v in runs[0].memory.items() if a not in private}=={a:v for a,v in runs[1].memory.items() if a not in private}
  if count%4096==0:print(json.dumps(dict(guest_cases=count)),flush=True)
 prefixes=faults=0
 for c in [Case(field=f,value=0x80000000,old=0x7fffffff) for f in range(12)]+[Case(slot=255),Case(field=12),Case(alias=1,field=3,value=0xffffffff)]:
  programs=streams(context(c));done=verify(programs[0],c)
  for cut in range(done.all_accesses):
   runs=[]
   for i in (0,2,3):
    m=Machine(programs[i],c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError(('Prefix not fired',c,cut))
    runs.append(m)
   assert state(runs[0])==state(runs[1])==state(runs[2]);prefixes+=1
  if c.field in range(12) and c.slot<255:
   for i in (0,2,3):
    m=Machine(programs[i],c);del m.memory[m.s['jtbl_8009D970']+4*c.field]
    try:m.run()
    except Unmapped:faults+=1
    else:raise AssertionError('Missing table backing did not fault')
 offsets=sorted((pc-ENTRY)//4 for pc in visited);assert offsets==list(range(167)),set(range(167))-set(offsets)
 out=dict(function=p.FN,cases=count,executions=count*4,all167_retail_words_visited=True,full_RAM_including_incoming_homes_checked=True,negative_slots_backed_guest_only=True,noncanonical_argument_words_narrowed=True,original_status_and_mode_aliases_checked=True,raw_return_value_unspecified=True,raw_private_switch_case11_PC_adjusted=True,literal_access_prefix_triples=prefixes,literal_table_backing_faults=faults,raw_fault_PC_and_delay_state_parity_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'guest-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
