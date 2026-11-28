"""Complete direct switch streams, actual jump tables, aliases and precise access cuts."""
from pathlib import Path
from tools.experiments import game_preset_pointer_selector_1519003c_packet as target_packet
from dataclasses import dataclass
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments import game_preset_pointer_selector_1519003c_match as objects
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=objects.ENTRY;HIGH=objects.HIGH;LOW=objects.LOW;U=lambda n:n&0xffffffff
MAPPING=objects.retail_map();PRESETS=sorted(set(MAPPING)-{0});INITIALS=(0,1,0x80000000,0xffffffff)
@dataclass(frozen=True)
class Case:
 type:int=0;alias:int=0;pattern:int=0;seed:int=0;phase:int=0;realm:int=0
def owner(c):return(0x30000,0x80040000,0xfffc8000)[c.realm]
def output(c):
 return (0x50000,owner(c)+4,STACK+c.phase+8,PRESETS[c.seed%19],HIGH+4*max(0,min(121,c.type-59)))[c.alias]
def fixture(c):
 a=owner(c);m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-1024,2304)}
 m.update({a+i:(i*29+c.seed*13+0x5a)&255 for i in range(16)})
 m.update({0x50000+i:(i*19+c.seed+0x55)&255 for i in range(16)})
 for base in PRESETS:m.update({base+i:(base+i+c.seed*23)&255 for i in range(4)})
 high,low=objects.tables()
 for base,words in((HIGH,high),(LOW,low)):
  for i,w in enumerate(words):put(m,base+4*i,w)
 put(m,LOW+23*4,0x3f123456)
 if c.alias!=4:put(m,output(c),INITIALS[c.pattern])
 m[a+4]=c.type;return m
def reference(initial,c):
 m=dict(initial);answer=MAPPING[m[owner(c)+4]];put(m,output(c),int(bool(answer)));return m,answer
def public(m):return{p:v for p,v in m.items()if not STACK-1024<=p<STACK+2304}
class Oracle(FactoryOracle):
 def __init__(self,words,c,initial=None,entry=ENTRY,connected=None,arguments=None):
  super().__init__(words,fixture(c)if initial is None else initial,c,entry=entry,arguments=(owner(c),output(c))if arguments is None else arguments,connected=connected)
  self.before=self.r[:];self.before_f=self.f[:];self.fcsr=0x1000000;self.condition=False
 def execute(self,w):
  old=self.own_instruction;self.own_instruction=True
  try:return super().execute(w)
  finally:self.own_instruction=old
 def record_call(self,t):raise AssertionError(('unexpected selector leaf call',hex(t)))
def streams():
 out=[('retail',list(struct.unpack_from('>120I',sections(O/'original-linked.elf')['.text'][1])))]
 for label,path in(('raw','selected-owner.o'),('generic','qualified-owner/selected-generic.o'),('generated','qualified-owner/selected-generated.o')):
  raw,refs=payload(O/path,objects.FN);out.append((label,bound_blob(raw,refs,objects.symbols(refs))))
 assert all(words==out[0][1]for _,words in out);return out
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.fcsr,m.condition,m.calls,m.events,m.trace,m.current_pc,m.delay_of,m.all_accesses
def CFG(words):
 tables=dict(zip((14,15),objects.tables()));todo=[0];seen=set();starts=set()
 while todo:
  i=todo.pop()
  if i in starts:continue
  assert 0<=i<len(words);starts.add(i);seen.add(i);w=words[i];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
  if op==0 and fn==8:
   seen.add(i+1)
   if rs==31:continue
   assert rs in tables;todo.extend((p-ENTRY)//4 for p in tables[rs]);continue
  if op in(4,5,20,21):
   seen.add(i+1);target=i+1+(((w&65535)^32768)-32768)
   if op in(4,20)and rs==rt:todo.append(target)
   elif op in(5,21)and rs==rt:todo.append(i+2)
   else:todo.extend((target,i+2))
  else:assert op not in(2,3);todo.append(i+1)
 return seen
def corpus():
 rows=[]
 for kind,alias,pattern,phase in itertools.product(range(256),(0,1),range(4),(0,8)):
  i=len(rows);rows.append(Case(kind,alias,pattern,i&255,phase,(kind+pattern)%3))
 for kind,phase in itertools.product(range(256),(0,8)):rows.append(Case(kind,2,kind%4,kind,phase,kind%3))
 kinds=sorted({MAPPING.index(p)for p in PRESETS}|{5,23,58,181,255})
 for kind,alias,phase in itertools.product(kinds,(3,4),(0,8)):rows.append(Case(kind,alias,kind%4,kind,phase,kind%3))
 return rows
def main():
 target_packet.prepare()
 routes=streams();words=routes[0][1];reachable=CFG(words);seen=set();cases=corpus();faults=0
 for i,c in enumerate(cases):
  initial=fixture(c);wanted,answer=reference(initial,c);models=[Oracle(ws,c,initial).run()for _,ws in routes]
  for(label,_),m in zip(routes,models):
   assert m.memory==wanted and m.r[2]==answer,('reference',i,c,label,hex(m.r[2]),hex(answer))
   assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f==m.before_f and not m.calls
   seen.update(m.visits)
  assert all(state(m)==state(models[0])for m in models[1:]),('state',i,c)
 for kind in range(256):
  c=Case(kind);total=Oracle(words,c).run().all_accesses
  for cut in range(total):
   stopped=[]
   for _,ws in routes:
    m=Oracle(ws,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError('access cut did not fire')
    stopped.append(m)
   assert all(state(m)==state(stopped[0])for m in stopped[1:]);faults+=1
 visited={(pc-ENTRY)//4 for pc in seen if ENTRY<=pc<ENTRY+480};assert visited==reachable,(sorted(reachable-visited),sorted(visited-reachable))
 controls={};mutations={'wrong-type-field':(0,(words[0]&0xffff0000)|5),'wrong-high-bound':(4,(words[4]&0xffff0000)|121),'wrong-live-count':(21,(words[21]&0xffff0000)|2),'null-return':(117,0x00001025)}
 for label,(at,value)in mutations.items():
  bad=words[:];bad[at]=value
  for kind in range(256):
   c=Case(kind);initial=fixture(c);wanted,answer=reference(initial,c);m=Oracle(bad,c,initial).run()
   if m.memory!=wanted or m.r[2]!=answer:controls[label]=at;break
  else:raise AssertionError(('ineffective guest control',label))
 q=dict(cases=len(cases),streams=4,executions=4*len(cases),retail_words=120,reachable_words=len(reachable),all_CFG_reachable_words_executed=True,unreachable_word_indices=sorted(set(range(120))-reachable),
  literal_complete_normal_states_equal=True,access_fault_quadruples=faults,literal_fault_prefix_states_equal=True,all256_type_bytes=True,count_alias_modes=5,guest_only_preset_and_table_alias_cases=sum(c.alias>=3 for c in cases),
  compiler_table_entries=145,sparse_pointer_domains=3,stack_phases=2,adjacent_coefficient_unchanged=True,effective_semantic_controls=controls,portable_C_fault_semantics_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
