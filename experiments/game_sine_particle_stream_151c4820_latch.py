import json,struct
from tools.experiments import game_sine_particle_stream_151c4820_match as p
def evaluate(data,lo,hi):
 regs={i:('f',i)for i in range(32)};events=[];condition=None;branch=None
 for at in range(lo,hi,4):
  w=struct.unpack_from('>I',data,at)[0];op=w>>26;rs=(w>>21)&31;rt=(w>>16)&31;fs=(w>>11)&31;fd=(w>>6)&31;fn=w&63;imm=((w&65535)^32768)-32768
  if w==0:continue
  if op==49:
   assert rs==16 and rt==16 and imm==40;regs[rt]=('load','s0',imm);events.append(('load','s0',imm))
  elif op==17 and rs==16 and fn in(0,1):regs[fd]=('add'if fn==0 else'sub',regs[fs],regs[rt])
  elif op==17 and rs==16 and fn==60:condition=('lt',regs[fs],regs[rt])
  elif op==17 and rs==8:
   assert rt==1 and condition is not None;branch=('bc1t',condition,at+4+imm*4)
  else:raise AssertionError(('Unexpected latch instruction',hex(at),hex(w)))
 assert branch is not None;return regs,events,condition,branch

def main():
 """Symbolically qualify the closed normal-execution latch; do not claim fault/FCSR parity."""
 raw,_=p.payload(p.O/'selected-owner.o',p.FN)
 truth,_=p.payload(p.O/'original-target.o',p.FN)
 actual=evaluate(raw,0x220,0x238)
 original=evaluate(truth,0x220,0x23C)
 assert actual==original and actual[-1][-1]==0xD0
 controls=[]
 for label,at,word in [('wrong-add-source',0x224,struct.unpack_from('>I',raw,0x224)[0]^(1<<16)),('wrong-age-source',0x22C,struct.unpack_from('>I',raw,0x22C)[0]^(1<<16)),('wrong-compare-source',0x228,struct.unpack_from('>I',raw,0x228)[0]^(1<<16)),('wrong-load-offset',0x220,struct.unpack_from('>I',raw,0x220)[0]^4),('wrong-loop-target',0x230,struct.unpack_from('>I',raw,0x230)[0]^1),('missing-age-update',0x22C,0),('missing-phase-update',0x224,0)]:
  bad=bytearray(raw);struct.pack_into('>I',bad,at,word)
  try:equivalent=evaluate(bytes(bad),0x220,0x238)==original
  except AssertionError:equivalent=False
  assert not equivalent,label;controls.append(label)
 report=dict(function=p.FN,closed_raw_latch_words=6,closed_retail_latch_words=7,all32_FPR_values_equal_at_branch=True,condition_and_both_branch_destinations_equal=True,ordered_memory_reads_equal=True,no_calls_stores_new_inputs_or_register_roles=True,retained_retail_NOPs=2,one_NOP_inserted=True,effective_symbolic_controls=controls,normal_execution_with_valid_counter_load_only=True,private_register_state_before_a_faulting_load_identity_not_claimed=True,FCSR_exceptions_and_cycle_timing_not_claimed=True,runtime_qualification_not_part_of_this_symbolic_proof=True,source_installed=p.SOURCE_INSTALLED,matching_credit=0)
 (p.O/'latch-proof.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
 print(json.dumps(report),flush=True)

if __name__=="__main__":main()
