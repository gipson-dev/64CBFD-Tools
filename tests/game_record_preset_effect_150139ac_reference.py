"""Independent preset snapshot, reload, alias and copied-byte contracts."""
from tools.experiments import game_record_preset_effect_150139ac_packet as target_packet
from pathlib import Path
from dataclasses import dataclass
from functools import cache
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_record_column_effect_15013778_reference import FactoryOracle,STACK,put,get,store,data,public,bits,floating,rounded,short,u32,MemoryBoundary,AccessBoundary,payload,bound_blob
ENTRY=0x150139ac;SET=0x1510f800;QUERY=0x1510fd20;SOUND=0x1000fa64;FACTORY=0x151491f4;COPY=0x10022ec0
TABLE=0x80095fa0;COEFS=(0x80096648,0x8009664c);RECORD=0x30000;OUTPUT=0x50000
HOLES=(67,70,71,*range(76,96),102,103);FIELDS=[i for i in range(112)if i not in HOLES]
@cache
def calibration():return json.loads((O/'bindings.json').read_bytes())
@dataclass(frozen=True)
class Case:
 mode:int=0;index:int=0;dims:tuple=(23,-17,31);width:int=-32768;height:int=32767;extent:int=-123
 spatial:int=1;sound:int=1;leaf:int=0x60000;sound_result:int=0xabcdef12;outcome:int=1;mutation:int=0;flag:int=0xa5
 phase:int=0;seed:int=0;fault:int=0;alias:int=0;real:bool=False;coefs:tuple=()
 @property
 def record(self):return RECORD
 @property
 def preset(self):return u32(TABLE+u32(self.index*56))
 @property
 def output(self):return self.record-40 if self.alias==1 else TABLE-40 if self.alias==2 else OUTPUT
def fixture(c):
 m={STACK+c.phase+i:(i*17+165+c.seed*29)&255 for i in range(-2048,2048)}
 for p,n in((TABLE-64,512),(COEFS[0]-16,48),(RECORD-64,320),(OUTPUT-32,256)):m.update({p+i:(i*29+90)&255 for i in range(n)})
 for i,v in enumerate((*c.dims,c.width,c.height,c.extent)):put(m,c.record+2*i,v,2)
 put(m,c.record+24,c.index);m[c.record+21]=42<<2|c.mode;m[c.record+22]=c.flag
 for p,v in zip(COEFS,c.coefs or tuple(calibration()['retail_float_bits']['D_'+f'{p:08X}']for p in COEFS)):put(m,p,v)
 if c.real:
  for i,v in enumerate(calibration()['retail_preset_bytes']):m[TABLE+i]=v
 else:
  for row in range(6):
   p=TABLE+56*row
   for i,off in enumerate((0,4,8,12,16,24,28,32,36,40,44)):put(m,p+off,bits((row+1)*(i+1)/8.0))
   put(m,p+20,-32760+row,2);put(m,p+22,32700+row,2)
   for i,v in enumerate((row*41,255-row*13,128+row)):m[p+48+i]=v
   m[p+51]=c.sound;m[p+52]=c.spatial
 holes={1:(c.record+22,1),2:(c.record+24,4),3:(c.record+6,2),4:(c.record+10,2),5:(c.record+8,2),6:(c.record+2,2),7:(COEFS[0],4),8:(COEFS[1],4),9:(c.preset+4,4),10:(c.preset+52,1),11:(c.preset+51,1),12:(c.output+49,1)}
 if c.fault:
  p,n=holes[c.fault]
  for i in range(n):m.pop(p+i,None)
 return m
def mutate(m,c,stage):
 if c.mutation&stage:
  for i,v in enumerate((-32768,32767,-1)if stage==1 else(32767,-32768,1234)):store(m,c.record+2*i,v,2)
  store(m,c.record+24,5);store(m,c.preset+51,0 if stage==1 else 255,1)
  store(m,c.preset+4,bits(float(stage)));store(m,c.preset+48,stage*17,1);store(m,COEFS[1],bits(float(-stage)))
def initialize(m,p):
 store(m,p+14,300,2)
 for off,v in((13,0),(16,255),(17,6),(18,255),(19,10)):store(m,p+off,v,1)
 for i in range(16):store(m,p+20+i,0,1)
