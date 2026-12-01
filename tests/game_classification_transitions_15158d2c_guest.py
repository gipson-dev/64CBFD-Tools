"""Independent transition rules, original classifiers and registered caller.

Portable C screens use initialized classification codes and selectors0..4.
Additional arbitrary-byte shift/count cases describe emitted MIPS only.
"""
from dataclasses import dataclass,replace
from functools import lru_cache,reduce
import json,struct
from tools.experiments import game_classification_transitions_15158d2c_compile as r
from tools.experiments import game_classification_transitions_15158d2c_packet as target_packet
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ENTRY=0x15158D2C;HELPERS=(0x15159084,0x15159120,0x15159184,0x15159230,0x151592B8)
RECORD,A,B=0x30000,0x50000,0x60000
CALLBACK=0x15200000;CALLS,SELECT,RULES,ROWS=0x8008AFD0,0x8008B02C,0x800A6200,0x800A62E0
MODE,KEY,SENTINEL=0x800C35EA,0x8008B040,0x800A63A0
RANGES=((RECORD,88),(A,512),(B,512),(RULES,224),(SELECT,20),(ROWS,140),(CALLS,92))
u32=lambda x:x&0xFFFFFFFF
s8=lambda x:((x&255)^128)-128
data=lambda m,p,n:bytes(m[p+i]for i in range(n))
get=lambda m,p,n=4:int.from_bytes(data(m,p,n),'big')
def put(m,p,v,n=4):m.update(zip(range(p,p+n),(v&((1<<(n*8))-1)).to_bytes(n,'big')))
public=lambda m:{p:v for p,v in m.items()if not STACK-2048<=p<STACK+2048}
@dataclass(frozen=True)
class Case:
 seed:int=0
 mutation:int=0
 pattern:int=1
 enabled:int=1
 phase:int=0
 broad:bool=False
@lru_cache(None)
def retail_data():
 rom=(r.R/'conker/conker.us.bin').read_bytes()
 return dict(zip(range(0x80082B20,0x80082B20+189088),rom[0x2275E0:0x2275E0+189088]))
def fixture(c):
 assert all(p+n<=STACK-2048 or p>=STACK+2048 for p,n in RANGES)
 m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-2048,2048)}
 for p,n in RANGES:m.update({p+i:(i*29+c.seed*37+91)&255 for i in range(n)})
 for p in(A,B):
  for i,off in enumerate((0x14,0x18,0x1C,0x28,0x118,0x180)):put(m,p+off,bits((c.seed%17+i-8)*0.5))
  put(m,p+0x84,(0x3B,0x3C,0x8000,0)[c.seed%4],2);put(m,p+0x184,c.seed&31);m[p+0xAD]=c.seed&1;m[p+0x137]=c.seed>>1&1
 put(m,RECORD+0x18,A);m[RECORD+0x1D]=c.seed%5;m[RECORD+0x31]=c.enabled
 for i,off in enumerate(range(0x2C,0x31)):m[RECORD+off]=(c.seed*(i+3))&255 if c.broad else(c.seed+i)%(3 if i<3 else 4 if i==3 else 5)
 for i in range(3):put(m,RECORD+0x20+4*i,bits((c.seed%11+i)*0.25))
 for row in range(5):
  put(m,SELECT+row*4,ROWS+row*28)
  for i in range(28):m[ROWS+row*28+i]=255 if c.pattern==0 or c.pattern==3 and i%5==0 else(i*3+row+c.seed)%23
 for i in range(28):
  put(m,RULES+8*i,0xFFFFFFFF if c.pattern==1 or i%2 else 0)
  put(m,RULES+8*i+4,0xFFFFFFFF if c.pattern==1 or i%3 else 0)
 for i in range(23):put(m,CALLS+i*4,CALLBACK+i*4)
 m[MODE]=c.seed%3
 for p,n in((KEY,2),(SENTINEL,4)):
  for i in range(n):m[p+i]=retail_data()[p+i]
 if c.seed%11==0:
  for actor in(A,B):put(m,actor+0x118,get(m,SENTINEL));put(m,actor+0x184,0);m[actor+0x137]=0
 if c.pattern==2:
  old=mask([m[RECORD+i]for i in range(0x2C,0x31)])
  prefix=reference(m,c,prefix_only=True)[0];new=mask([prefix[RECORD+i]for i in range(0x2C,0x31)])
  for i in range(28):
   put(m,RULES+i*8,old if i%3 else old&(old-1))
   put(m,RULES+i*8+4,new if i%4 else new&(new-1))
 return m
