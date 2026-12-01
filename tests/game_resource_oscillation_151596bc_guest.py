"""Independent scalar model and original ISA, including real cosine lookup.

Finite binary32 RNE screens are not an FCSR emulator. Complete original/C
instruction identity separately preserves the emitted FP and memory order.
"""
from dataclasses import dataclass
from functools import lru_cache
import json,struct
from tools.experiments import game_resource_oscillation_151596bc_compile as r
from tools.experiments import game_resource_oscillation_151596bc_packet as target_packet
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ENTRY,SINE,TICK,TABLE=0x151596BC,0x151423D8,0x800BE9E4,0x8009A220
OWNER,WORK=0x30000,0x90000
u32=lambda x:x&0xFFFFFFFF
s8=lambda x:((x&255)^128)-128
data=lambda m,p,n:bytes(m[p+i]for i in range(n))
get=lambda m,p,n=4:int.from_bytes(data(m,p,n),'big')
def put(m,p,v,n=4):m.update(zip(range(p,p+n),(v&((1<<(n*8))-1)).to_bytes(n,'big')))
public=lambda m:{p:v for p,v in m.items()if not STACK-2048<=p<STACK+2048}
@dataclass(frozen=True)
class Case:
 seed:int=0
 tick:int=1
 mutation:int=0
 height:int=0x3F800000
 maximum:int=0x40000000
 limit:int=0x3F800000
 flags:int=0
 phase:int=0

@lru_cache(None)
def table():
 rom=(r.R/'conker/conker.us.bin').read_bytes();off=0x2275E0+TABLE-0x80082B20
 return rom[off:off+260]
def cosine(a):
 a&=255;idx=64-(a&63)if a&64 else a&63
 v=struct.unpack_from('>I',table(),idx*4)[0]
 return v if a&192 in(0,192)else v^0x80000000
def fixture(c):
 assert OWNER+0xD0<STACK-2048 and WORK>=STACK+2048
 m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-2048,2048)}
 for p,n in((OWNER,0xD0),(WORK,16),(TICK,4)):
  m.update({p+i:(i*29+c.seed*37+91)&255 for i in range(n)})
 m.update(zip(range(TABLE,TABLE+260),table()))
 put(m,TICK,c.tick);put(m,OWNER+0x68,c.flags)
 for off,v in((0x38,11.),(0x3C,12.),(0x44,0.5),(0x4C,13.),(0x50,0.75),(0x54,14.),
              (0xA8,2.),(0xB0,1.25),(0xB4,-0.5),(0xBC,0.25),(0xC4,0.75),(0xC8,-1.5)):
  put(m,OWNER+off,bits(v))
 for off,v in((0x5C,c.height),(0xB8,c.maximum),(0xCC,c.limit)):put(m,OWNER+off,v)
 for i,off in enumerate((0xAC,0xAD,0xAE,0xAF,0xC0,0xC1,0xC2,0xC3)):
  m[OWNER+off]=(c.seed*(17+i*6)+i*47)&255
 return m
def effect(m,c,ordinal):
 if c.mutation&1:
  # Providers can change all phase/rate bytes and the next group's ticks.
  for i,off in enumerate((0xAC,0xAD,0xAE,0xAF,0xC0,0xC1,0xC2,0xC3)):
   m[OWNER+off]=(m[OWNER+off]+ordinal*13+i)&255
  put(m,TICK,u32(c.tick+ordinal*7))
 if c.mutation&2:
  for i,off in enumerate((0xA8,0xB0,0xB4,0xB8,0xBC,0xC4,0xC8,0xCC,0x44,0x50,0x5C)):
   put(m,OWNER+off,bits((ordinal+i-3)*0.125))
  put(m,OWNER+0x68,get(m,OWNER+0x68)^0x2000)
