"""Apply only the proved checked schedule changes through the actual owner padder."""
from tools.experiments.game_player_record_setup_150054c4_match import *
from tools.experiments.game_player_record_setup_150054c4_match import assemble
import csv,io
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
def spec(rows):return ';'.join(k+':'+name for k,name in rows)if rows else '-'
def emit(obj,guards,overrides=None):
    return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,
        word_patches_path=guards,function_objects=overrides)
def main():
    dest=O/'selection-v15.json';assert not dest.exists()
    proof=json.loads((O/'transfer-v14.json').read_bytes())
    assert proof['passed']and proof['replacements']==65 and proof['pipeline_NOP_omission']==67
    source=O/'selected-source-v15.c';assert not source.exists()
    source.write_bytes((O/'candidate-v10-setup-order.c').read_bytes())
    raw=O/'selected-v15-owner.o';assert not raw.exists()
    raw.write_bytes((O/'candidate-v10-owner.o').read_bytes())
    assert sha(source)==json.loads((O/'candidate-v10.json').read_bytes())['source_SHA256']
    assert same_functions(raw,O/'baseline-v8-owner.o',(FN,))==2
    a,ar=payload(raw,FN);b,br=payload(O/'original-v12.o',FN)
    aw=struct.unpack('>214I',a);bw=struct.unpack('>213I',b)
    head=(B/'conker/retail_word_patches.us.csv').read_bytes()
    fields=next(csv.reader(io.StringIO(head.decode())))
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n')
    rows=[];j=0
    for i,value in enumerate(aw):
        omit=i==67
        if omit:
            assert value==0 and not ar.get(4*i)
            target=0;relocs=[]
        else:target=bw[j];relocs=br.get(4*j,[])
        if omit or value!=target or ar.get(4*i,[])!=relocs:
            row=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(value),replacement=hex(target),
                expected_relocations=spec(ar.get(4*i,[])),replacement_relocations=spec(relocs),
                note='Normalize proved player-record setup GP/FP register and independent store scheduling'+
                    ('; omit compiler pipeline NOP filled by retail independent stores'if omit else''),
                insert_after='',insert_after_relocations='',omit='true'if omit else'false')
            writer.writerow(row);rows.append(row)
        if not omit:j+=1
    assert j==213 and len(rows)==66
    suffix=O/'guard-suffix-v15.csv';guards=O/'selected-guards-v15.csv'
    assert not suffix.exists()and not guards.exists()
    suffix.write_bytes(out.getvalue().encode());guards.write_bytes(head+suffix.read_bytes())
    before=assemble(emit(O/'baseline-v8-owner.o',B/'conker/retail_word_patches.us.csv'),'baseline-v15-generic')
    assert before.read_bytes()==(B/'conker/build/src/game_32740.c.o').read_bytes()
    after=assemble(emit(raw,guards),'selected-v15-generic')
    original=assemble(emit(O/'baseline-v8-owner.o',B/'conker/retail_word_patches.us.csv',
        {FN:O/'original-v12.o'}),'original-substitution-v15-generic')
    assert payload(after,FN)==(b,br)
    assert after.read_bytes()==original.read_bytes()
    assert same_functions(before,after,(FN,))==2
    assert normalized_pools(before)==normalized_pools(after)
    result=dict(passed=True,private_selection_only=True,function=FN,owner=OWNER,
        raw_words=214,retail_words=213,raw_frame=40,retail_frame=40,
        direct_retained_words=148,guard_rows=66,replacements=65,omissions=1,insertions=0,
        omitted_raw_word=67,all_original_arguments_and_saved_register_homes_retained=True,
        both_other_raw_and_padded_bodies_fixed=True,pools_fixed=True,
        complete_padded_owner_equals_independent_original_substitution=True,
        original_guard_prefix_and_profile_and_padder_unchanged=True,
        source_SHA256=sha(source),raw_SHA256=sha(raw),padded_SHA256=sha(after),
        raw_reused_by_complete_source_object_identity=True,extra_compiler_invocations=0,
        guest_native_caller_guard_link_cut_image_production_gates_pending=True,
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
