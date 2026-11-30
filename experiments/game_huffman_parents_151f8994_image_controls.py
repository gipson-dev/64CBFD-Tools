from tools.experiments import game_huffman_parents_151f8994_packet as target_packet
target_packet.prepare()
"""Reject changed code, neighbor bytes and symbol extent with the strict predictor."""
from pathlib import Path
import inspect,json,struct,sys
R=target_packet.ROOT;O=target_packet.WORK;A=json.loads((O/'anchor.json').read_bytes());B=R/A['accepted_bank']
from tools.experiments import game_sequence_direction_1501fe68_match as q
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows

def main():
 target_packet.prepare()
 before=(B/'conker/build/conker.us.elf').read_bytes();actual=(O/'qualified-image.elf').read_bytes();sizes={t['function']:4*t['body_words']for t in A['targets']};payloads={fn:(O/(fn+'.bin')).read_bytes()for fn in sizes};code=inspect.getsource(q.strict_image);needle="sizes={'func_1501FE68':384,'func_1501F72C':28,'func_1501FFE8':28}";assert code.count(needle)==1;scope=dict(q.strict_image.__globals__);exec(code.replace(needle,'sizes='+repr(sizes)),scope);check=scope['strict_image'];assert check(before,actual,payloads)['strict_exclusions']==0
 changes=[]
 for name,where in [('wrong-parent-code',elf_slot_offset(actual,0x151F8B4C,4)+3),('changed-decoder-neighbor',elf_slot_offset(actual,0x151F8870,4)+3),('wrong-parent-extent',next(at for at,n,_,_ in symbol_rows(actual)if n=='func_151F8994')+11)]:
  bad=bytearray(actual);bad[where]^=1;rejected=False
  try:check(before,bytes(bad),payloads)
  except(AssertionError,ValueError):rejected=True
  assert rejected,name;changes.append(name)
 report=dict(effective_controls=changes,only_in_memory_candidate_copies=True,real_artifacts_unchanged=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'image-controls.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
 return report
if __name__=='__main__':main()