def reference(initial,c):
 m=dict(initial);calls=[];snapshots=[]
 def call(a):
  a&=255;calls.append((SINE,(a,)));snapshots.append((data(m,OWNER,0xD0),get(m,TICK)))
  v=cosine(a);effect(m,c,len(calls));return v
 def f(off):return floating(get(m,OWNER+off))
 def store(off,v):put(m,OWNER+off,bits(v))
 def advance(ph,vel,signed):
  rate=s8(m[OWNER+vel])if signed else m[OWNER+vel]
  m[OWNER+ph]=(m[OWNER+ph]+rate*get(m,TICK))&255
 advance(0xAC,0xAE,True);advance(0xAD,0xAF,True)
 first=call(m[OWNER+0xAC]-64);second=call(m[OWNER+0xAD]-64)
 store(0x38,f(0xA8)+floating(bits(f(0xB0)*floating(first))))
 store(0x3C,f(0xA8)+floating(bits(f(0xB4)*floating(second))))
 if 0.<f(0x5C):
  if f(0xB8)<f(0x5C):put(m,OWNER+0x5C,get(m,OWNER+0xB8))
  amplitude=bits(f(0x5C)*f(0xBC))
  advance(0xC0,0xC2,False);advance(0xC1,0xC3,False)
  first=call(m[OWNER+0xC0]-64);second=call(m[OWNER+0xC1]-64)
  store(0x4C,floating(bits(f(0xC4)*floating(first)))*floating(amplitude))
  store(0x54,floating(bits(f(0xC8)*floating(second)))*floating(amplitude))
 answer=int(not(get(m,OWNER+0x68)&0x2000 and f(0xCC)<floating(bits(f(0x50)+f(0x44)))))
 return m,calls,answer,snapshots
