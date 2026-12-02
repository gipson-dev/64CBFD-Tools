from tools.experiments import game_ten_effect_burst_1515b674_packet as target_packet
"""Qualified all-path induction and explicit retail fixed-count setup normalization."""
import csv,io,json,struct
from tools.experiments import game_ten_effect_burst_1515b674_semantics as p
r=p.r

def main():
 target_packet.prepare()
 raw,truth,rb,rr,ob,orr=p.inputs();cases=p.compare(raw,truth);assert cases==16
 controls=[];tests=[]
 def once(name,value,xor):
  hits=[i for i,w in enumerate(raw)if w==value];assert hits,name;i=hits[0];tests.append((name,i,raw[i]^xor))
 once('wrong-payload-slot-home',0xA7B10080,2)
 once('wrong-descriptor-pointer',0x27B4009C,4)
 once('wrong-radius-constant',0x3C0142D2,1)
 once('wrong-lifetime-modulus',0x24120033,1)
 once('wrong-opacity-modulus',0x24130065,1)
 once('wrong-copy-length',0x24060018,4)
 once('wrong-loop-decrement',0x2610FFFF,2)
 once('wrong-saved-FP-pair',0xF7B40020,1<<16)
 once('wrong-selector-helper-binding',0x0D476388,1)
 tests.append(('reset-sticky-flags-each-iteration',80,0xA7A000B0))
 for name,i,w in tests:
  bad=list(raw);bad[i]=w
  try:p.compare(tuple(bad),truth)
  except(AssertionError,KeyError,TypeError,StopIteration):controls.append(name)
  else:raise AssertionError(('Ineffective semantic control',name))
 # The constant10 loop's setup was folded in the C stream. Retain its actual
 # retail count load, decrement, narrowing shift, and redundant zero check.
 inserts={27:28,35:37,44:47,59:63}
 assert tuple(truth[j]for j in inserts.values())==(0x2403000A,0x2470FFFF,0x00106400,0x10600079)
 fields=next(csv.reader(io.StringIO((r.B/'conker/retail_word_patches.us.csv').read_text())));rw=struct.unpack('>196I',rb);ow=struct.unpack('>200I',ob)
 enc=lambda refs:';'.join(k+':'+n for k,n in refs)or'-'
 rows=[];output=bytearray();refs={};j=0;direct=0
 for i,a in enumerate(rw):
  b=ow[j];before=rr.get(i*4,[]);after=orr.get(j*4,[]);inserted=inserts.get(i)
  if a!=b or before!=after or inserted is not None:
   rows.append(dict(filename='generated_188440',function=r.FN,offset=hex(i*4),expected=hex(a),replacement=hex(b),expected_relocations=enc(before),replacement_relocations=enc(after),note='Bind verified burst literals and restore proved private initialization, fixed-count loop setup and temporary registers',insert_after=hex(ow[inserted])if inserted is not None else'',insert_after_relocations=enc(orr.get(inserted*4,[]))if inserted is not None else'',omit='false'))
  direct+=a==b and before==after
  if after:refs[len(output)]=after
  output.extend(b.to_bytes(4,'big'));j+=1
  if inserted is not None:
   assert inserted==j
   if orr.get(j*4):refs[len(output)]=orr[j*4]
   output.extend(ow[j].to_bytes(4,'big'));j+=1
 assert j==200 and bytes(output)==ob and refs==orr
 stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=fields,lineterminator='\n').writerows(rows)
 (r.O/'replay-proposed-guards.csv').write_bytes((r.B/'conker/retail_word_patches.us.csv').read_bytes()+stream.getvalue().encode())
 q=dict(function=r.FN,normalization_proved=True,symbolic_first_iteration_and_arbitrary_loop_cases=cases,arbitrary_signed16_counter_step_proved=True,exact_ten_iterations_from_initial_counter9=True,raw_words=196,retail_words=200,frame=248,guard_rows=len(rows),direct_aligned_words=direct,insertions=4,omissions=0,inserted_fixed_count_setup_words=[hex(truth[j])for j in inserts.values()],first20_words_directly_equal=True,
  all88_descriptor_and24_payload_bytes_physical_and_observed=True,all_helpers_may_observe_and_rewrite_previously_escaped_objects=True,all_helper_arguments_calls_FP_operand_order_and_per_call_operation_multisets_equal=True,
  all_saved_GPRs_all12_saved_FPRs_and_entry_RA_restored=True,literal_payload_bytes=20,discarded_literal_alignment_bytes=12,raw_relocation_sites=len(rr),original_relocation_sites=len(orr),effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0,scope=p.__doc__)
 (r.O/'replay-guard-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
