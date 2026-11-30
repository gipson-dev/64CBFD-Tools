"""Original dispatcher, spatial helpers, sound queue, factory wrappers and copy."""
from tools.experiments import game_record_preset_effect_150139ac_packet as target_packet
from dataclasses import replace
import itertools,json,struct
from tools.tests import game_record_preset_effect_150139ac_reference as g
from tools.tests import game_spatial_leaf_lookup_oracle as spatial
CALLER=0x15013000;TABLE=0x80082e30;COUNT=0x800d3094;BASE=0x800d3098;ACCUM=0x800dcdc4;SUM=0x800dcd90
CONTEXT=0x150a49f4;ROOTLINK=0x800dbe48;SPATIAL=0x70000;BASEFACT=0x15149130;ALLOC=0x15167a68;ZERO=0x100226f0
RATIO=0x10019ab0;QUEUE=0x10011624;SOUND_COUNT=0x80042760;SOUND_TABLE=0x80041fe0
def spatial_memory(c,plan):
 s=spatial.Case(plan=plan,radius=10);m=spatial.fixture(s);out={SPATIAL+p-spatial.BASE:v for p,v in m.items()if spatial.BASE<=p<spatial.BASE+160};root=spatial.read(m,ROOTLINK)
 for i,v in enumerate((root+SPATIAL-spatial.BASE if root else 0).to_bytes(4,'big')):out[ROOTLINK+i]=v
 return out
def sound_effects(m,a,index,drop):
 if index>=32:return
 g.store(m,SOUND_COUNT,index+1);p=SOUND_TABLE+48*index
 for off,v,n in((0,a[0],2),(2,a[1],2),(4,a[2],2),(6,a[3],2),(8,a[5],2),(10,a[6],2),(12,a[4],4),(16,a[10]|0x12 if a[7]else(a[10]&0x108)|2,4),(20,a[7],4),(24,a[8],4),(28,a[9],4),(32,a[11],2),(34,0,1),(35,0,1),(36,0,4),(40,0,2),(44,g.bits(1.0),4)):g.store(m,p+off,v,n)
 g.store(m,p+36,0xbeef,2)
 if drop:g.store(m,SOUND_COUNT,index)
 else:g.store(m,p+16,(a[10]|0x12 if a[7]else(a[10]&0x108)|2)|0x1000)
