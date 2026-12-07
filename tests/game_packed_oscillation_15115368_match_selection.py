"""Stage the proved semantic C body and checked return/allocation normalization."""
from pathlib import Path
import csv,hashlib,io,json,struct,subprocess,sys
from tools.experiments.game_packed_oscillation_15115368_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly,restore_labels
FN='func_15115368';OWNER='generated_142560';SOURCE='conker/src/game/'+OWNER+'.c'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert not(O/'selection-v28.json').exists();assert json.loads((O/'symbolic-v25.json').read_bytes())['passed']
    fragment=(O/'isolated-v22-elapsed-slot.c').read_text();fragment=fragment[fragment.index('#include "structs.h"'):]
    old=(B/SOURCE).read_text();stub='s32 func_15115368() {\n    return 0;\n}';assert old.count(stub)==1
    source=O/'selected-source-v28.c';assert not source.exists();source.write_text(old.replace(stub,fragment.rstrip()))
    before=evaluate(B/SOURCE,'baseline-v28',True);raw=evaluate(source,'selected-v28',True)
    qualify_raw(raw)
    neighbors=same_functions(before,raw,(FN,));assert normalized_pools(before)==normalized_pools(raw)
    def assemble(text,label):
        f,obj=O/(label+'.s'),O/(label+'.o');assert not f.exists()and not obj.exists();f.write_text(text)
        q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(f)],cwd=R,capture_output=True,text=True);(O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v28')
    truth,trefs=payload(original,FN);data,refs=payload(raw,FN);assert len(truth)==600 and len(data)==596
    assert tuple(bound_blob(truth,trefs,SYMBOLS))==struct.unpack('>150I',(O/'original-target.bin').read_bytes())
    # The source already implements every public effect. The one inserted word is
    # the duplicate saved-RA reload in the retail activation-return delay slot.
    insertion=112;raw_words=list(struct.unpack('>149I',data));retail_words=list(struct.unpack('>150I',truth));assert raw_words[insertion]>>26==40 and raw_words[insertion]&65535==0x4f
    assert retail_words[113]==0x8fbf0014
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));assert head.endswith(b'\n')
    buffer=io.StringIO(newline='');writer=csv.DictWriter(buffer,fieldnames=fields,lineterminator='\n');rows=[];out=[];outrefs={};direct=0;shift=0
    spec=lambda values:';'.join(k+':'+n for k,n in values)or'-'
    for index,w in enumerate(raw_words):
        destination=index+shift;new=retail_words[destination];oldr=refs.get(4*index,[]);newr=trefs.get(4*destination,[])
        if w==new and oldr==newr:direct+=1
        if w!=new or oldr!=newr or index==insertion:
            note=('Normalize interval-bound/flag allocation and unreachable comparison'if index<38 else 'Normalize tick/float scheduling and typed player address placement'if index<84 else 'Normalize origin/drop temporary allocation'if index<111 else 'Normalize activation return with duplicated saved-RA delay reload'if index<=112 else 'Normalize distance temporary allocation and shared branch-likely return')
            row=dict(filename=OWNER,function=FN,offset=hex(4*index),expected=hex(w),replacement=hex(new),expected_relocations=spec(oldr),replacement_relocations=spec(newr),note=note,insert_after=hex(retail_words[destination+1])if index==insertion else'',insert_after_relocations=spec(trefs.get(4*(destination+1),[]))if index==insertion else'',omit='false');writer.writerow(row);rows.append(row)
        out.append(new)
        if newr:outrefs[4*destination]=newr
        if index==insertion:
            out.append(retail_words[destination+1]);rr=trefs.get(4*(destination+1),[])
            if rr:outrefs[4*(destination+1)]=rr
            shift+=1
    assert struct.pack('>150I',*out)==truth and outrefs==trefs
    suffix=buffer.getvalue().encode();(O/'guard-suffix-v28.csv').write_bytes(suffix);guard=O/'selected-guards-v28.csv';guard.write_bytes(head+suffix)
    normal=assemble(assembly(truth,trefs,FN),'normalized-v28');assert payload(normal,FN)==payload(original,FN)
    routes={}
    for kind in('generated','generic'):
        def emit(obj,g):
            options=dict(filename=OWNER,word_patches_path=g)
            return pg.emit_padded_assembly(obj,B/'conker/asm/142560.s',**options)if kind=='generated'else restore_labels(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**options),B/'conker/asm/142560.s')
        oldobj=assemble(emit(before,B/'conker/retail_word_patches.us.csv'),'baseline-v28-'+kind)
        assert oldobj.read_bytes()==(B/'conker/build/src/game/generated_142560.c.o').read_bytes(),kind+' baseline route differs'
        obj=assemble(emit(raw,guard),'selected-v28-'+kind);assert payload(obj,FN)==payload(original,FN)
        assert same_functions(oldobj,obj,(FN,))==neighbors and normalized_pools(obj)==normalized_pools(oldobj)
        routes[kind]=dict(object=obj.name,sha256=sha(obj))
    assert routes['generated']['sha256']==routes['generic']['sha256']
    report=dict(passed=True,source=source.name,source_sha256=sha(source),raw=raw.name,raw_sha256=sha(raw),raw_words=149,retail_words=150,frame=64,direct_retained_words=direct,guard_rows=len(rows),inserted_words=1,inserted_kind='Duplicated lw ra,0x14(sp) in activation-return branch delay',omitted_words=0,core_public_transfer_proved_before_any_guards=True,source_padding_or_unused_declarations_introduced=False,profile_unchanged=True,ABI='void(u8 *)',other_raw_and_padded_functions_fixed=neighbors,pools_fixed=True,routes=routes,old_ledger_identical_byte_prefix=True,normalization_scope='Interval bound/flag coloring and unreachable duplicate; caller-saved allocation, float operand order, player address scheduling, and shared-return/RA restoration layout.',source_installed=False,matching_credit=0)
    (O/'selection-v28.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)

if __name__=="__main__":main()
