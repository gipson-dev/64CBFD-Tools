"""Direct C identity gate; no transformation, guards or FCSR approximation."""
import csv,json,struct,subprocess
from tools.experiments import game_resource_oscillation_151596bc_compile as r
from tools.experiments import game_resource_oscillation_151596bc_packet as target_packet
def main():
 target_packet.prepare()
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(r.O/'replay-original-target.o'),str(r.O/'original-func_151596BC.s')],cwd=r.R,capture_output=True,text=True)
 assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 original,refs=r.payload(r.O/'replay-original-target.o',r.FN);raw,rawrefs=r.payload(r.O/'selected-owner.o',r.FN)
 assert (raw,rawrefs)==(original,refs)and len(raw)==468
 assert not any(x['function']==r.FN for x in csv.DictReader((r.B/'conker/retail_word_patches.us.csv').open()))
 words=struct.unpack('>117I',raw);fprwrites=[]
 for i,w in enumerate(words):
  op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
  assert not(op==17 and rs==6),('Unexpected FCSR write',i)
  if op==49:fprwrites.append((i,rt))
  elif op==17 and rs==4:fprwrites.append((i,w>>11&31))
  elif op==17 and rs==16 and fn<48:fprwrites.append((i,w>>6&31))
 assert all(reg<20 for _,reg in fprwrites)
 controls=[]
 for i in(10,26,45,60,92,111):
  bad=bytearray(raw);bad[i*4+3]^=1
  try:assert bytes(bad)==original
  except AssertionError:controls.append(i)
  else:raise AssertionError(('Ineffective identity control',i))
 report=dict(function=r.FN,changed_words=0,guard_rows=0,all117_raw_words_and_all8_relocation_bindings_equal=True,all_saved_FPRs_untouched=True,FCSR_control_writes=0,ordered_FP_operations_predicates_and_memory_instructions_identical=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-guard-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
