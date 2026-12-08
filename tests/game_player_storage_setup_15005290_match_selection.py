"""Private checked normalization through the owner's actual generic padder."""
from tools.experiments.game_player_storage_setup_15005290_match import *
from tools.tests.game_player_storage_setup_15005290_match_static import assemble
import csv,io
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc

def spec(rows):
    return ';'.join(k+':'+name for k,name in rows) if rows else '-'

def emit(obj,guards,overrides=None):
    return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,
        word_patches_path=guards,function_objects=overrides)

def main():
    dest=O/'selection-v11.json';assert not dest.exists()
    proof=json.loads((O/'static-v10.json').read_bytes())
    assert proof['passed'] and proof['different_words']==21 and proof['frame']==112
    source=O/'selected-source-v11.c';assert not source.exists()
    source.write_bytes((O/'screen-v9-aligned-size-output.c').read_bytes())
    raw=evaluate(source,'selected-v11')
    assert same_functions(raw,O/'screen-v9-aligned-size-output-owner.o')==3
    assert same_functions(raw,O/'baseline-v6-owner.o',(FN,))==2
    assert normalized_pools(raw)==normalized_pools(O/'baseline-v6-owner.o')
    blob,refs=payload(raw,FN)
    truth,tr=payload(O/'original-v10.o',FN)
    a,b=struct.unpack('>141I',blob),struct.unpack('>141I',truth)
    head=(B/'conker/retail_word_patches.us.csv').read_bytes()
    names=next(csv.reader(io.StringIO(head.decode())))
    out=io.StringIO(newline='')
    writer=csv.DictWriter(out,fieldnames=names,lineterminator='\n')
    rows=[]
    for i,(x,y) in enumerate(zip(a,b)):
        if x==y and refs.get(4*i)==tr.get(4*i):continue
        row=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(x),
            replacement=hex(y),expected_relocations=spec(refs.get(4*i,[])),
            replacement_relocations=spec(tr.get(4*i,[])),
            note='Normalize proved pointer-register lifetime and independent player-setup/loop scheduling',
            insert_after='',insert_after_relocations='',omit='false')
        writer.writerow(row);rows.append(row)
    assert len(rows)==21
    guards=O/'selected-guards-v11.csv';suffix=O/'guard-suffix-v11.csv'
    assert not guards.exists() and not suffix.exists()
    suffix.write_bytes(out.getvalue().encode())
    guards.write_bytes(head+suffix.read_bytes())
    before=assemble(emit(O/'baseline-v6-owner.o',B/'conker/retail_word_patches.us.csv'),'baseline-v11-generic')
    assert before.read_bytes()==(B/'conker/build/src/game_32740.c.o').read_bytes()
    after=assemble(emit(raw,guards),'selected-v11-generic')
    reference=assemble(emit(O/'baseline-v6-owner.o',B/'conker/retail_word_patches.us.csv',
        {FN:O/'original-v10.o'}),'original-substitution-v11-generic')
    assert payload(after,FN)==(truth,tr)
    assert after.read_bytes()==reference.read_bytes()
    assert same_functions(before,after,(FN,))==2
    assert normalized_pools(before)==normalized_pools(after)
    q=dict(passed=True,private_selection_only=True,function=FN,owner=OWNER,
        profile='existing IDO -O2 -g3 -mips2 -o32; generic pad_c_object',
        raw_words=141,retail_words=141,raw_frame=112,retail_frame=112,
        direct_retained_words=120,guard_rows=21,replacements=21,insertions=0,omissions=0,
        both_other_raw_and_padded_bodies_fixed=True,pools_fixed=True,
        full_owner_equals_independent_original_substitution=True,
        baseline_actual_padder_reproduces_frozen_owner=True,
        guard_ledger_identical_prefix=True,profile_and_padding_code_unchanged=True,
        symbolic_transfer_proof='static-v10.json',
        source_SHA256=sha(source),raw_SHA256=sha(raw),padded_SHA256=sha(after),
        dynamic_caller_provider_guest_native_guard_rebase_fault_image_production_pending=True,
        source_installed=False,matching_credit=0,Claude_calls_attempted=0,goal_status='active')
    dest.write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps(q),flush=True)

if __name__=='__main__':
    main()
