"""Finite dataflow proof of register allocation equivalence, including delay edges.

Every pair denotes equal architectural values. Joins intersect equalities;
definitions kill aliases and add only independently justified equal outputs.
RAM remains pointwise equal through matched addresses and stored values.
ABI services observe the same arguments and RAM; their bodies are separate gates.
"""
from collections import deque
import json,struct
from tools.experiments import game_object_group_callbacks_15113e54_match as p
ENTRY=0x15113E54
IDENTITY=frozenset((i,i) for i in range(34))
CALLER=(1,2,3,*range(4,16),24,25,31,32,33)
def fields(w):
 op,fn=w>>26,w&63
 if op==0:
  if fn in (0,2,3):return (16,11)
  if fn in (33,35,36,37,42,43):return (21,16,11)
  if fn in (24,25):return (21,16)
  if fn in (16,18):return (11,)
  if fn==8:return (21,)
  if fn==9:return (21,11)
 if op==3:return ()
 if op in (1,6,7,22,23):return (21,)
 if op==15:return (16,)
 if op in (4,5,9,10,11,12,13,20,21,32,33,35,36,37,40,41,43):return (21,16)
 raise AssertionError(('unclassified instruction',hex(w)))
def pair(rel,a,b,where):
 assert (a,b) in rel,('unproved register use',where,a,b)
def assign(rel,a,b):
 if a==b==0:return rel
 assert a!=0 and b!=0
 return frozenset((x,y) for x,y in rel if x!=a and y!=b)|{(a,b)}
def step(rel,a,b,i):
 fa,fb=fields(a),fields(b);assert fa==fb
 mask=sum(31<<shift for shift in fa)
 assert a&~mask==b&~mask,('non-register difference',i,hex(a),hex(b))
 op,fn=a>>26,a&63;ra,ta,da=a>>21&31,a>>16&31,a>>11&31;rb,tb,db=b>>21&31,b>>16&31,b>>11&31
 if a==b==0:return rel
 if op==0:
  if fn in (0,2,3):pair(rel,ta,tb,i);return assign(rel,da,db)
  if fn in (33,35,36,37,42,43):pair(rel,ra,rb,i);pair(rel,ta,tb,i);return assign(rel,da,db)
  if fn in (24,25):
   pair(rel,ra,rb,i);pair(rel,ta,tb,i);return assign(assign(rel,32,32),33,33)
  if fn in (16,18):pair(rel,32 if fn==16 else 33,32 if fn==16 else 33,i);return assign(rel,da,db)
  if fn==8:pair(rel,ra,rb,i);return rel
  if fn==9:pair(rel,ra,rb,i);return assign(rel,da,db)
 if op==15:return assign(rel,ta,tb)
 if op in (9,10,11,12,13,32,33,35,36,37):pair(rel,ra,rb,i);return assign(rel,ta,tb)
 if op in (40,41,43,4,5,20,21):pair(rel,ra,rb,i);pair(rel,ta,tb,i);return rel
 if op in (1,6,7,22,23):pair(rel,ra,rb,i);return rel
 if op==3:return assign(rel,31,31)
 raise AssertionError(('unhandled instruction',i,hex(a)))
def prove(raw,retail,callback_argument_words=1):
 assert len(raw)==len(retail)==127
 states={0:IDENTITY};work=deque([0]);visited=set();edges=set();calls=set();returns=set();iterations=0
 def merge(pc,rel):
  assert 0<=pc<127,pc
  if pc not in states:states[pc]=rel;work.append(pc)
  else:
   joined=states[pc]&rel
   if joined!=states[pc]:states[pc]=joined;work.append(pc)
 def instruction(i,rel):visited.add(i);return step(rel,raw[i],retail[i],i)
 while work:
  i=work.popleft();iterations+=1;assert iterations<5000
  a,b=raw[i],retail[i];op=a>>26;rel=instruction(i,states[i])
  if op in (1,4,5,6,7,20,21,22,23):
   delta=((a&65535)^32768)-32768;target=i+1+delta
   likely=op in (20,21,22,23) or op==1 and a>>16&31 in (2,3)
   possible=(True,) if op==4 and a>>21&31==a>>16&31 else (True,False)
   for take in possible:
    out=instruction(i+1,rel) if take or not likely else rel
    end=target if take else i+2;edges.add((i,end));merge(end,out)
  elif op==3 or op==0 and a&63==9:
   rel=instruction(i+1,rel)
   assert 1<=callback_argument_words<=4
   for reg in range(4,4+callback_argument_words):pair(rel,reg,reg,('call',i))
   pair(rel,29,29,('call SP',i));calls.add(i)
   for reg in CALLER:rel=assign(rel,reg,reg)
   merge(i+2,rel);edges.add((i,i+2))
  elif op==0 and a&63==8:
   rel=instruction(i+1,rel)
   for reg in (2,*range(16,24),28,29,30,31):pair(rel,reg,reg,('return',i))
   returns.add(i)
  else:merge(i+1,rel);edges.add((i,i+1))
 assert calls=={37,91} and returns=={125}
 return dict(reachable_instructions=len(visited),unreachable_instructions=sorted(set(range(127))-visited),
  CFG_edges=len(edges),fixed_point_iterations=iterations,service_sites=sorted(calls),
  same_opcodes_immediates_shifts_memory_addresses_and_stored_values=True,
  pointwise_equal_RAM=True,all_observable_arguments_and_return_equal=True,
  frame_offsets_saved_state_branch_and_delay_schedule_unchanged=True,
  assumed_callback_argument_words=1,callback_target_and_SP_equal=True,unpassed_A1_A2_A3_are_caller_clobbered=True,actual_callback_arity_and_provider_gates='separate qualification',proof_scope='integer instructions and one-argument o32 indirect services; actual callback interfaces and providers require separate qualification')
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN)
 assert refs==tr
 a,b=map(lambda v:list(struct.unpack('>127I',v)),(raw,truth))
 report=prove(a,b);assert len([i for i in range(127) if a[i]!=b[i]])==17
 # Rename one complete temporary definition/use chain independently.
 other=b[:]
 for i in range(12,19):
  w=other[i]
  for shift in fields(w):
   if w>>shift&31==14:w=(w&~(31<<shift))|(10<<shift)
  other[i]=w
 assert other!=b;positive=prove(other,b)
 bad=b[:];bad[39]^=1
 try:prove(a,bad)
 except AssertionError:pass
 else:raise AssertionError('Changed first index increment accepted')
 report.update(changed_register_words=17,independent_allocation_positive_control=True,changed_count_negative_rejected=True,
  raw_SHA256=p.sha(p.O/'selected-owner.o'),source_installed=False,matching_credit=0)
 (p.O/'allocation-relation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
