"""Stage the semantic scan with a guarded duplicated table-address low word."""
from tools.experiments.game_ring_player_reaction_150c9bdc_match import *
import csv,io
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly,restore_labels
FN='func_150C9BDC';OWNER='generated_F5800'
def assemble(text,label):
    source,obj=O/(label+'.s'),O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True);(O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
    assert not(O/'selection-v10.json').exists()
    selected=O/'selected-source-v10.c';assert not selected.exists();data=(O/'candidate-v6-do.c').read_bytes();assert data.endswith(b'\n\n');selected.write_bytes(data[:-1])
    raw=evaluate(selected,'selected-v10');qualify_raw(raw)
    assert same_functions(O/'baseline-v5-owner.o',raw,(FN,))==18
    assert normalized_pools(raw)==normalized_pools(O/'baseline-v5-owner.o')
    q=subprocess.run(['python3','-B','tools/check_ring_updater_150c8a68_pool.py',str(raw)],cwd=R,capture_output=True,text=True);(O/'existing-ring-pool-v10.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n';original=assemble(text,'original-v10');truth,rr=payload(original,FN);blob,refs=payload(raw,FN)
    assert len(truth)==488 and len(blob)==484
    assert tuple(bound_blob(truth,rr,SYMBOLS))==struct.unpack('>122I',(O/'original-target.bin').read_bytes())
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));assert head.endswith(b'\n')
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n');rows=[];direct=0
    spec=lambda values:';'.join(k+':'+n for k,n in values)or'-'
    for i in range(121):
        offset=i*4;at=(i+(i>=29))*4
        before,after=int.from_bytes(blob[offset:offset+4],'big'),int.from_bytes(truth[at:at+4],'big');oldr,newr=refs.get(offset,[]),rr.get(at,[])
        equal=before==after and oldr==newr;direct+=equal
        if equal and i!=28:continue
        inserted=truth[116:120]if i==28 else b''
        if inserted:assert inserted.hex()=='26d60000'and rr[116]==[('R_MIPS_LO16','D_800CC2D0')]
        row=dict(filename=OWNER,function=FN,offset=hex(offset),expected=hex(before),replacement=hex(after),expected_relocations=spec(oldr),replacement_relocations=spec(newr),note='Normalize player scan opening address schedule, closed saved-register allocation and commutative comparisons',insert_after=hex(int.from_bytes(inserted,'big'))if inserted else'',insert_after_relocations=spec(rr.get(116,[]))if inserted else'',omit='false');writer.writerow(row);rows.append(row)
    assert direct==84 and len(rows)==38
    suffix=out.getvalue().encode();guards=O/'selected-guards-v10.csv';assert not guards.exists();guards.write_bytes(head+suffix);(O/'guard-suffix-v10.csv').write_bytes(suffix)
    assemble(assembly(truth,rr,FN),'normalized-v10');routes={}
    for kind in('generated','generic'):
        def emit(obj,ledger):
            opts=dict(filename=OWNER,word_patches_path=ledger)
            return pg.emit_padded_assembly(obj,B/'conker/asm/F5800.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/F5800.s')
        old=assemble(emit(O/'baseline-v5-owner.o',B/'conker/retail_word_patches.us.csv'),'baseline-v10-'+kind);assert old.read_bytes()==(B/'conker/build/src/game/generated_F5800.c.o').read_bytes()
        obj=assemble(emit(raw,guards),'selected-v10-'+kind);assert payload(obj,FN)==payload(original,FN)
        assert same_functions(old,obj,(FN,))==18 and normalized_pools(obj)==normalized_pools(old)
        routes[kind]=dict(object=obj.name,sha256=sha(obj))
    assert routes['generated']['sha256']==routes['generic']['sha256']
    report=dict(passed=True,source_SHA256=sha(selected),raw_SHA256=sha(raw),raw_words=121,retail_words=122,frame=104,direct_retained_words=84,word_replacements=37,guard_rows=38,insertions=1,inserted_word='addiu S6,S6,%lo(D_800CC2D0)',insertion_after_raw_index=28,omissions=0,all_18_other_raw_and_padded_functions_fixed=True,entire_raw_and_padded_pools_fixed=True,existing_ring_pool_checker_passed=True,profile_unchanged=True,old_guard_ledger_identical_byte_prefix=True,routes=routes,behavioral_qualification_still_required=True,source_installed=False,matching_credit=0)
    (O/'selection-v10.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
