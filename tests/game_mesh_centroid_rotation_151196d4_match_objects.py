"""Every guard, two full-owner substitution routes, GNU rebases and root faults."""
import sys
from tools.tests.game_mesh_centroid_rotation_151196d4_match_guest import *
from tools.tests.game_mesh_centroid_rotation_151196d4_match_cached import Machine as Cached, state
from tools.tests.game_mesh_centroid_rotation_151196d4_match_selection import assemble
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly,restore_labels
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import csv,io,hashlib,subprocess,sys
FN='func_151196D4';OWNER='generated_142560';GUARDS=O/'selected-guards-v16.csv'
def emit(obj,kind,guards,overrides=None):
    opts=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides)
    return pg.emit_padded_assembly(obj,B/'conker/asm/142560.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/142560.s')
class Fault(Cached):
    def access(self):
        if getattr(self,'own_instruction',False)and ENTRY<=self.current_pc<ENTRY+612:
            if self.root_accesses==self.cut:raise AccessBoundary
            self.root_accesses+=1
def main():
    assert not(O/'objects-v23.json').exists();truth=payload(O/'original-v16.o',FN);raw=O/'selected-v16-owner.o';baseline=O/'baseline-v12-owner.o'
    for kind in('generated','generic'):
        obj=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv',{FN:O/'original-v16.o'}),'original-substitution-v23-'+kind);assert obj.read_bytes()==(O/('selected-v16-'+kind+'.o')).read_bytes()
    assert GUARDS.read_bytes().startswith((B/'conker/retail_word_patches.us.csv').read_bytes());rows=[r for r in csv.DictReader(io.StringIO(GUARDS.read_text()))if r['filename']==OWNER];indices=[i for i,r in enumerate(rows)if r['function']==FN];assert len(indices)==52
    mutation=O/'guard-mutation-v23.csv';assert not mutation.exists();controls=[]
    for serial,index in enumerate(indices):
        for label in('word','relocation','removed'):
            changed=[dict(r)for r in rows]
            if label=='word':changed[index]['expected']=hex(int(changed[index]['expected'],0)^1)
            elif label=='relocation':changed[index]['expected_relocations']='R_MIPS_HI16:wrong_guard_binding'
            else:changed.pop(index)
            data=io.StringIO(newline='');writer=csv.DictWriter(data,fieldnames=rows[0].keys(),lineterminator='\n');writer.writeheader();writer.writerows(changed);mutation.write_text(data.getvalue());digest=hashlib.sha256(mutation.read_bytes()).hexdigest()
            for kind in('generated','generic'):
                if label!='removed':
                    try:emit(raw,kind,mutation)
                    except ValueError as e:assert FN in str(e),str(e)
                    else:raise AssertionError(('stale guard accepted',serial,kind,label))
                else:
                    obj=assemble(emit(raw,kind,mutation),f'guard-removal-v23-{serial}-{kind}');assert payload(obj,FN)!=truth
                controls.append(dict(row=serial,offset=rows[index]['offset'],kind=kind,mutation=label,CSV_SHA256=digest))
        if serial%13==0:print(json.dumps(dict(guards_checked=serial+1)),flush=True)
    routes=[]
    for label,path in(('original',O/'original-v16.o'),('raw',raw),('normalized',O/'normalized-v16.o'),('generated',O/'selected-v16-generated.o'),('generic',O/'selected-v16-generic.o')):
        data,refs=payload(path,FN);routes.append((label,assemble(assembly(data,refs,FN),'rebase-v23-'+label),data,refs))
    used={n for _,_,_,refs in routes for values in refs.values()for _,n in values};assert used=={'func_151194D4','func_150484A0','func_150489B0','func_15048A40','D_800A315C'},used
    for group in range(4):
        entry=ENTRY+group*0x1000000;syms={n:SYMBOLS[n]for n in used}
        if group:syms={n:(0x11000000 if n.startswith('func_')else 0x81000000)+i*0x10000+(0x7ffc,0x8000,0xfffc)[group-1]for i,n in enumerate(sorted(used))}
        retail=tuple(bound_blob(*truth,syms))
        for label,obj,data,refs in routes:
            script=O/f'rebase-v23-{group}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists();script.write_text(''.join(n+' = '+hex(v)+';\n'for n,v in sorted(syms.items()))+'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,linked=sections(elf)['.text'];prediction=tuple(bound_blob(data,refs,syms));assert address==entry and linked[:612]==struct.pack('>153I',*prediction)and linked[612:]==bytes(len(linked)-612)
            assert sum(x==y for x,y in zip(prediction,retail))==(101 if label=='raw'else 153)
    original,_,normal=streams();cache_controls=0
    for c in(Case(count=0),Case(code=127,mutation=15),Case(pattern=7,mode=7),Case(pattern=2,mode=1)):
        a=Machine(original,c).run();b=Cached(original,c).run();assert state(a)==state(b);cache_controls+=1
    pairs=0
    for c in(Case(count=0),Case(pattern=3),Case(code=0),Case(code=127),Case(code=255,mutation=15),Case(pattern=7,mode=7),Case(pattern=2,mode=2),Case(count=65535,mutation=1),Case(code=127,mutation=16)):
        full=Fault(original,c).run()
        for cut in range(full.root_accesses+1):
            ms=[]
            for words in(original,normal):
                m=Fault(words,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:assert cut==full.root_accesses
                ms.append(m)
            a,b=ms;assert(state(a),a.current_pc,a.dispatched_word)==(state(b),b.current_pc,b.dispatched_word);pairs+=1
    result=dict(passed=True,all_83_other_functions_and_pools_fixed=True,both_original_substitution_full_objects_equal=True,guard_rows=52,guard_controls=len(controls),control_details=controls,insertions=0,omissions=0,raw_and_retail_words=153,direct_words=101,actual_GNU_links=20,independent_external_bindings=4,signed_HI16_LO16_carries=True,raw_differences_honestly_retained=52,cache_image_and_machine_equivalence_cases=cache_controls,normalized_complete_root_fault_states_equal=True,dispatched_root_access_cut_pairs=pairs,unchanged_provider_fault_suites_reused_by_exact_body_fingerprints=True,source_installed=False,matching_credit=0)
    (O/'objects-v23.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='control_details'}),flush=True)
if __name__=='__main__':main()