class Oracle(FactoryOracle):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  self.snapshots=[]
  super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=(OWNER,WORK))
 def execute(self,w):
  if w>>26==17 and w>>21&31==16 and w&63==7:
   self.f[w>>6&31]=self.f[w>>11&31]^0x80000000
  else:super().execute(w)
 def record_call(self,t):
  assert t in(SINE,ENTRY),hex(t)
  self.calls.append((t,tuple(map(u32,self.arguments(1 if t==SINE else 2)))))
  if t==SINE:self.snapshots.append((data(self.memory,OWNER,0xD0),get(self.memory,TICK)))
 def hook(self,t):
  assert t==SINE
  v=cosine(self.calls[-1][1][0]);effect(self.memory,self.case,len(self.snapshots))
  for i in range(4):self.put(self.r[29]+i*4,0xB5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
  self.f[:20]=[0xA5000000+i for i in range(20)];self.f[0]=v
  self.hi=self.lo=0xA5000010
def truth():return struct.unpack('>117I',(r.O/'original-func_151596BC.bin').read_bytes())
def load(label='selected'):
 p=(r.R/'conker/build/src/game/generated_185560.c.o')if label=='production'else (target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o'))
 b,refs=r.payload(p,r.FN);syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
 return tuple(r.bound_blob(b,refs,syms))
def corpus():
 heights=(bits(-1.),0,0x80000000,1,0x3F800000,0x40000000,0x7F7FFFFF)
 ticks=(0,1,2,255,0x7FFFFFFF,0x80000000,0xFFFFFFFF)
 for seed in range(512):
  yield Case(seed,ticks[seed%7],seed>>2&3,heights[seed//7%7],bits((seed%5-1)*0.5),bits((seed%9-4)*0.25),0x2000 if seed&1 else 0,(seed&1)*8)
 for limit in(0.,1.25,2.):yield Case(17,1,0,bits(1.),bits(2.),bits(limit),0x2000)
def compare(c,images,connected=False):
 initial=fixture(c);expected,calls,answer,snapshots=reference(initial,c);code={}
 if connected:
  assert c.mutation==0
  b=(r.O/'original-func_151423D8.bin').read_bytes();code=dict(zip(range(SINE,SINE+len(b),4),struct.unpack('>27I',b)))
 machines=[]
 for label,words in images:
  m=Oracle(words,initial,c,connected=code).run()
  assert m.calls==calls,('Calls',label,c,m.calls,calls)
  assert m.snapshots==snapshots,('Snapshots',label,c)
  assert m.r[2]==answer,('Return',label,c,m.r[2],answer)
  assert public(m.memory)==public(expected),('Public',label,c,[(hex(p),v,expected.get(p))for p,v in public(m.memory).items()if v!=expected.get(p)][:8])
  assert m.f[20:]==m.saved_f,('Saved FPR',label,c)
  machines.append(m)
 assert all(x.trace==machines[0].trace for x in machines),('Access order',c)
 return machines
def caller_screen(images):
 count=0
 for seed in range(16):
  c=Case(seed,seed%3,seed%4,bits(1. if seed&1 else -1.),bits(2.),bits(1.),0x2000)
  initial=fixture(c);expected,calls,answer,snapshots=reference(initial,c)
  body=struct.unpack('>74I',(r.O/'original-func_15159594.bin').read_bytes())
  for label,words in images:
   code=dict(zip(range(ENTRY,ENTRY+468,4),words));code[0x151595C4]=code[0x151596A4]=0
   m=Oracle(body,initial,c,entry=0x15159594,connected=code);m.code=WindowCode(m.code,m);m.code.ends=(0x151595C4,0x151596A4)
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Missing caller boundary')
   assert (public(m.memory),m.calls,m.r[2],m.snapshots)==(public(expected),[(ENTRY,(OWNER,WORK))]+calls,answer,snapshots)
  count+=1
 return count
def registered_screen(images):
 rom=(r.R/'conker/conker.us.bin').read_bytes();pc,end=0x15130A0C,0x15130A50
 assert struct.unpack_from('>I',rom,0x22E230)[0]==ENTRY
 body=struct.unpack_from('>17I',rom,pc-0x15000000+0x2D4B0);count=0
 for seed in range(16):
  c=Case(seed,1,seed%4,bits(1.),bits(2.),bits(2. if seed&1 else 0.),0x2000)
  initial=fixture(c);initial[OWNER+0x72]=4;initial.update(zip(range(0x80089760,0x80089800),rom[0x22E220:0x22E2C0]))
  expected,calls,answer,snapshots=reference(initial,c)
  for label,words in images:
   code=dict(zip(range(ENTRY,ENTRY+468,4),words));code[end]=0
   m=Oracle(body,initial,c,entry=pc,connected=code);m.r[7]=0;m.code=WindowCode(m.code,m);m.code.ends=(end,)
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Missing registered boundary')
   assert(public(m.memory),m.calls,m.r[2],m.snapshots,m.r[4],m.r[7])==(public(expected),[(ENTRY,(OWNER,STACK+c.phase+0x48))]+calls,answer,snapshots,OWNER,int(answer==0)),('Registered',label,c)
  count+=1
 return count
def main():
 target_packet.prepare()
 images=[('original',truth()),('production'if target_packet.installed()else'selected',load('production'if target_packet.installed()else'selected'))]
 cases=list(corpus())
 for c in cases:compare(c,images)
 for seed in range(256):compare(Case(seed,1,0),images,True)
 callers=caller_screen(images);registered=registered_screen(images);controls=[]
 for label,i,mask in(('wrong-first-rate',10,1),('wrong-phase',18,1),('wrong-secondary-rate',64,1),('wrong-output',92,4),('wrong-limit',104,4),('bad-return',111,1)):
  bad=list(truth());bad[i]^=mask
  try:
   for c in corpus():compare(c,[(label,bad)])
  except(AssertionError,KeyError,ValueError):controls.append(label)
  else:raise AssertionError(('Ineffective control',label))
 q=dict(function=r.FN,cases=len(cases),executions=len(cases)*2,connected_original_cosine_executions=512,original_caller_cases=callers,original_registered_dispatch_cases=registered,
        complete_public_bytes_calls_returns_provider_snapshots_and_access_order=True,signed_and_unsigned_byte_rates=True,all256_phase_seeds=True,
        finite_binary32_RNE_screen=True,all117_instruction_identity_preserves_FP_and_access_order=True,full_FCSR_emulation=False,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