class Semantics:
 def __init__(self,c,initial=None):self.c=c;self.m=fixture(c)if initial is None else dict(initial);self.calls=[];self.observed=[]
 def run(self):
  c=self.c;m=self.m;r=c.record;packet=STACK+c.phase-192+80
  flag=get(m,r+22,1);index=get(m,r+24);store(m,r+22,flag|4,1);store(m,packet,r);store(m,packet+12,0)
  mode=get(m,r+21,1)&3
  if mode==3:area=bits(1.0);upper=bits(1000.0)
  else:
   width=short(get(m,r+6,2))
   if mode==2:area=bits(rounded(float(width*short(get(m,r+10,2))))*4.0)
   else:area=bits(rounded(float(width*width))*floating(get(m,COEFS[0])))
   upper=bits(float(short(get(m,r+8,2))+short(get(m,r+2,2))))
  store(m,packet+4,area);store(m,packet+16,upper);p=u32(TABLE+u32(index*56))
  for src,dst in((4,20),(8,24),(12,28),(16,32),(24,40),(28,44)):store(m,packet+dst,get(m,p+src))
  spatial=get(m,p+52,1)
  for src,dst,n in((20,36,2),(22,38,2),(32,48,4),(36,52,4),(40,56,4),(44,60,4),(0,8,4),(48,64,1),(49,65,1),(50,66,1)):store(m,packet+dst,get(m,p+src,n),n)
  store(m,packet+72,get(m,COEFS[1]))
  for off,n in((96,4),(100,1),(101,1),(104,4)):store(m,packet+off,0,n)
  if spatial:
   self.calls.append((SET,(0,)));mutate(m,c,1);self.calls.append((QUERY,(u32(short(get(m,r,2))),u32(short(get(m,r+4,2))))));mutate(m,c,2);leaf=c.leaf
  else:leaf=0
  store(m,packet+108,leaf)
  if get(m,p+51,1):
   args=(77,short(get(m,r,2)),short(get(m,r+2,2)),short(get(m,r+4,2)),24000,1000,300,0,0,0,0,0);self.calls.append((SOUND,tuple(map(u32,args))));mutate(m,c,4);sound=c.sound_result
  else:sound=0
  store(m,packet+68,sound,2);self.observed.append(('factory-packet',data(m,packet,112)));self.calls.append((FACTORY,(300,0xffffffff,6,0,10,112,255,0)));mutate(m,c,8)
  if c.outcome:
   initialize(m,c.output);self.calls.append((COPY,(c.output+40,packet,112)));b=data(m,packet,112);self.observed.append(('packet',b))
   for i,v in enumerate(b):store(m,c.output+40+i,v,1)
