"""Effective controls for the allocation checker, without modifying any object."""
import json,struct
from tools.experiments import game_sequence_time_bracket_15023de0_match as p
from tools.experiments.game_sequence_time_bracket_15023de0_relation import prove

def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN)
 prove(raw,refs,truth,tr);rejected=[]
 controls={
  'capture-wrong-fourth-argument':(10,0xafa6002c),
  'wrong-twelfth-argument-home':(18,0x8fa20048),
  'wrong-index-width':(20,0x87ac0030),
  'corrupt-cursor-distance-zero':(40,0x016c6823),
  'corrupt-cursor-distance-constant':(43,0x25a30018),
  'corrupt-omitted-cursor':(46,0x25620018),
  'wrong-root-source-register':(33,0x8ccb0000),
  'unencodable-LUI-reserved-rs':(12,0x3c2f0000),
  'wrong-outer-timestamp-predicate':(61,0x11600006),
  'wrong-store-output-value':(211,0x03e10008),
 }
 for label,(index,word) in controls.items():
  bad=bytearray(raw);assert struct.unpack_from('>I',bad,index*4)[0]!=word;struct.pack_into('>I',bad,index*4,word)
  try:prove(bytes(bad),refs,truth,tr)
  except AssertionError:rejected.append(label)
  else:raise AssertionError(('Ineffective proof control',label))
 binding={k:list(v) for k,v in refs.items()};at=next(iter(binding));kind,name=binding[at][0];binding[at]=[(kind,name+'_wrong')]
 try:prove(raw,binding,truth,tr)
 except AssertionError:rejected.append('wrong-relocation-symbol')
 else:raise AssertionError('Ineffective binding control')
 report=dict(effective_controls=rejected,baseline_proof_passed=True,only_process_local_byte_copies_changed=True,source_installed=False,matching_credit=0)
 (p.O/'proof-controls.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
