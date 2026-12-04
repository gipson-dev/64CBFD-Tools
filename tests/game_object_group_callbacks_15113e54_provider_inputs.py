"""Check actual provider instructions for reads of unpassed argument/temp registers."""
from collections import deque
import json,struct
from tools.experiments import game_object_group_callbacks_15113e54_match as p
def roles(w):
 op,fn=w>>26,w&63;rs,rt,rd=w>>21&31,w>>16&31,w>>11&31
 if op==0:
  if fn in (0,2,3):return {rt},{rd}
  if fn in (33,35,36,37,38,39,42,43):return {rs,rt},{rd}
  if fn in (24,25,26,27):return {rs,rt},{32,33}
  if fn in (16,18):return {32 if fn==16 else 33},{rd}
  if fn==8:return {rs},set()
 if op==15:return set(),{rt}
 if op in (9,10,11,12,13,32,33,35,36,37):return {rs},{rt}
 if op in (40,41,43,4,5,20,21):return {rs,rt},set()
 if op in (1,6,7,22,23):return {rs},set()
 raise AssertionError(('Unclassified provider instruction',hex(w)))
def prove(words):
 initial=frozenset((0,4,28,29,31));states={0:initial};work=deque([0]);seen=set();returns=set()
 def instruction(i,known):
  assert 0<=i<len(words);reads,writes=roles(words[i]);assert reads<=known,('Unpassed/undefined input read',i,reads-known);seen.add(i);return known|writes
 def merge(i,known):
  assert 0<=i<len(words)
  if i not in states:states[i]=known;work.append(i)
  else:
   joined=states[i]&known
   if joined!=states[i]:states[i]=joined;work.append(i)
 while work:
  i=work.popleft();known=instruction(i,states[i]);w=words[i];op,fn=w>>26,w&63
  if op in (1,4,5,6,7,20,21,22,23):
   target=i+1+(((w&65535)^32768)-32768);likely=op in (20,21,22,23) or op==1 and w>>16&31 in (2,3)
   take_only=op in (4,20) and w>>21&31==w>>16&31
   merge(target,instruction(i+1,known))
   if not take_only:merge(i+2,known if likely else instruction(i+1,known))
  elif op==0 and fn==8:instruction(i+1,known);returns.add(i)
  else:merge(i+1,known)
 assert returns and len(seen)==len(words),(len(seen),len(words));return dict(words=len(words),all_instructions_covered=True,only_initial_inputs=[0,4,28,29,31],no_incoming_A1_A2_A3_or_temporary_register_read=True,no_external_services=True)
def main():
 original=list(struct.unpack('>56I',(p.O/'original-provider-func_151193F4.bin').read_bytes()));raw=(p.O/'registered-provider-raw.bin').read_bytes();assert p.hashlib.sha256(raw).hexdigest()=='75ee1936079c6e53d007dab8bf6bd8939c4d9b8bdb6d7ab937b2acb7e96b92bb';candidate=list(struct.unpack('>56I',raw));reports=[prove(w) for w in (original,candidate)]
 bad=original[:];bad[0]=0x00A01025
 try:prove(bad)
 except AssertionError:pass
 else:raise AssertionError('Unpassed A1 input accepted')
 out=dict(function=p.FN,registered_provider='func_151193F4',table_entry=38,original_and_guarded_C_raw_inputs=reports,unpassed_A1_negative_rejected=True,other_provider_interfaces_not_claimed=True,connected_execution_is_separate_gate=True,source_installed=False,matching_credit=0)
 (p.O/'provider-input-roles.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
