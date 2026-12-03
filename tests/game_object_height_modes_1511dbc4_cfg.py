import json,struct
from collections import deque
from tools.experiments import game_object_height_modes_1511dbc4_match as p

def main():
 O=p.O;ENTRY=0x1511DBC4
 words=list(struct.unpack('>117I',(O/'original-target.bin').read_bytes()));seen=set();nodes=set();queue=deque([(0,None)])
 while queue:
  i,pending=queue.popleft()
  if (i,pending) in seen or i is None:continue
  assert 0<=i<117;seen.add((i,pending));nodes.add(i);w=words[i];op=w>>26;rs=w>>21&31;rt=w>>16&31;fn=w&63
  if pending is not None:queue.append((None if pending==-1 else pending,None));continue
  if op==0 and fn==8:queue.append((i+1,-1))
  elif op in (2,3):
   if op==3:queue.append((i+1,i+2))
   else:queue.append((i+1,(((ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2))-ENTRY>>2))
  elif op in (1,4,5,6,7,20,21,22,23) or op==17 and rs==8:
   imm=((w&65535)^32768)-32768;target=i+1+imm;likely=op in (20,21,22,23) or op==17 and bool(rt&2)
   unconditional=op in (4,20) and rs==rt
   queue.append((i+1,target))
   if not unconditional:queue.append((i+2,None) if likely else (i+1,i+2))
  else:queue.append((i+1,None))
 dead=sorted(set(range(117))-nodes);assert dead==[106]
 q=dict(function='func_1511DBC4',total_words=117,reachable_words=len(nodes),unreachable_words=[hex(ENTRY+4*i) for i in dead],
        branch_delay_slots_and_likely_annulment_modeled=True,helper_calls_return_to_next_pair=True,
        predicates_conservatively_allow_both_outcomes=True,all117_words_preserved_by_literal_identity=True,matching_credit=0)
 (O/'control-flow.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True)
