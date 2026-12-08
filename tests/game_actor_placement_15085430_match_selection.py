"""Apply only the proved 36 expected-word guards through the actual generated padder."""
from tools.experiments.game_actor_placement_15085430_match import *
from tools.experiments.game_actor_placement_15085430_match import assemble
from tools import pad_generated_object as pg
import csv,io
def spec(rows):return ';'.join(kind+':'+name for kind,name in rows)if rows else'-'
def emit(raw,guards,overrides=None):
    return pg.emit_padded_assembly(raw,B/'conker/asm/B21B0.s',function_objects=overrides,
      word_patches_path=guards,filename=OWNER,rodata_symbol='jtbl_8009D970')
def main():
    dest=O/'selection-v20.json';assert not dest.exists();proof=json.loads((O/'transfer-v19.json').read_bytes())
    assert proof['passed']and proof['normalization_words']==36 and proof['symbolic_actor_array_index_0_through_25']
    raw=O/'selected-v16-owner.o';data,ar=payload(raw,FN);truth,br=payload(O/'original-v19.o',FN)
    a,b=struct.unpack('>184I',data),struct.unpack('>184I',truth);head=(B/'conker/retail_word_patches.us.csv').read_bytes()
    fields=next(csv.reader(io.StringIO(head.decode())));out=io.StringIO(newline='')
    writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\r\n'if head.endswith(b'\r\n')else'\n');rows=[]
    for i,(value,target)in enumerate(zip(a,b)):
        if value!=target or ar.get(i*4,[])!=br.get(i*4,[]):
            row=dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(value),replacement=hex(target),
              expected_relocations=spec(ar.get(i*4,[])),replacement_relocations=spec(br.get(i*4,[])),
              note='Normalize proved actor-placement register allocation and late Y-load/store schedule',
              insert_after='',insert_after_relocations='',omit='false')
            writer.writerow(row);rows.append(row)
    assert len(rows)==36 and sum(x==y for x,y in zip(a,b))==148
    suffix=O/'guard-suffix-v20.csv';guards=O/'selected-guards-v20.csv';assert not suffix.exists()and not guards.exists()
    suffix.write_bytes(out.getvalue().encode());guards.write_bytes(head+suffix.read_bytes())
    baseline=assemble(emit(O/'baseline-v8-owner.o',B/'conker/retail_word_patches.us.csv'),'baseline-v20-generic')
    assert baseline.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
    normalized=assemble(emit(raw,guards),'selected-v20-generic')
    original=assemble(emit(O/'baseline-v8-owner.o',B/'conker/retail_word_patches.us.csv',{FN:O/'original-v19.o'}),'original-substitution-v20-generic')
    assert normalized.read_bytes()==original.read_bytes()and payload(normalized,FN)==(truth,br)
    assert same_functions(baseline,normalized,(FN,))==7 and normalized_pools(baseline)==normalized_pools(normalized)
    oldrows=list(csv.DictReader(io.StringIO(head.decode())));newrows=list(csv.DictReader(guards.open()))
    assert newrows[:len(oldrows)]==oldrows and all(r['function']==FN for r in newrows[len(oldrows):])
    result=dict(passed=True,private_selection_only=True,raw_words=184,retail_words=184,frame=128,direct_retained_words=148,
      guard_rows=36,replacements=36,insertions=0,omissions=0,all_seven_other_raw_and_padded_functions_and_pools_fixed=True,
      full_owner_equals_independent_original_substitution=True,prior_six_owner_guard_rows_and_complete_ledger_prefix_fixed=True,
      actual_generated_padder_rodata_symbol='jtbl_8009D970',source_SHA256=sha(O/'selected-source-v16.c'),
      raw_SHA256=sha(raw),padded_SHA256=sha(normalized),guard_SHA256=sha(guards),
      both_ABI_companion_owners_padded_identical=True,guest_native_complete_callers_guard_rebases_image_production_pending=True,
      source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