class Oracle(FactoryOracle):
 def __init__(self,w,c):
  self.c=c;self.observed=[];super().__init__(w,fixture(c),c,entry=ENTRY,arguments=(c.record,));self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
 def get(self,p,n):get(self.memory,p,n);return super().get(p,n)
 def put(self,p,v,n):
  if self.recording and(p%n or any(p+i not in self.memory for i in range(n))):raise MemoryBoundary(('W',p,n))
  super().put(p,v,n)
 def record_call(self,t):
  assert t in(SET,QUERY,SOUND,FACTORY,COPY),hex(t)
  a=tuple(map(u32,self.arguments({SET:1,QUERY:2,SOUND:12,FACTORY:8,COPY:3}[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
  if t==FACTORY:self.observed.append(('factory-packet',data(self.memory,self.target_home-112,112)))
  if t==COPY:self.observed.append(('packet',data(self.memory,a[1],112)))
 def hook(self,t):
  c=self.c;m=self.memory;a=self.calls[-1][1];result=0xa5000002
  if t in(SET,QUERY,SOUND):mutate(m,c,{SET:1,QUERY:2,SOUND:4}[t]);result=c.leaf if t==QUERY else c.sound_result if t==SOUND else result
  elif t==FACTORY:
   mutate(m,c,8);result=c.output if c.outcome else 0
   if result:initialize(m,result)
  else:
   for i in range(a[2]):store(m,a[0]+i,get(m,a[1]+i,1),1)
   result=a[0]
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=u32(result)
def streams():
 target_packet.prepare()
 original=list(struct.unpack('>163I',(O/'original-function.bin').read_bytes()));out=[original]
 for name in('qualified-owner.o','replay-proposed-generic.o'):
  b,refs=payload(O/name,'func_150139AC');syms={n:0x10022ec0 if n=='memcpy'else int(n.rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};out.append(bound_blob(b,refs,syms))
 assert all(w==original for w in out);return out
def cases():
 for mode,index,spatial,sound,outcome in itertools.product(range(4),range(6),(0,255),(0,128),(0,1)):yield Case(mode=mode,index=index,spatial=spatial,sound=sound,outcome=outcome)
 for seed in range(256):yield Case(seed=seed,flag=seed,mode=seed&3,sound_result=seed*0x10101)
 for mode,mutation,phase in itertools.product(range(4),range(16),(0,8)):yield Case(mode=mode,mutation=mutation,phase=phase)
 for dim,value in itertools.product(range(6),(-32768,-1,0,1,32767)):
  d=list((*Case().dims,Case().width,Case().height,Case().extent));d[dim]=value;yield Case(dims=tuple(d[:3]),width=d[3],height=d[4],extent=d[5])
 for mode,fault in itertools.product(range(4),range(1,13)):yield Case(mode=mode,fault=fault)
 for alias,mutation,outcome in itertools.product((1,2),(0,1,2,4,8,15),(0,1)):yield Case(alias=alias,mutation=mutation,outcome=outcome)
 for index,mode in itertools.product(range(6),range(4)):yield Case(index=index,mode=mode,real=True)
 for index in(6,0xffffffff,0x20000000,0x20000001):yield Case(index=index)
 for p,v in itertools.product(range(2),(0,0x80000000,0x7fc12345,0x7f800000)):
  a=[calibration()['retail_float_bits']['D_'+f'{p:08X}']for p in COEFS];a[p]=v;yield Case(coefs=tuple(a))
def finish(m):
 try:m.run();return None
 except MemoryBoundary as e:return e.args
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.events,m.current_pc,m.delay_of,m.all_accesses
def main():
 target_packet.prepare()
 ws=streams();visits=[set()for _ in ws];count=faults=0;padding=set()
 for c in cases():
  model=Semantics(c)
  try:model.run();wanted=None
  except MemoryBoundary as e:wanted=e.args
  ms=[]
  for i,w in enumerate(ws):
   m=Oracle(w,c);failure=finish(m);assert(public(m.memory),m.calls,m.observed,failure)==(public(model.m),model.calls,model.observed,wanted),(i,c,m.calls,model.calls,m.observed,model.observed,failure,wanted)
   if failure is None:assert m.r[2]==1 and all(m.r[j]==m.initial_gpr[j]for j in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
   visits[i].update((p-ENTRY)//4 for p in m.visits if ENTRY<=p<ENTRY+652);ms.append(m)
  assert state(ms[0])==state(ms[1])==state(ms[2])
  if model.observed:padding.add(bytes(model.observed[0][1][i]for i in HOLES))
  count+=1;faults+=wanted is not None
 assert all(v==set(range(163))for v in visits),[sorted(set(range(163))-v)for v in visits]
 cuts=0
 for c in(Case(),Case(mode=3,spatial=0,sound=0,outcome=0),Case(mutation=15,phase=8)):
  end=Oracle(ws[0],c);assert finish(end)is None
  for cut in range(end.all_accesses):
   pair=[]
   for w in(ws[0],ws[2]):
    m=Oracle(w,c);m.cut=cut
    try:m.run();raise AssertionError('missed cutoff')
    except AccessBoundary:pair.append(m)
   assert state(pair[0])==state(pair[1]);cuts+=1
 q=dict(cases=count,executions=3*count,fault_cases=faults,reachable_words_per_stream=[len(v)for v in visits],all163_words_executed=True,access_cut_pairs=cuts,padding_patterns=len(padding),all112_bytes_with25_unwritten_bytes_compared=True,all6_retail_presets_and_all4_modes=True,sound_flag_reloaded_after_spatial_helpers=True,staged_record_and_preset_mutations_aliases_and_index_wrap=True,all_stream_complete_machine_and_trace_equal=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
