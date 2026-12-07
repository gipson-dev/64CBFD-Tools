"""Rebuild the complete owner and stage relocation-aware compiler normalization."""
from tools.experiments.game_mesh_centroid_rotation_151196d4_match import *
import csv,io
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly,restore_labels
FN='func_151196D4';OWNER='generated_142560'
def assemble(text,label):
    source,obj=O/(label+'.s'),O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True);(O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
    assert not(O/'selection-v16.json').exists();body=(O/'isolated-v15-separate-point.c').read_text();body=body[body.index('extern f32 D_800A315C;'):]
    body=body.replace('''            if (threshold < (s32)((u32)(pointZ * pointZ) + (u32)(pointX * pointX))) {
            group++;
            cursor->v.flag = group;
            func_151194D4(mesh, cursor->v.ob, threshold, group);
            }''','''            if (threshold < (s32)((u32)(pointZ * pointZ) + (u32)(pointX * pointX))) {
                group++;
                cursor->v.flag = group;
                func_151194D4(mesh, cursor->v.ob, threshold, group);
            }''')
    old=(B/'conker/src/game/generated_142560.c').read_text();stub='s32 func_151196D4() {\n    return 0;\n}';assert old.count(stub)==1
    selected=O/'selected-source-v16.c';assert not selected.exists();selected.write_text(old.replace(stub,body.rstrip()))
    raw=evaluate(selected,'selected-v16',True);qualify_raw(raw)
    assert same_functions(O/'baseline-v12-owner.o',raw,(FN,))==83 and normalized_pools(raw)==normalized_pools(O/'baseline-v12-owner.o')
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n';original=assemble(text,'original-v16');truth,rr=payload(original,FN);blob,refs=payload(raw,FN)
    assert len(truth)==len(blob)==612 and tuple(bound_blob(truth,rr,SYMBOLS))==struct.unpack('>153I',(O/'original-target.bin').read_bytes())
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));assert head.endswith(b'\n')
    writerbuf=io.StringIO(newline='');writer=csv.DictWriter(writerbuf,fieldnames=fields,lineterminator='\n');rows=[]
    spec=lambda values:';'.join(k+':'+n for k,n in values)or'-'
    for offset in range(0,612,4):
        before,after=int.from_bytes(blob[offset:offset+4],'big'),int.from_bytes(truth[offset:offset+4],'big');oldr,newr=refs.get(offset,[]),rr.get(offset,[])
        if before==after and oldr==newr:continue
        row=dict(filename=OWNER,function=FN,offset=hex(offset),expected=hex(before),replacement=hex(after),expected_relocations=spec(oldr),replacement_relocations=spec(newr),note='Normalize mesh grouping register allocation and independent field/multiply scheduling',insert_after='',insert_after_relocations='',omit='false');writer.writerow(row);rows.append(row)
    guard=O/'selected-guards-v16.csv';suffix=writerbuf.getvalue().encode();guard.write_bytes(head+suffix);(O/'guard-suffix-v16.csv').write_bytes(suffix)
    normal=assemble(assembly(truth,rr,FN),'normalized-v16');assert payload(normal,FN)==payload(original,FN)
    routes={}
    for kind in('generated','generic'):
        def emit(obj,ledger):
            opts=dict(filename=OWNER,word_patches_path=ledger)
            return pg.emit_padded_assembly(obj,B/'conker/asm/142560.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/142560.s')
        baseline=assemble(emit(O/'baseline-v12-owner.o',B/'conker/retail_word_patches.us.csv'),'baseline-v16-'+kind)
        assert baseline.read_bytes()==(B/'conker/build/src/game/generated_142560.c.o').read_bytes()
        obj=assemble(emit(raw,guard),'selected-v16-'+kind);assert payload(obj,FN)==payload(original,FN)
        assert same_functions(baseline,obj,(FN,))==83 and normalized_pools(obj)==normalized_pools(baseline)
        routes[kind]=dict(object=obj.name,sha256=sha(obj))
    assert routes['generated']['sha256']==routes['generic']['sha256']
    report=dict(passed=True,source=selected.name,source_sha256=sha(selected),raw=raw.name,raw_sha256=sha(raw),raw_words=153,retail_words=153,frame=64,direct_words=153-len(rows),guards=len(rows),insertions=0,omissions=0,all_83_other_raw_and_padded_functions_fixed=True,pools_fixed=True,profile_unchanged=True,normalization_scope='Closed count/centroid/rotation GPR allocation, unsigned-add operand order and independent initial field/multiply schedule',routes=routes,old_guard_ledger_identical_byte_prefix=True,behavioral_qualification_still_required=True,source_installed=False,matching_credit=0)
    (O/'selection-v16.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
