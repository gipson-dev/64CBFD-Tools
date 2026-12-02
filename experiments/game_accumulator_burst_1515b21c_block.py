from tools.experiments import game_accumulator_burst_1515b21c_packet as target_packet
"""Proved same-length schedule/register normalization and five historical literal rebases."""
import csv,io,json,struct
from tools.experiments import game_accumulator_burst_1515b21c_semantics as p
from tools.experiments import game_accumulator_burst_1515b21c_pool as pool_screen
r=p.r
def main():
 target_packet.prepare()
 raw,truth,constants,rb,rr,ob,orr=p.inputs();cases=p.compare(raw,truth,constants);assert cases==21
 tests=[];controls=[]
 def once(name,value,xor):
  hits=[i for i,w in enumerate(raw)if w==value];assert hits,(name,hex(value));i=hits[0];tests.append((name,i,raw[i]^xor))
 once('wrong-descriptor-pointer',0x27B40094,4)
 once('wrong-lifetime-modulus',0x24120098,1)
 once('wrong-opacity-modulus',0x24130097,1)
 once('wrong-copy-length',0x24060028,4)
 once('wrong-saved-FP-pair',0xF7B40010,1<<16)
 once('wrong-threshold-strictness',0x4612F03C,2)
 once('wrong-accumulator-field',0xE4900038,4)
 once('wrong-RNG-binding',0x0D42B688,1)
 for name,i,w in tests:
  bad=list(raw);bad[i]=w
  try:p.compare(tuple(bad),truth,constants)
  except(AssertionError,KeyError,TypeError,StopIteration):controls.append(name)
  else:raise AssertionError(('Ineffective semantic control',name))
 pool_screen.neighbor_audit()
 old=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));lines=old.splitlines(keepends=True)
 before,br=r.payload(r.O/'baseline-recipe-owner.o','func_1515B674');after,ar=r.payload(r.O/'selected-owner.o','func_1515B674')
 rebases=[];out=[]
 for line in lines:
  row=dict(zip(fields,next(csv.reader([line.decode()]))))
  if row.get('filename')=='generated_188440'and row.get('function')=='func_1515B674':
   at=int(row['offset'],0);x,y=int.from_bytes(before[at:at+4],'big'),int.from_bytes(after[at:at+4],'big')
   if x!=y:
    assert int(row['expected'],0)==x and br[at]==ar[at]==[('R_MIPS_LO16','.rodata')]
    prior=dict(row);row['expected']=hex(y);s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerow(row);line=s.getvalue().encode()
    assert {k for k in fields if row[k]!=prior[k]}=={'expected'};rebases.append(dict(offset=at,old_expected=hex(x),new_expected=hex(y),replacement=row['replacement'],literal_value_unchanged=True))
  out.append(line)
 assert len(rebases)==5
 rw=struct.unpack('>246I',rb);ow=struct.unpack('>246I',ob);rows=[];direct=0
 enc=lambda refs:';'.join(k+':'+n for k,n in refs)or'-'
 for i,(a,b)in enumerate(zip(rw,ow)):
  before,after=rr.get(i*4,[]),orr.get(i*4,[])
  if a!=b or before!=after:
   rows.append(dict(filename='generated_188440',function=r.FN,offset=hex(i*4),expected=hex(a),replacement=hex(b),expected_relocations=enc(before),replacement_relocations=enc(after),note='Bind verified emitter literals and normalize proved descriptor initialization and loop temporary scheduling',insert_after='',insert_after_relocations='',omit='false'))
  else:direct+=1
 s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(rows)
 (r.O/'replay-proposed-guards.csv').write_bytes(b''.join(out)+s.getvalue().encode())
 q=dict(function=r.FN,normalization_proved=True,symbolic_paths_and_loop_cases=cases,raw_words=246,retail_words=246,frame=264,guard_rows=len(rows),direct_aligned_words=direct,insertions=0,omissions=0,historical_guard_expected_rebases=rebases,effective_controls=controls,all_saved_GPRs_and12_FPRs_and_RA_restored=True,private_payload_source_not_retained_by_original_memcpy=True,raw_F20_dead_at_loop_entry_and_written_before_use=True,descriptor112_and_payload40_bytes_observed=True,source_installed=target_packet.installed(),matching_credit=0,scope=p.__doc__)
 (r.O/'replay-guard-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
