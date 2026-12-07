"""Freeze the typed source and qualify both complete-owner padding routes."""
from tools.experiments.game_owner_packet_1514eecc_match import *
import csv,io,re
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import restore_labels
from tools.tests.game_owner_packet_1514eecc_match_closed import assemble
def emit(path,kind,guard,overrides=None):
    opts=dict(filename=OWNER,word_patches_path=guard,rodata_symbol='jtbl_800A5E20',function_objects=overrides)
    return pg.emit_padded_assembly(path,B/'conker/asm/179F30.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/179F30.s')
def main():
    assert not(O/'selection-v24.json').exists()
    text=(O/'candidate-v20-closed-created.c').read_text();start=text.index('void func_1514EECC(u8 *owner) {');end=text.index('\nvoid func_1514F110',start);body=text[start:end]
    lines=[];depth=0
    for line in body.splitlines():
        clean=line.strip()
        if not clean:lines.append('');continue
        before=depth-(1 if clean.startswith('}')else 0);lines.append('    '*before+clean);depth+=clean.count('{')-clean.count('}')
    assert depth==0
    text=text[:start]+'\n'.join(lines)+'\n'+text[end:]
    text=text.replace('/* The nested allocator copies128 bytes from this definition\'s start. */','/* The allocator copies 128 bytes: the source and the first 36 descriptor bytes. */')
    selected=O/'selected-source-v24.c';assert not selected.exists();selected.write_text(text);raw=evaluate(selected,'selected-v24')
    qualify_raw(raw);assert normalized_pools(raw)==normalized_pools(O/'baseline-v3-owner.o')
    truth,rr=payload(O/'original-v23.o',FN);data,refs=payload(raw,FN);assert len(data)==len(truth)==580
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=fields,lineterminator='\n');added=[];direct=0
    spec=lambda values:';'.join(k+':'+n for k,n in values)or'-'
    for i in range(145):
        off=4*i;a=int.from_bytes(data[off:off+4],'big');b=int.from_bytes(truth[off:off+4],'big');ar,br=refs.get(off,[]),rr.get(off,[])
        if a==b and ar==br:direct+=1;continue
        row=dict(filename=OWNER,function=FN,offset=hex(off),expected=hex(a),replacement=hex(b),expected_relocations=spec(ar),replacement_relocations=spec(br),note='Normalize proved unused frame gap, preserved absolute packet addresses, COP1 bit-transfer roles and independent initialization',insert_after='',insert_after_relocations='',omit='false');w.writerow(row);added.append(row)
    assert direct==75 and len(added)==70,(direct,len(added));guards=O/'selected-guards-v24.csv';assert not guards.exists();guards.write_bytes(head+s.getvalue().encode());(O/'guard-suffix-v24.csv').write_bytes(s.getvalue().encode())
    routes={}
    for kind in('generated','generic'):
        before=assemble(emit(O/'baseline-v3-owner.o',kind,B/'conker/retail_word_patches.us.csv'),'baseline-v24-'+kind)
        assert before.read_bytes()==(B/'conker/build/src/game/generated_179F30.c.o').read_bytes()
        reference=assemble(emit(O/'baseline-v3-owner.o',kind,B/'conker/retail_word_patches.us.csv',{FN:O/'original-v23.o'}),'original-substitution-v24-'+kind)
        after=assemble(emit(raw,kind,guards),'selected-v24-'+kind)
        assert payload(after,FN)==(truth,rr)and after.read_bytes()==reference.read_bytes()
        assert same_functions(before,after,(FN,))==77 and normalized_pools(before)==normalized_pools(after)
        routes[kind]=dict(object=after.name,SHA256=sha(after))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    q=dict(passed=True,raw_words=145,retail_words=145,raw_frame=296,retail_frame=288,direct_words=75,guard_rows=70,insertions=0,omissions=0,
           all77_other_raw_and_padded_functions_and_pools_fixed=True,both_full_objects_equal_independent_original_substitution=True,actual_profile_unchanged=True,
           exact_raw_runtime_identity_after_source_formatting=True,source_SHA256=sha(selected),raw_SHA256=sha(raw),routes=routes,
           existing_guard_ledger_is_identical_byte_prefix=True,proof='closed-proof-v23.json',source_definition_object_covers_actual128_byte_overlapping_copy=True,
           native_guest_provider_parent_fault_rebase_full_image_and_production_still_required=True,source_installed=False,matching_credit=0)
    (O/'selection-v24.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
