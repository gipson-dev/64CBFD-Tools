"""Original dispatcher, transforms, factory, copy and positional sound queue."""
from tools.experiments import game_record_column_effect_15013778_packet as target_packet
from dataclasses import replace
from unittest.mock import patch
import itertools,json,math,struct
from tools.tests import game_record_column_effect_15013778_reference as g
from tools.experiments.game_actor_classifier_candidates import sections
CALLER=0x15013000;TABLE=0x80082e30;COUNT=0x800d3094;BASE=0x800d3098;ACCUM=0x800dcdc4;SUM=0x800dcd90
SIN=0x150ad780;COS=0x150ad78c;ALLOC=0x15167a68;ZERO=0x100226f0;RATIO=0x10019ab0;QUEUE=0x10011624;SOUND_COUNT=0x80042760;SOUND_TABLE=0x80041fe0
def coefficient():
 a,b=sections(g.O/'baseline/conker/build/conker.us.elf')['.game_data'];p=0x8009f6c0;raw=b[p-a:p-a+4];rom=(g.R/'conker/conker.us.bin').read_bytes();off=0x2275e0+p-0x80082b20;assert raw==rom[off:off+4];return g.floating(int.from_bytes(raw,'big'))
COEF=coefficient();rounded=lambda x:g.floating(g.bits(x))
def trig(t,v):return g.bits(math.sin(g.floating(v))if t==SIN else math.cos(g.floating(v)))
def rotation(c):
 r=rounded;angles=[r(g.floating(v)*COEF)for v in(*c.angles,0)];pairs=[(g.floating(trig(SIN,g.bits(x))),g.floating(trig(COS,g.bits(x))))for x in angles];(sx,cx),(sy,cy),(sz,cz)=pairs
 return list(map(g.bits,[r(sy*sz),r(sy*cz),-cy,0,r(r(r(cx*cy)*sz)-r(sx*cz)),r(r(r(cx*cy)*cz)+r(sx*sz)),r(cx*sy),0,r(r(r(sx*cy)*sz)+r(cx*cz)),r(r(r(sx*cy)*cz)-r(cx*sz)),r(sx*sy),0,0,0,0,1]))
def transform(c,m,a):
 xyz=list(map(g.floating,a[1:4]));out=[];r=rounded
 for axis in range(3):
  f=lambda i:g.floating(g.get(m,a[0]+4*i+axis*4))
  left=r(r(f(0)*xyz[0])+r(f(4)*xyz[1]));right=r(r(f(8)*xyz[2])+f(12));out.append(g.bits(left+right))
 return out
