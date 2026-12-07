"""Select the closed C body and check both complete-owner padding routes."""
from tools.experiments.game_random_angle_dispatch_1514c858_match import *
import csv,io
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly,restore_labels
OWNER='generated_176A00'
def assemble(text,label):
    source,obj=O/(label+'.s'),O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True)
    (O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
    assert not(O/'selection-v15.json').exists()
    selected=O/'selected-source-v15.c';raw=O/'selected-v15-owner.o'
    assert not selected.exists()and not raw.exists();selected.write_bytes((O/'candidate-v10-phase-samples.c').read_bytes());raw=evaluate(selected,'selected-v15');qualify_raw(raw)
    assert same_functions(O/'baseline-v7-owner.o',raw,(FN,))==35 and normalized_pools(raw)==normalized_pools(O/'baseline-v7-owner.o')
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v15')
    truth,rr=payload(original,FN);blob,refs=payload(raw,FN);assert len(truth)==len(blob)==540 and refs==rr
    assert tuple(bound_blob(truth,rr,SYMBOLS))==struct.unpack('>135I',(O/'original-target.bin').read_bytes())
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n')
    spec=lambda values:';'.join(k+':'+n for k,n in values)or'-'
    rows=[];direct=0
    for i in range(135):
        at=i*4;before=int.from_bytes(blob[at:at+4],'big');after=int.from_bytes(truth[at:at+4],'big');oldr=refs.get(at,[]);newr=rr.get(at,[])
        if before==after and oldr==newr:direct+=1;continue
        row=dict(filename=OWNER,function=FN,offset=hex(at),expected=hex(before),replacement=hex(after),expected_relocations=spec(oldr),replacement_relocations=spec(newr),
            note='Normalize closed random-angle GPR/FPR roles, independent saved-pair order and private baseZ cell',insert_after='',insert_after_relocations='',omit='false')
        writer.writerow(row);rows.append(row)
    assert direct==118 and len(rows)==17
    suffix=out.getvalue().encode();guards=O/'selected-guards-v15.csv';assert not guards.exists();guards.write_bytes(head+suffix);(O/'guard-suffix-v15.csv').write_bytes(suffix)
    assemble(assembly(truth,rr,FN),'normalized-v15');routes={}
    for kind in('generated','generic'):
        def emit(obj,ledger):
            opts=dict(filename=OWNER,word_patches_path=ledger)
            return pg.emit_padded_assembly(obj,B/'conker/asm/176A00.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/176A00.s')
        old=assemble(emit(O/'baseline-v7-owner.o',B/'conker/retail_word_patches.us.csv'),'baseline-v15-'+kind)
        assert old.read_bytes()==(B/'conker/build/src/game/generated_176A00.c.o').read_bytes()
        obj=assemble(emit(raw,guards),'selected-v15-'+kind);assert payload(obj,FN)==payload(original,FN)
        assert same_functions(old,obj,(FN,))==35 and normalized_pools(obj)==normalized_pools(old)
        routes[kind]=dict(object=obj.name,sha256=sha(obj))
    assert routes['generated']['sha256']==routes['generic']['sha256']
    q=dict(passed=True,source_SHA256=sha(selected),raw_SHA256=sha(raw),raw_words=135,retail_words=138,frame=216,direct_retained_words=118,
        word_replacements=17,guard_rows=17,insertions=0,omissions=0,all_35_other_raw_and_padded_functions_fixed=True,
        entire_raw_and_padded_pools_fixed=True,all_target_relocations_unchanged=True,profile_unchanged=True,old_guard_ledger_identical_byte_prefix=True,
        private_baseZ_cell_map=[0xa0,0xa4],structural_proof='closed-roles-v14.json',routes=routes,
        guest_native_object_fault_rebase_full_image_and_production_gates_still_required=True,source_installed=False,matching_credit=0)
    caller_selected=O/'selected-caller-source-v15.c';assert not caller_selected.exists();caller_selected.write_bytes((O/'caller-candidate-v9.c').read_bytes())
    caller_routes={}
    assert same_functions(O/'caller-baseline-v9-owner.o',O/'caller-candidate-v9-owner.o')==2
    for kind in('generated','generic'):
        def emit_caller(obj):
            opts=dict(filename='generated_E0F60',word_patches_path=B/'conker/retail_word_patches.us.csv')
            return pg.emit_padded_assembly(obj,B/'conker/asm/E0F60.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/E0F60.s')
        before=assemble(emit_caller(O/'caller-baseline-v9-owner.o'),'caller-baseline-v15-'+kind)
        after=assemble(emit_caller(O/'caller-candidate-v9-owner.o'),'caller-selected-v15-'+kind)
        assert before.read_bytes()==after.read_bytes()==(B/'conker/build/src/game/generated_E0F60.c.o').read_bytes()
        caller_routes[kind]=dict(object=after.name,SHA256=sha(after))
    q.update(body_words=135,trailing_alignment_zero_words=3,selected_caller_source_SHA256=sha(caller_selected),caller_all2_raw_functions_and_pools_fixed=True,
             caller_both_full_padded_objects_identical_to_frozen_production=True,caller_routes=caller_routes,paired_C_prototype_correction_required=True)
    (O/'selection-v15.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
