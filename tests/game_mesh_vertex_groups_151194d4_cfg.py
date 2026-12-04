"""Delay-aware coverage; distinguish structural dead code from the saved-S7 ABI invariant."""
from collections import deque
import json,struct
from tools.experiments import game_mesh_vertex_groups_151194d4_match as p
ENTRY=0x151194D4
def writes(w):
 op,fn=w>>26,w&63
 if op==0:return {w>>11&31} if fn in (0,2,3,4,6,7,16,18,33,35,36,37,42,43) else set()
 if op in (9,10,11,12,13,15,32,33,35,36,37):return {w>>16&31}
 if op==3:return {31}
 return set()

def reachable(ABI):
 seen=set();nodes=set();queue=deque([(0,None)])
 while queue:
  i,pending=queue.popleft()
  if i is None or (i,pending) in seen:continue
  assert 0<=i<128;seen.add((i,pending));nodes.add(i);w=words[i];op=w>>26;rs=w>>21&31;rt=w>>16&31;fn=w&63
  if pending is not None:queue.append((None if pending==-1 else pending,None));continue
  if op==0 and fn==13:continue
  if op==0 and fn==8:queue.append((i+1,-1))
  elif op in (2,3):
   assert op==3;queue.append((i+1,i+2))
  elif op in (1,4,5,6,7,20,21,22,23):
   target=i+1+(((w&65535)^32768)-32768);likely=op in (20,21,22,23) or op==1 and bool(rt&2)
   take_only=op in (4,20) and rs==rt
   if ABI and rs==23 and rt==0:
    assert op==5 and defs[0]<i<defs[1];take_only=True
   queue.append((i+1,target))
   if not take_only:queue.append((i+2,None) if likely else (i+1,i+2))
  else:queue.append((i+1,None))
 return sorted(set(range(128))-nodes)
def main():
 global words,defs
 words=list(struct.unpack('>128I',(p.O/'original-target.bin').read_bytes()))
 defs=[i for i,w in enumerate(words) if 23 in writes(w)]
 assert len(defs)==2 and words[defs[0]]==0x2417000a and words[defs[1]]==0x8fb70034 and defs[1]>115
 structural,contract=reachable(False),reachable(True)
 assert structural==[(0x151195e0-ENTRY)//4]
 assert contract==[(a-ENTRY)//4 for a in (0x151195a4,0x151195e0,0x15119628)]
 report=dict(function=p.FN,total_words=128,structurally_unreachable=[hex(ENTRY+4*i) for i in structural],
  unreachable_under_o32_saved_register_contract=[hex(ENTRY+4*i) for i in contract],ordinary_ABI_reachable_words=125,
  S7_constant=10,S7_definition_indices=defs,recursive_calls_preserve_saved_registers_under_o32_contract=True,
  malformed_saved_frame_corruption_is_not_assumed_to_preserve_S7=True,
  branch_delays_likely_annulment_and_unconditional_edges_modeled=True,literal_all128_words_preserved=True,matching_credit=0)
 (p.O/'control-flow.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)

if __name__=='__main__':main()
