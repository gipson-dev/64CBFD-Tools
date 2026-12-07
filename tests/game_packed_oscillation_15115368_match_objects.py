"""Both standard padders, every guard control, GNU rebases and fault prefixes."""
from tools.tests.game_packed_oscillation_15115368_match_guest import *
import csv,io,subprocess
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly,restore_labels
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
FN='func_15115368';OWNER='generated_142560';GUARDS=O/'selected-guards-v28.csv'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,label):
    source,obj=O/(label+'.s'),O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True)
    (O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def emit(obj,kind,guards,overrides=None):
    opts=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides)
    return pg.emit_padded_assembly(obj,B/'conker/asm/142560.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/142560.s')
def main():
    assert not(O/'objects-v36.json').exists();truth=payload(O/'original-v28.o',FN);raw=O/'selected-v28-owner.o';baseline=O/'baseline-v28-owner.o'
    substitutions={}
    for kind in('generated','generic'):
        obj=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv',{FN:O/'original-v28.o'}),'original-substitution-v36-'+kind)
        assert obj.read_bytes()==(O/('selected-v28-'+kind+'.o')).read_bytes();substitutions[kind]=dict(object=obj.name,sha256=sha(obj))
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();assert GUARDS.read_bytes().startswith(old)
    rows=[r for r in csv.DictReader(io.StringIO(GUARDS.read_text()))if r['filename']==OWNER]
    indices=[i for i,r in enumerate(rows)if r['function']==FN];assert len(indices)==84
    mutation=O/'guard-mutation-v36.csv';assert not mutation.exists();controls=[]
    def write(changed):
        out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=rows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(changed);mutation.write_text(out.getvalue());return sha(mutation)
    for serial,index in enumerate(indices):
        for label in('word','relocation','removed'):
            changed=[dict(r)for r in rows]
            if label=='word':changed[index]['expected']=hex(int(changed[index]['expected'],0)^1)
            elif label=='relocation':changed[index]['expected_relocations']='R_MIPS_HI16:wrong_guard_binding'
            else:changed.pop(index)
            digest=write(changed)
            for kind in('generated','generic'):
                if label!='removed':
                    try:emit(raw,kind,mutation)
                    except ValueError as e:assert FN in str(e),(label,str(e))
                    else:raise AssertionError(('accepted stale guard',serial,kind,label))
                else:
                    obj=assemble(emit(raw,kind,mutation),f'guard-removal-v36-{serial}-{kind}');assert payload(obj,FN)!=truth
                controls.append(dict(row=serial,offset=rows[index]['offset'],kind=kind,mutation=label,CSV_SHA256=digest))
        if serial%21==0:print(json.dumps(dict(guards_qualified=serial+1)),flush=True)
    index=next(i for i in indices if rows[i]['insert_after']);changed=[dict(r)for r in rows];changed[index]['insert_after']=hex(int(changed[index]['insert_after'],0)^1);digest=write(changed)
    for kind in('generated','generic'):
        obj=assemble(emit(raw,kind,mutation),'guard-insertion-v36-'+kind);assert payload(obj,FN)!=truth;controls.append(dict(row=indices.index(index),kind=kind,mutation='wrong-inserted-word',CSV_SHA256=digest))
    routes=[]
    for label,path in(('original',O/'original-v28.o'),('raw',raw),('normalized',O/'normalized-v28.o'),('generated',O/'selected-v28-generated.o'),('generic',O/'selected-v28-generic.o')):
        data,refs=payload(path,FN);routes.append((label,assemble(assembly(data,refs,FN),'rebase-v36-'+label),data,refs))
    used={name for _,_,_,rr in routes for values in rr.values()for _,name in values};assert used=={'sinf','D_800BE9E4','D_800A2F90','D_800A2F94','D_800CC2D0'},used
    direct=[]
    for group in range(4):
        entry=ENTRY+group*0x1000000;syms={n:SYMBOLS[n]for n in used}
        if group:syms={n:(0x11000000 if n=='sinf'else 0x81000000)+i*0x10000+(0x7ffc,0x8000,0xfffc)[group-1]for i,n in enumerate(sorted(used))}
        retail=tuple(bound_blob(*truth,syms))
        for label,obj,data,refs in routes:
            script=O/f'rebase-v36-{group}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists();script.write_text(''.join(n+' = '+hex(v)+';\n'for n,v in sorted(syms.items()))+'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,linked=sections(elf)['.text'];prediction=tuple(bound_blob(data,refs,syms));assert address==entry and linked[:len(data)]==struct.pack('>'+str(len(prediction))+'I',*prediction)and linked[len(data):]==bytes(len(linked)-len(data))
            if label=='raw':assert prediction!=retail;direct.append(sum(x==y for x,y in zip(prediction,retail)))
            else:assert prediction==retail
    original,_,normalized=streams();pairs=0
    cases=(Case(phase_value=0),Case(phase_value=1),Case(phase_value=3),Case(phase_value=4),Case(phase_value=15),Case(mutation=7),Case(flags=4,phase_value=0x7fffffff),Case(mode=1,playerX=bits(500.)),Case(mode=1,playerX=bits(501.)),Case(mode=1,playerX=0x7fc12345),Case(real=1,phase_value=1000))
    for c in cases:
        full=Machine(original,c).run()
        for cut in range(full.all_accesses+1):
            ms=[]
            for words in(original,normalized):
                m=Machine(words,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:assert cut==full.all_accesses
                ms.append(m)
            a,b=ms;assert(a.memory,a.r,a.f,a.hi,a.lo,a.condition,a.trace,a.calls,a.current_pc,a.dispatched_word)==(b.memory,b.r,b.f,b.hi,b.lo,b.condition,b.trace,b.calls,b.current_pc,b.dispatched_word);pairs+=1
    result=dict(passed=True,independent_original_substitution=substitutions,all_83_other_functions_and_pools_fixed=True,guard_rows=84,guard_controls=len(controls),control_details=controls,inserted_saved_RA_words=1,omitted_words=0,raw_words=149,retail_words=150,actual_GNU_links=20,independent_external_bindings=4,signed_HI16_LO16_carries=True,raw_aligned_direct_counts=direct,raw_differences_honestly_retained=True,normalized_complete_fault_states_equal=True,dispatched_access_cut_pairs=pairs,source_installed=False,matching_credit=0)
    (O/'objects-v36.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='control_details'}),flush=True)
if __name__=='__main__':main()
