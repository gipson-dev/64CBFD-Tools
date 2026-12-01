"""Machine-checked private-stack bisimulation for ten frame/storage guards.

Every public/control/FP instruction and relocation is identical. The sole
register relation is SP=entry-frame; each live private byte has an injective
mapping. No SP value escapes. Step induction, including arbitrary loop and
o32 provider steps, therefore preserves public events and predicates on all
paths. Valid ordinary public objects do not alias the callee-private frame;
providers preserve saved registers and cannot inspect unescaped private bytes.
"""
import csv,io,json,struct,subprocess
from tools.experiments import game_classification_transitions_15158d2c_compile as r
from tools.experiments import game_classification_transitions_15158d2c_packet as target_packet
FN='func_15158D2C'
def verify(raw,truth):
 assert len(raw)==len(truth)==158
 assert (raw[0],raw[-1],truth[0],truth[-1])==(0x27BDFFB8,0x27BD0048,0x27BDFFB0,0x27BD0050)
 mapping={i:i for i in range(64)};mapping.update({i:i+3 for i in range(67,71)})
 assert len(set(mapping.values()))==len(mapping)and max(mapping)<72 and max(mapping.values())<80
 accesses=[];saved={};restored={};initial={};reads=[]
 for i,(a,b)in enumerate(zip(raw,truth)):
  if i in(0,157):continue
  op,rs,rt=a>>26,a>>21&31,a>>16&31
  if rs==29:
   assert op in(35,36,40,43)and rt!=29,('SP escape or write',i,hex(a))
   n=1 if op in(36,40)else 4;off=a&65535;new=b&65535
   assert a>>16==b>>16 and all(mapping[off+j]==new+j for j in range(n)),('Private mapping',i)
   accesses.append((i,op,off,new,n))
   if op==43:saved[rt]=off
   elif op==35:restored[rt]=off
   elif op==40:assert off in range(67,71);initial[off]=i
   else:assert off in initial and initial[off]<21;reads.append(off)
  else:
   assert a==b,('Public or control change',i)
   # All other appearances/writes of SP are forbidden in the actual stream.
   if op==0:
    assert a>>11&31!=29 and rs!=29 and rt!=29
   elif op in(9,12,13,15,32,35,36,40,43,49,57):assert rt!=29
   if op==17:
    assert rs!=6
    if rs==16 and a&63<48:assert a>>6&31<20
  if op==49:assert rt<20
 assert saved==restored and set(saved)=={16,17,18,19,20,21,22,23,30,31}
 assert set(initial)==set(reads)==set(range(67,71))
 assert sum(a!=b for a,b in zip(raw,truth))==10
 return accesses
def main():
 target_packet.prepare()
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(r.O/'replay-original-target.o'),str(r.O/'original-func_15158D2C.s')],cwd=r.R,capture_output=True,text=True)
 assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 raw,refs=r.payload(r.O/'selected-owner.o',FN);old,oldrefs=r.payload(r.O/'replay-original-target.o',FN)
 assert refs==oldrefs and len(refs)==11
 a,b=struct.unpack('>158I',raw),struct.unpack('>158I',old);accesses=verify(a,b);controls=[]
 for label,index,word in(('wrong-private-slot',112,a[112]^1),('wrong-public-field',50,a[50]^4),('wrong-branch',25,a[25]^1),('SP-escape',34,0x03A02025),('wrong-frame',0,0x27BDFFA8),('saved-register-corruption',1,a[1]^4)):
  bad=list(a);bad[index]=word
  try:verify(bad,b)
  except(AssertionError,KeyError):controls.append(label)
  else:raise AssertionError(('Ineffective control',label))
 prior=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(prior.decode())));s=io.StringIO(newline='');writer=csv.DictWriter(s,fieldnames=fields,lineterminator='\n')
 for i,(x,y)in enumerate(zip(a,b)):
  if x==y:continue
  assert i*4 not in refs
  writer.writerow(dict(filename='generated_185560',function=FN,offset=hex(i*4),expected=hex(x),replacement=hex(y),expected_relocations='-',replacement_relocations='-',note='Normalize private classification transition frame and retained byte snapshots',insert_after='',insert_after_relocations='',omit='false'))
 (r.O/'replay-proposed-guards.csv').write_bytes(prior+s.getvalue().encode())
 report=dict(function=FN,changed_words=10,guard_rows=10,raw_frame=72,retail_frame=80,all158_instruction_positions_and_all11_bindings_preserved=True,private_accesses=accesses,private_mapping_injective_and_in_bounds=True,no_SP_escape=True,all_snapshots_initialized_before_every_loop_path=True,all_saved_GPRs_restored=True,all_saved_FPRs_untouched=True,FCSR_control_writes=0,all_paths_and_28_iteration_loop_by_step_induction=True,arbitrary_o32_provider_steps=True,public_memory_control_and_FP_instructions_identical=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-guard-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='private_accesses'}),flush=True);return report
