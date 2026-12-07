"""Select the closed C body and check both complete-owner padding routes."""
from tools.experiments.game_linked_actor_position_150b17dc_match import *
import csv,io
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly,restore_labels
OWNER='generated_DE5A0'
def assemble(text,label):
    source,obj=O/(label+'.s'),O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True)
    (O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
    assert not(O/'selection-v11.json').exists()
    selected=O/'selected-source-v11.c';raw=O/'selected-v11-owner.o'
    assert not selected.exists()and not raw.exists();selected.write_bytes((O/'candidate-v9.c').read_bytes());raw=evaluate(selected,'selected-v11');qualify_raw(raw)
    assert same_functions(O/'baseline-v7-owner.o',raw,(FN,))==4 and normalized_pools(raw)==normalized_pools(O/'baseline-v7-owner.o')
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v11')
    truth,rr=payload(original,FN);blob,refs=payload(raw,FN);assert len(truth)==len(blob)==516 and refs==rr
    assert tuple(bound_blob(truth,rr,SYMBOLS))==struct.unpack('>129I',(O/'original-target.bin').read_bytes())
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n')
    spec=lambda values:';'.join(k+':'+n for k,n in values)or'-'
    rows=[];direct=0
    for i in range(129):
        at=i*4;before=int.from_bytes(blob[at:at+4],'big');after=int.from_bytes(truth[at:at+4],'big');oldr=refs.get(at,[]);newr=rr.get(at,[])
        if before==after and oldr==newr:direct+=1;continue
        row=dict(filename=OWNER,function=FN,offset=hex(at),expected=hex(before),replacement=hex(after),expected_relocations=spec(oldr),replacement_relocations=spec(newr),
            note='Normalize closed linked-actor FPR allocation and private unused selector-index cell',insert_after='',insert_after_relocations='',omit='false')
        writer.writerow(row);rows.append(row)
    assert direct==96 and len(rows)==33
    suffix=out.getvalue().encode();guards=O/'selected-guards-v11.csv';assert not guards.exists();guards.write_bytes(head+suffix);(O/'guard-suffix-v11.csv').write_bytes(suffix)
    assemble(assembly(truth,rr,FN),'normalized-v11');routes={}
    for kind in('generated','generic'):
        def emit(obj,ledger):
            opts=dict(filename=OWNER,word_patches_path=ledger)
            return pg.emit_padded_assembly(obj,B/'conker/asm/DE5A0.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/DE5A0.s')
        old=assemble(emit(O/'baseline-v7-owner.o',B/'conker/retail_word_patches.us.csv'),'baseline-v11-'+kind)
        assert old.read_bytes()==(B/'conker/build/src/game/generated_DE5A0.c.o').read_bytes()
        obj=assemble(emit(raw,guards),'selected-v11-'+kind);assert payload(obj,FN)==payload(original,FN)
        assert same_functions(old,obj,(FN,))==4 and normalized_pools(obj)==normalized_pools(old)
        routes[kind]=dict(object=obj.name,sha256=sha(obj))
    assert routes['generated']['sha256']==routes['generic']['sha256']
    q=dict(passed=True,source_SHA256=sha(selected),raw_SHA256=sha(raw),raw_words=129,retail_words=129,frame=64,direct_retained_words=96,
        word_replacements=33,guard_rows=33,insertions=0,omissions=0,all_four_other_raw_and_padded_functions_fixed=True,
        entire_raw_and_padded_pools_fixed=True,all_target_relocations_unchanged=True,profile_unchanged=True,old_guard_ledger_identical_byte_prefix=True,
        private_index_cell_map=[0x38,0x3c],structural_proof='structural-v10.json',routes=routes,
        guest_native_object_fault_rebase_full_image_and_production_gates_still_required=True,source_installed=False,matching_credit=0)
    (O/'selection-v11.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