class Connected(g.Oracle):
 def __init__(self,w,c,index=0,drop=False,empty=False,null=False):
  super().__init__(w,c);self.entry=CALLER;self.current_pc=CALLER;self.index=index;self.drop=drop
  for name,entry in(('func_15013000',CALLER),('func_150A8050',g.ROTATE),('func_150A7960',g.TRANSFORM),('func_15149130',g.FACTORY),('memcpy',g.COPY),('func_1000FA64',g.SOUND)):
   b=(g.O/(name+'-original.bin')).read_bytes();self.code.update(zip(range(entry,entry+len(b),4),struct.unpack('>%dI'%(len(b)//4),b)))
  for p,n in((COUNT-16,48),(BASE-16,48),(ACCUM-16,48),(SUM-16,48),(TABLE-16,256),(0x8009f6c0-16,48),(SOUND_COUNT-16,48),(SOUND_TABLE-16,0x30*32+32)):self.memory.update({p+i:(i*29+90)&255 for i in range(n)})
  for p,v in((COUNT,0 if empty else 1),(BASE,c.record),(ACCUM,0x87654321),(SUM,0x421c0000),(TABLE+136,0 if null else g.ENTRY),(0x8009f6c0,g.bits(COEF)),(SOUND_COUNT,index)):g.put(self.memory,p,v)
  self.initial=dict(self.memory);self.r[4]=0xabcdef01
 def record_call(self,t):
  if t in(SIN,COS):a=(self.f[12],)
  elif t in(CALLER,g.ENTRY,ALLOC,ZERO,RATIO,QUEUE):a=tuple(map(g.u32,self.arguments({CALLER:0,g.ENTRY:1,ALLOC:6,ZERO:2,RATIO:1,QUEUE:4}[t])))
  else:return super().record_call(t)
  self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):
  assert t in(SIN,COS,ALLOC,ZERO,RATIO,QUEUE),hex(t)
  c=self.c;a=self.calls[-1][1];value=0xa5000002;float_result=None
  if t in(SIN,COS):float_result=trig(t,a[0])
  elif t==ALLOC:value=c.output if c.outcome else 0
  elif t==ZERO:
   assert a[1]==16
   for i in range(16):g.store(self.memory,a[0]+i,0,1)
  elif t==RATIO:assert a==(0,);float_result=g.bits(1.0)
  else:
   assert a==(SOUND_TABLE,SOUND_COUNT,self.index,self.index+1)
   g.store(self.memory,SOUND_TABLE+self.index*48+36,0xbeef,2)
   if self.drop:g.store(self.memory,SOUND_COUNT,self.index)
  for i in range(1 if t in(SIN,COS,RATIO)else 2 if t==ZERO else 4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=value;self.hi,self.lo=0xa5000010,0xa5000011
  if float_result is not None:self.f[0]=float_result
def sound_effects(m,a,index,drop):
 if index>=32:return
 g.store(m,SOUND_COUNT,index+1);p=SOUND_TABLE+48*index
 for off,v,n in((0,a[0],2),(2,a[1],2),(4,a[2],2),(6,a[3],2),(8,a[5],2),(10,a[6],2),(12,a[4],4),(16,26,4),(20,a[7],4),(24,a[8],4),(28,a[9],4),(32,a[11],2),(34,0,1),(35,0,1),(36,0,4),(40,0,2),(44,g.bits(1.0),4)):g.store(m,p+off,v,n)
 g.store(m,p+36,0xbeef,2)
 if drop:g.store(m,SOUND_COUNT,index)
 else:g.store(m,p+16,0x101a)
def expected(c,initial,index=0,drop=False,empty=False,null=False):
 memory=dict(initial);g.put(memory,ACCUM,0);g.put(memory,SUM,0)
 if empty or null:return g.public(memory),[],[]
 model=g.Semantics(replace(c,phase=c.phase-40),initial=memory)
 with patch.object(g,'matrix_values',rotation),patch.object(g,'endpoint_values',transform):model.run()
 calls=[(g.ENTRY,(c.record,))]
 for t,a in model.calls:
  calls.append((t,a))
  if t==g.ROTATE:
   for v in(*c.angles,0):v=g.bits(g.floating(v)*COEF);calls.extend([(SIN,(v,)),(COS,(v,))])
  elif t==g.FACTORY:
   calls.append((ALLOC,(35,0,92,1,255,1)))
   if c.outcome:calls.append((ZERO,(c.output+20,16)))
  elif t==g.SOUND and index<32:
   calls.extend([(RATIO,(0,)),(QUEUE,(SOUND_TABLE,SOUND_COUNT,index,index+1))]);sound_effects(model.m,a,index,drop)
 return g.public(model.m),calls,model.observed
def main():
 target_packet.prepare()
 streams=g.streams();visits=set();count=0
 for height,angle,outcome,index,drop,phase in itertools.product((-32768,-3,0,1,32767),(0,45),(0,1),(0,31,32),(False,True),(0,8)):
  c=g.Case(height=height,angles=(g.bits(float(angle)),g.bits(float(-angle))),outcome=outcome,phase=phase);machines=[]
  for i,w in enumerate(streams):
   m=Connected(w,c,index,drop);wanted=expected(c,m.initial,index,drop);assert g.finish(m)is None
   assert(g.public(m.memory),m.calls,m.observed)==wanted,(i,c,index,drop,'connected',m.calls,wanted[1],m.observed,wanted[2])
   assert all(m.r[j]==m.initial_gpr[j]for j in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:];visits.update(m.visits);machines.append(m)
  assert g.state(machines[0])==g.state(machines[2]);count+=1
 for empty,null in((True,False),(False,True)):
  for w in streams:
   c=g.Case();m=Connected(w,c,empty=empty,null=null);assert g.finish(m)is None;assert(g.public(m.memory),m.calls,m.observed)==expected(c,m.initial,empty=empty,null=null);visits.update(m.visits)
 regions={'caller':(CALLER,45),'target':(g.ENTRY,125),'rotation':(g.ROTATE,84),'point':(g.TRANSFORM,40),'factory':(g.FACTORY,49),'copy':(g.COPY,11),'sound_queue':(g.SOUND,109)};reached={n:len({p for p in visits if a<=p<a+4*k})for n,(a,k)in regions.items()}
 assert reached['caller']==45 and reached['target']==125 and reached['rotation']==83 and reached['point']==40 and reached['copy']==11,reached
 q=dict(cases=count,executions=3*count,empty_or_null_callback_executions=6,original_words_present={n:k for n,(_,k)in regions.items()},original_words_reached=reached,original_caller_rotation_point_factory_copy_sound_queue_executed=True,sound_queue_full_success_and_drop_paths=True,independent_matrix_point_packet_queue_memory_model_equal=True,external_trig_allocator_zero_ratio_and_queue_provider_contracts_explicit=True,actual_sound_hardware_or_callback_execution_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
 (g.O/'replay-connected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
