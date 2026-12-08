"""Apply the all-path-proved normalization through both complete-owner padders."""
from tools.experiments.game_actor_pulse_callback_151332dc_match import *
from tools.experiments.game_actor_pulse_callback_151332dc_match import assemble
import csv,io
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import restore_labels
def spec(refs):return ';'.join(k+':'+n for k,n in refs) if refs else '-'
def emit(obj,kind,guards,overrides=None):
    opts=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides)
    return pg.emit_padded_assembly(obj,B/'conker/asm/15F680.s',**opts) if kind=='generated' else restore_labels(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/15F680.s')
def main():
    dest=O/'selection-v13.json';assert not dest.exists()
    proof=json.loads((O/'static-v12.json').read_bytes());assert proof['passed'];row=json.loads((O/'plan-v10.json').read_bytes())['rows'][0];assert proof['selected']==row['label']
    source=O/'selected-source-v13.c';raw=O/'selected-v13-owner.o';qualify_raw(raw)
    data,refs=payload(raw,FN);truth,tr=payload(O/'original-v9.o',FN);a,b=struct.unpack('>137I',data),struct.unpack('>141I',truth)
    matches={i:j for kind,i,j in row['route'] if kind=='match'};insertions={}
    for kind,i,j in row['route']:
        if kind=='insert':assert i>0 and i-1 not in insertions;insertions[i-1]=j
    assert len(matches)==137 and len(insertions)==4
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\n');rows=[];direct=0;replaced=0
    for i,w in enumerate(a):
        j=matches[i];assert refs.get(4*i)==tr.get(4*j)
        if w==b[j]:direct+=1
        else:replaced+=1
        if w==b[j] and i not in insertions:continue
        k=insertions.get(i);patch=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(w),replacement=hex(b[j]),expected_relocations=spec(refs.get(4*i,[])),replacement_relocations=spec(tr.get(4*j,[])),note='Normalize all-path-proved FP/register allocation, private spill permutation and repeated constants',insert_after=hex(b[k]) if k is not None else '',insert_after_relocations='-' if k is not None else '',omit='false')
        if k is not None:assert not tr.get(4*k)
        writer.writerow(patch);rows.append(patch)
    assert direct==62 and replaced==75
    guards=O/'selected-guards-v13.csv';assert not guards.exists();guards.write_bytes(head+stream.getvalue().encode());(O/'guard-suffix-v13.csv').write_bytes(stream.getvalue().encode());routes={}
    for kind in ('generated','generic'):
        before=assemble(emit(O/'baseline-v5-owner.o',kind,B/'conker/retail_word_patches.us.csv'),'baseline-v13-'+kind)
        assert before.read_bytes()==(B/'conker/build/src/game/generated_15F680.c.o').read_bytes()
        reference=assemble(emit(O/'baseline-v5-owner.o',kind,B/'conker/retail_word_patches.us.csv',{FN:O/'original-v9.o'}),'original-substitution-v13-'+kind)
        after=assemble(emit(raw,kind,guards),'selected-v13-'+kind)
        assert payload(after,FN)==(truth,tr) and after.read_bytes()==reference.read_bytes()
        assert same_functions(before,after,(FN,))==30 and normalized_pools(before)==normalized_pools(after)
        routes[kind]=dict(object=after.name,SHA256=sha(after))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    q=dict(passed=True,raw_words=137,retail_words=141,raw_frame=56,retail_frame=56,direct_retained_words=direct,word_replacements=replaced,guard_rows=len(rows),insertions=4,omissions=0,
        inserted_retail_indices=[r['retail_index'] for r in row['insertions']],inserted_words=[r['word'] for r in row['insertions']],all30_raw_padded_neighbors_and_pools_fixed=True,retained_assembly_providers=4,
        both_full_owners_equal_independent_original_substitution=True,prior_guard_ledger_is_identical_prefix=True,SDK_memcpy_declaration_before_all_uses_is_code_unchanged_for_neighbors=True,universal_all_path_proof='static-v12.json',
        source_SHA256=sha(source),raw_SHA256=sha(raw),routes=routes,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