def mask(values):return reduce(int.__or__,(1<<((v+k)&31)for v,k in zip(values,(0,3,6,9,13))),0)
def result(t,m,a,c,connected):
 n=HELPERS.index(t)
 if not connected:
  v=(c.seed//(1+n*3))%(2 if n<3 else 3 if n==3 else 5)
  if c.broad:v=(c.seed*17+n*47)&255
  return 0xABCD0000|v
 actor=a[0];f=lambda off:floating(get(m,actor+off));mode=a[1]if n!=3 else 0
 if n==0:
  if mode in(2,3):return 0
  return int((f(0x118)==floating(get(m,SENTINEL))and get(m,actor+0x184)&10==0)or f(0x118)<f(0x18)or m[actor+0x137]!=0)
 if n==1:return int(mode in(2,3)or f(0x180)<floating(bits(f(0x118)-35.)))
 if n==2:return int(not(mode in(2,3)and m[MODE]!=1)and floating(bits(f(0x118)-75.))<f(0x18))
 if n==3:
  same=all(floating(get(m,a[1]+4*i))==f(0x14+4*i)for i in range(3))
  return 0 if same else 2 if a[2]in(1,2)else 1
 return 3 if mode==0 and get(m,actor+0x84,2)in(m[KEY],m[KEY+1])else 2 if m[actor+0xAD]else 1 if f(0x28)!=0. else 4
def effect(m,c,ordinal):
 if c.mutation&1:
  put(m,RECORD+0x18,B if ordinal&1 else A);m[RECORD+0x1D]=(m[RECORD+0x1D]+1)%5;m[RECORD+0x31]^=1
  for i,off in enumerate(range(0x2C,0x31)):m[RECORD+off]=(ordinal+i+c.seed)%(3 if i<3 else 4 if i==3 else 5)
  for p in(A,B):
   for i,off in enumerate((0x14,0x18,0x1C)):put(m,p+off,(0,0x80000000,0x7FC12345,0x7F812345,0x3F800000,1)[(ordinal+i+c.seed)%6])
 if c.mutation&2:
  j=(ordinal*7+c.seed)%28;put(m,RULES+j*8,0xFFFFFFFF if ordinal&1 else 0);put(m,RULES+j*8+4,0xFFFFFFFF if ordinal%3 else 0)
  for row in range(5):
   put(m,SELECT+row*4,ROWS+((row+ordinal)%5)*28)
   m[ROWS+row*28+j]=255 if ordinal%4==0 else(ordinal+row)%23
  put(m,CALLS+(ordinal%23)*4,CALLBACK+((ordinal+c.seed)%23)*4)
def reference(initial,c,connected=False,prefix_only=False):
 m=dict(initial);calls=[];snapshots=[];before=tuple(m[RECORD+i]for i in range(0x2C,0x31))
 def call(t,a):
  a=tuple(map(u32,a));calls.append((t,a));snapshots.append(data(m,RECORD,88))
  v=result(t,m,a,c,connected)if t in HELPERS else 0xBEEF0000+len(calls)
  if not connected or t not in HELPERS:effect(m,c,len(calls))
  return v
 def classify(n,*args):return call(HELPERS[n],args)&255
 m[RECORD+0x2C]=classify(0,get(m,RECORD+0x18),m[RECORD+0x1D])
 m[RECORD+0x2D]=classify(1,get(m,RECORD+0x18),m[RECORD+0x1D])if m[RECORD+0x2C]==0 else 2
 m[RECORD+0x2E]=(1 if m[RECORD+0x2D]==0 else classify(2,get(m,RECORD+0x18),m[RECORD+0x1D]))if m[RECORD+0x2C]==0 else 0
 v=classify(3,get(m,RECORD+0x18),RECORD+0x20,m[RECORD+0x2F]);actor=get(m,RECORD+0x18);m[RECORD+0x2F]=v;mode=m[RECORD+0x1D]
 for i in range(3):put(m,RECORD+0x20+4*i,get(m,actor+0x14+4*i))
 m[RECORD+0x30]=classify(4,actor,mode)
 if prefix_only:return m,calls,snapshots
 if m[RECORD+0x31]&1:
  new=mask([m[RECORD+i]for i in range(0x2C,0x31)]);old=mask(before)
  for i in range(28):
   handler=s8(m[get(m,SELECT+m[RECORD+0x1D]*4)+i])
   if handler!=-1:
    prior=get(m,RULES+i*8)
    if prior|old==prior:
     following=get(m,RULES+i*8+4)
     if following|new==following:call(get(m,CALLS+handler*4),(RECORD,))
 return m,calls,snapshots
class Oracle(FactoryOracle):
 def __init__(self,words,m,c,entry=ENTRY,connected=None,real=False):
  self.snapshots=[];self.real=real
  super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=(RECORD,))
 def execute(self,w):
  if w>>26==0 and w&63==4:self.r[w>>11&31]=u32(self.r[w>>16&31]<<(self.r[w>>21&31]&31));self.r[0]=0
  else:super().execute(w)
 def record_call(self,t):
  assert t in HELPERS or t==ENTRY or CALLBACK<=t<CALLBACK+92,hex(t)
  self.calls.append((t,tuple(map(u32,self.arguments(3 if t==HELPERS[3]else 2 if t in HELPERS else 1)))))
  if t!=ENTRY:self.snapshots.append(data(self.memory,RECORD,88))
 def hook(self,t):
  a=self.calls[-1][1];v=result(t,self.memory,a,self.case,False)if t in HELPERS else 0xBEEF0000+len(self.snapshots)
  effect(self.memory,self.case,len(self.snapshots))
  for i in range(4):self.put(self.r[29]+i*4,0xB5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
  self.f[:20]=[0xA5000000+i for i in range(20)];self.r[2]=u32(v);self.hi=self.lo=0xA5000010
def truth():return struct.unpack('>158I',(r.O/'original-func_15158D2C.bin').read_bytes())
def load(label='selected'):
 p=r.R/'conker/build/src/game/generated_185560.c.o'if label=='production'else (target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o'))
 b,refs=r.payload(p,r.FN);syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
 return tuple(r.bound_blob(b,refs,syms))
def corpus():
 for seed in range(256):yield Case(seed,seed>>2&3,seed>>4&3,(0,1,254,255)[seed&3],(seed&1)*8)
 for pattern in(0,1,2,3):yield Case(17,0,pattern,1)
def compare(c,images,real=False):
 initial=fixture(c);expected,calls,snapshots=reference(initial,c,real);code={}
 if real:
  for fn in HELPERS:
   b=(r.O/('original-func_'+f'{fn:X}'+'.bin')).read_bytes();code.update(zip(range(fn,fn+len(b),4),struct.unpack('>'+str(len(b)//4)+'I',b)))
 machines=[]
 for label,words in images:
  m=Oracle(words,initial,c,connected=code,real=real).run()
  assert m.calls==calls,('Calls',label,c,m.calls[:8],calls[:8])
  assert m.snapshots==snapshots,('Snapshots',label,c)
  assert public(m.memory)==public(expected),('Public',label,c,[(hex(p),v,expected.get(p))for p,v in public(m.memory).items()if v!=expected.get(p)][:8])
  assert m.f[20:]==m.saved_f
  machines.append(m)
 def trace(m):return[e for e in m.trace if not STACK-2048<=e[1]<STACK+2048]
 assert all(trace(m)==trace(machines[0])for m in machines),('Access order',c)
 return machines
def caller_screen(images):
 pc,end=0x15167168,0x15167178;rom=(r.R/'conker/conker.us.bin').read_bytes();body=struct.unpack_from('>4I',rom,pc-0x15000000+0x2D4B0);count=0;slot=0x70000
 assert struct.unpack_from('>I',rom,0x2308C0)[0]==ENTRY
 for seed in range(16):
  c=Case(seed,seed&3,1,1);initial=fixture(c);put(initial,slot,0);expected,calls,snapshots=reference(initial,c);put(expected,slot,get(initial,RECORD+8))
  for label,words in images:
   code=dict(zip(range(ENTRY,ENTRY+632,4),words));code[end]=0;m=Oracle(body,initial,c,entry=pc,connected=code);m.r[16]=RECORD;m.r[17]=slot;m.r[25]=ENTRY;m.code=WindowCode(m.code,m);m.code.ends=(end,)
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Missing dispatcher boundary')
   assert(public(m.memory),m.calls,m.snapshots)==(public(expected),[(ENTRY,(RECORD,))]+calls,snapshots)
  count+=1
 return count
def main():
 target_packet.prepare()
 images=[('original',truth()),('production'if target_packet.installed()else'selected',load('production'if target_packet.installed()else'selected'))];cases=list(corpus())
 for c in cases:compare(c,images)
 for seed in range(64):compare(Case(seed,seed&3,1,1),images,True)
 for seed in range(32):compare(Case(seed,0,1,1,broad=True),images)
 callers=caller_screen(images);controls=[]
 for label,i,maskbit in(('wrong-classifier-input',21,1),('wrong-position',55,4),('wrong-rule-mask',131,4),('wrong-handler',138,4),('wrong-bound',96,1),('live-old-byte',99,0x01C00000)):
  bad=list(truth());bad[i]^=maskbit
  try:
   for c in cases:compare(c,[(label,bad)])
  except(AssertionError,KeyError,ValueError):controls.append(label)
  else:raise AssertionError(('Ineffective control',label,i))
 q=dict(function=r.FN,cases=len(cases),executions=len(cases)*2,connected_original_classifier_executions=128,original_registered_dispatch_cases=callers,guest_only_arbitrary_byte_executions=64,complete_public_bytes_calls_record_snapshots_and_access_order=True,void_callback_return_ignored=True,loop28_and_live_selector_rule_and_handler_mutations=True,initialized_C_shift_domain=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
