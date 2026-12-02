from tools.experiments import game_ground_ring_spawner_1515af90_packet as target_packet
"""Execute the original 161-word collision selector with its inlined structure-copy loops."""
import itertools,json,struct
from tools.tests import game_ground_ring_spawner_1515af90_guest as g
from tools.tests import game_ground_ring_spawner_1515af90_connected as connected
FIRST,SECOND=0x15046460,0x150450CC
POS,RESULT=0x90000,0x90100
class QueryMachine(g.Machine):
 def __init__(self,c,first,second,h1,h2,early=False,partial=False):
  self.c=c;self.answers=(first,second);self.heights=(h1,h2);self.partial=partial;self.provider_calls=[]
  mem=g.fixture(c);mem.update({POS+i:(i*17+c.seed)&255 for i in range(384)})
  for off,value in((0,g.bits(1.25)),(4,g.bits(9. if early else 10.)),(8,g.bits(-3.25))):g.put(mem,POS+off,value)
  self.initial_result=g.data(mem,RESULT,36);self.expected=bytearray(self.initial_result);self.expected_return=0
  if early:self.expected[28]&=253
  else:
   a,b=self.result(0),self.result(1)
   # Retail narrows provider status to a byte before selecting.
   x,y=bool(first&255),bool(second&255)
   self.expected_return=int(x or y)
   choose=0 if x and not y else 1 if y and not x else 0 if g.floating(h2)<g.floating(h1)else 1
   self.expected=bytearray((a,b)[choose])
   if not(x or y):self.expected[28]&=253
  words=struct.unpack('>161I',(g.r.O/'original-func_1504697C.bin').read_bytes())
  code={g.COPY+i*4:w for i,w in enumerate(connected.original(g.COPY,11))}
  g.Machine.__init__(self,words,c,mem,entry=g.QUERY,connected=code,arguments=(POS,0xABCD1234,g.bits(10.),RESULT))
 def result(self,index):
  b=bytearray(self.initial_result if self.partial else bytes((self.c.seed+index*37+i*11)&255 for i in range(36)))
  b[:4]=self.heights[index].to_bytes(4,'big');return bytes(b)
 def record_call(self,t):
  assert t in(FIRST,SECOND,g.COPY),hex(t)
  n=4 if t==FIRST else 3;a=tuple(map(g.u32,self.arguments(n)));self.calls.append((t,a))
  if t==g.COPY:assert a[2]==36
  else:
   assert (a[:3]==(POS,0x1234,g.bits(10.)))if t==FIRST else(a[:2]==(POS,g.bits(10.)))
   self.provider_calls.append(t)
 def hook(self,t):
  assert t in(FIRST,SECOND);index=0 if t==FIRST else 1;a=self.calls[-1][1];p=a[-1]
  assert g.data(self.memory,p,36)==self.initial_result
  for i,v in enumerate(self.result(index)):self.memory[p+i]=v
  for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
  self.f[:20]=[0xA5000000+i for i in range(20)];self.r[2]=g.u32(self.answers[index])
  for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
def main():
 target_packet.prepare()
 count=0;seen=set();copy_seen=set()
 for first,second,heights,early,partial,phase in itertools.product((0,1,0x100,0x80000001),(0,1,0x100,0xFFFFFFFF),((g.bits(2.),g.bits(3.)),(g.bits(3.),g.bits(2.)),(g.bits(-0.),g.bits(0.))),(False,True),(False,True),(0,8)):
  c=g.Case(seed=43,phase=phase);m=QueryMachine(c,first,second,*heights,early=early,partial=partial);m.run()
  assert g.data(m.memory,RESULT,36)==m.expected and m.r[2]==m.expected_return
  assert m.provider_calls==([]if early else[FIRST,SECOND]);seen.update(m.visits&set(range(g.QUERY,g.QUERY+644,4)));copy_seen.update(m.visits&set(range(g.COPY,g.COPY+44,4)));count+=1
 words=struct.unpack('>161I',(g.r.O/'original-func_1504697C.bin').read_bytes());todo=[0];static=set()
 while todo:
  i=todo.pop()
  if i in static:continue
  assert 0<=i<161;static.add(i);w=words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
  if (op==0 and w&63==8):static.add(i+1);continue
  if op==3:static.add(i+1);todo.append(i+2);continue
  if op in(4,5,20,21)or(op==17 and rs==8):
   static.add(i+1);target=i+1+(((w&65535)^32768)-32768);todo.append(target)
   if not(op==4 and rs==rt):todo.append(i+2)
  else:todo.append(i+1)
 assert seen=={g.QUERY+4*i for i in static} and len(seen)==159 and not copy_seen
 missing=sorted(set(range(g.QUERY,g.QUERY+644,4))-seen);assert missing==[0x15046AAC,0x15046BAC]
 q=dict(original_collision_words=161,reachable_original_words=159,all_statically_reachable_words_reached=True,dead_duplicate_move_addresses=[hex(p)for p in missing],inlined_36_byte_structure_copy_loops=True,cases=count,independent_selection_flag_clear_and_all36_result_bytes_checked=True,provider_return_low_byte_and_threshold_early_exit_checked=True,underlying_geometry_providers_still_modeled=True,source_installed=target_packet.installed(),matching_credit=0)
 (g.r.O/'replay-ground-collision-helper.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