class Connected(g.Oracle):
 def __init__(self,w,c,plan=1,index=0,drop=False,empty=False,null=False):
  super().__init__(w,c);self.entry=CALLER;self.current_pc=CALLER;self.target_home-=40;self.index=index;self.drop=drop
  for name,entry in(('func_15013000',CALLER),('func_1510F800',g.SET),('func_1510FD20',g.QUERY),('func_151491F4',g.FACTORY),('func_15149130',BASEFACT),('memcpy',g.COPY),('func_1000FA64',g.SOUND)):
   b=(g.O/(name+'-original.bin')).read_bytes();self.code.update(zip(range(entry,entry+len(b),4),struct.unpack('>%dI'%(len(b)//4),b)))
  for p,n in((COUNT-16,48),(BASE-16,48),(ACCUM-16,48),(SUM-16,48),(TABLE-16,256),(SOUND_COUNT-16,48),(SOUND_TABLE-16,0x30*32+32)):self.memory.update({p+i:(i*29+90)&255 for i in range(n)})
  for p,v in((COUNT,0 if empty else 1),(BASE,c.record),(ACCUM,0x87654321),(SUM,0x421c0000),(TABLE+168,0 if null else g.ENTRY),(SOUND_COUNT,index)):g.put(self.memory,p,v)
  self.memory.update(spatial_memory(c,plan));self.initial=dict(self.memory);self.r[4]=0xabcdef01
 def record_call(self,t):
  counts={CALLER:0,g.ENTRY:1,CONTEXT:1,BASEFACT:9,ALLOC:6,ZERO:2,RATIO:1,QUEUE:4}
  if t not in counts:
   super().record_call(t)
   if t==g.SOUND:g.mutate(self.memory,self.c,4)
   return
  a=tuple(map(g.u32,self.arguments(counts[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):
  assert t in(CONTEXT,ALLOC,ZERO,RATIO,QUEUE),hex(t)
  c=self.c;a=self.calls[-1][1];value=0xa5000002;float_result=None
  if t==CONTEXT:assert a==(0,);g.mutate(self.memory,c,1)
  elif t==ALLOC:g.mutate(self.memory,c,8);value=c.output if c.outcome else 0
  elif t==ZERO:
   assert a[1]==16
   for i in range(16):g.store(self.memory,a[0]+i,0,1)
  elif t==RATIO:assert a==(0,);float_result=g.bits(1.0)
  else:
   assert a==(SOUND_TABLE,SOUND_COUNT,self.index,self.index+1);g.store(self.memory,SOUND_TABLE+self.index*48+36,0xbeef,2)
   if self.drop:g.store(self.memory,SOUND_COUNT,self.index)
  for i in range(1 if t==RATIO else 2 if t==ZERO else 4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=value;self.hi,self.lo=0xa5000010,0xa5000011
  if float_result is not None:self.f[0]=float_result
def expected(c,initial,index=0,drop=False,empty=False,null=False):
 m=dict(initial);g.put(m,ACCUM,0);g.put(m,SUM,0)
 if empty or null:return g.public(m),[],[]
 probe=dict(m)
 if g.get(probe,c.preset+52,1):g.mutate(probe,c,1)
 leaf=spatial.reference(probe,spatial.Case(x=g.short(g.get(probe,c.record,2)),z=g.short(g.get(probe,c.record+4,2))))
 cm=replace(c,phase=c.phase-40,leaf=leaf,sound_result=0xbeef if index<32 and not drop else 0);model=g.Semantics(cm,initial=m);model.run();calls=[(g.ENTRY,(c.record,))]
 for t,a in model.calls:
  calls.append((t,a))
  if t==g.SET:calls.append((CONTEXT,(0,)))
  elif t==g.FACTORY:
   calls.extend([(BASEFACT,(300,0xffffffff,6,0xffffffff,0,10,112,255,0)),(ALLOC,(35,0,152,1,255,1))])
   if c.outcome:calls.append((ZERO,(c.output+20,16)))
  elif t==g.SOUND and index<32:
   calls.extend([(RATIO,(0,)),(QUEUE,(SOUND_TABLE,SOUND_COUNT,index,index+1))]);sound_effects(model.m,a,index,drop)
 return g.public(model.m),calls,model.observed
def main():
 target_packet.prepare()
 streams=g.streams();visits=set();count=0
 corpus=[]
 for mode,enabled,plan,outcome,qstate,position in itertools.product(range(4),(0,1),(0,2,5,7),(0,1),((0,False),(0,True),(32,False)),(0,25)):
  corpus.append((g.Case(mode=mode,spatial=enabled,sound=enabled,outcome=outcome,dims=(position,-17,-position)),plan,*qstate))
 # The executed original query is read-only; only external leaves mutate here.
 for mutation in(1,4,8,13):corpus.append((g.Case(mutation=mutation,dims=(0,0,0)),1,0,False))
 for c,plan,index,drop in corpus:
  ms=[]
  for i,w in enumerate(streams):
   m=Connected(w,c,plan,index,drop);wanted=expected(c,m.initial,index,drop);assert g.finish(m)is None
   assert(g.public(m.memory),m.calls,m.observed)==wanted,(i,c,plan,index,drop,m.calls,wanted[1],m.observed,wanted[2])
   assert all(m.r[j]==m.initial_gpr[j]for j in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:];visits.update(m.visits);ms.append(m)
  assert g.state(ms[0])==g.state(ms[1])==g.state(ms[2]);count+=1
 for empty,null in((True,False),(False,True)):
  for w in streams:
   c=g.Case();m=Connected(w,c,empty=empty,null=null);assert g.finish(m)is None;assert(g.public(m.memory),m.calls,m.observed)==expected(c,m.initial,empty=empty,null=null);visits.update(m.visits)
 regions={'caller':(CALLER,45),'target':(g.ENTRY,163),'spatial_setter':(g.SET,8),'spatial_query':(g.QUERY,68),'factory_wrapper':(g.FACTORY,28),'factory':(BASEFACT,49),'copy':(g.COPY,11),'sound_queue':(g.SOUND,109)};reached={n:len({p for p in visits if a<=p<a+4*k})for n,(a,k)in regions.items()}
 assert reached['caller']==45 and reached['target']==163 and reached['spatial_setter']==8 and reached['copy']==11,reached
 q=dict(cases=count,executions=3*count,empty_or_null_callback_executions=6,original_words_present={n:k for n,(_,k)in regions.items()},original_words_reached=reached,original_spatial_query_factory_wrappers_sound_queue_and_copy_executed=True,spatial_relative_links_and_sound_queue_full_drop_success=True,all112_packet_bytes_and_public_state_equal=True,external_context_allocator_zero_ratio_and_queue_contracts_explicit=True,hardware_audio_and_full_level_gameplay_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
 (g.O/'replay-connected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
