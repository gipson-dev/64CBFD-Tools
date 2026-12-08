"""Apply the proved closed initializer normalization through both real padders."""
from tools.experiments.game_tagged_dynamics_constructor_1518a3c0_match import *
from tools.experiments.game_tagged_dynamics_constructor_1518a3c0_match import assemble
import csv,io
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import restore_labels
def emit(obj,kind,guards,overrides=None):
    opts=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides)
    return pg.emit_padded_assembly(obj,B/'conker/asm/1B7870.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/1B7870.s')
def main():
    p=O/'selection-v23.json';assert not p.exists()and json.loads((O/'static-v22.json').read_bytes())['passed']
    source=O/'selected-source-v31.c';raw=O/'selected-v31-owner.o';qualify_raw(raw)
    data,refs=payload(raw,FN);truth,tr=payload(O/'original-v20.o',FN);a,b=struct.unpack('>140I',data),struct.unpack('>141I',truth)
    k=60;assert b[k]==0x240e00ff and a[59]==0x3c080004;head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\n');rows=[];direct=0;replacements=0
    for i,w in enumerate(a):
        j=i+(i>=k);wanted=b[j]
        if w==wanted:direct+=1
        else:replacements+=1
        if w==wanted and i!=k-1:continue
        assert not refs.get(i*4)and not tr.get(j*4)
        row=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(w),replacement=hex(wanted),expected_relocations='-',replacement_relocations='-',note='Normalize symbolically proved initializer register allocation, independent stores and repeated color constant',insert_after=hex(b[k])if i==k-1 else'',insert_after_relocations='-'if i==k-1 else'',omit='false');writer.writerow(row);rows.append(row)
    assert direct==107 and replacements==33 and len(rows)==33
    guards=O/'selected-guards-v23.csv';assert not guards.exists();guards.write_bytes(head+stream.getvalue().encode());(O/'guard-suffix-v23.csv').write_bytes(stream.getvalue().encode());routes={}
    for kind in('generated','generic'):
        before=assemble(emit(O/'baseline-v10-owner.o',kind,B/'conker/retail_word_patches.us.csv'),'baseline-v23-'+kind);assert before.read_bytes()==(B/'conker/build/src/game/generated_1B7870.c.o').read_bytes()
        reference=assemble(emit(O/'baseline-v10-owner.o',kind,B/'conker/retail_word_patches.us.csv',{FN:O/'original-v20.o'}),'original-substitution-v23-'+kind)
        after=assemble(emit(raw,kind,guards),'selected-v23-'+kind);assert payload(after,FN)==(truth,tr)and after.read_bytes()==reference.read_bytes()
        assert same_functions(before,after,(FN,))==2 and normalized_pools(before)==normalized_pools(after);routes[kind]=dict(object=after.name,SHA256=sha(after))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    q=dict(passed=True,raw_words=140,retail_words=141,raw_frame=176,retail_frame=176,direct_retained_words=107,guard_rows=33,word_replacements=33,insertions=1,inserted_word='0x240E00FF',inserted_before_original_index=60,omissions=0,
           both_other_raw_padded_functions_and_pools_fixed=True,both_full_owners_equal_independent_original_substitution=True,existing_guard_ledger_is_identical_prefix=True,all_named_relocation_offsets_shifted_exactly=True,
           universal_four_path_symbolic_byte_value_proof='static-v22.json',source_SHA256=sha(source),raw_SHA256=sha(raw),routes=routes,source_installed=False,matching_credit=0)
    p.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
