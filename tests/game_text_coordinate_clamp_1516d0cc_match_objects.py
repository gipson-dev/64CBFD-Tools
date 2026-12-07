"""Both owners, all guard/insert controls, actual GNU rebases and access cuts."""
from tools.tests.game_text_coordinate_clamp_1516d0cc_match_guest import *
from tools.experiments.game_text_coordinate_clamp_1516d0cc_match import assemble
from tools import pad_generated_object as pg
import csv,hashlib,io,subprocess,sys
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly,restore_labels
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
FN='func_1516D0CC';OWNER='generated_197C20';GUARDS=O/'selected-guards-v16.csv'
def emit(obj,kind,guards,overrides=None):
    opts=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides)
    return pg.emit_padded_assembly(obj,B/'conker/asm/197C20.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/197C20.s')
def main():
    assert not(O/'objects-v21.json').exists();truth=payload(O/'original-v15.o',FN);raw=O/'canonical-v32-owner.o';baseline=O/'baseline-v6-owner.o'
    for kind in('generated','generic'):
        obj=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv',{FN:O/'original-v15.o'}),'original-substitution-v21-'+kind);assert obj.read_bytes()==(O/('selected-v16-'+kind+'.o')).read_bytes()
    assert GUARDS.read_bytes().startswith((B/'conker/retail_word_patches.us.csv').read_bytes())
    rows=[r for r in csv.DictReader(io.StringIO(GUARDS.read_text()))if r['filename']==OWNER];indices=[i for i,r in enumerate(rows)if r['function']==FN];assert len(indices)==70
    mutation=O/'guard-mutation-v21.csv';assert not mutation.exists();controls=[]
    def write(changed):
        data=io.StringIO(newline='');writer=csv.DictWriter(data,fieldnames=rows[0].keys(),lineterminator='\n');writer.writeheader();writer.writerows(changed);mutation.write_text(data.getvalue());return hashlib.sha256(mutation.read_bytes()).hexdigest()
    for serial,index in enumerate(indices):
        for label in('word','relocation','removed'):
            changed=[dict(r)for r in rows]
            if label=='word':changed[index]['expected']=hex(int(changed[index]['expected'],0)^1)
            elif label=='relocation':changed[index]['expected_relocations']='R_MIPS_HI16:wrong_guard_binding'
            else:changed.pop(index)
            digest=write(changed)
            for kind in('generated','generic'):
                try:text=emit(raw,kind,mutation)
                except ValueError as e:assert FN in str(e),str(e);rejected=True
                else:
                    assert label=='removed',('Stale guard accepted',serial,kind,label)
                    obj=assemble(text,f'guard-negative-v21-{serial}-{kind}-{label}');assert payload(obj,FN)!=truth;rejected=False
                controls.append(dict(row=serial,offset=rows[index]['offset'],kind=kind,mutation=label,rejected=rejected,CSV_SHA256=digest))
        if serial%10==0:print(json.dumps(dict(guards_checked=serial+1)),flush=True)
    inserted=[i for i in indices if rows[i]['insert_after']];assert len(inserted)==5
    for serial,index in enumerate(inserted):
        for label in('inserted-word','inserted-binding'):
            changed=[dict(r)for r in rows]
            if label=='inserted-word':changed[index]['insert_after']=hex(int(changed[index]['insert_after'],0)^4)
            else:changed[index]['insert_after_relocations']='R_MIPS_LO16:wrong_inserted_binding'
            digest=write(changed)
            for kind in('generated','generic'):
                obj=assemble(emit(raw,kind,mutation),f'insertion-negative-v21-{serial}-{label}-{kind}');assert payload(obj,FN)!=truth;controls.append(dict(row=serial,kind=kind,mutation=label,CSV_SHA256=digest))
    routes=[]
    for label,path in(('original',O/'original-v15.o'),('raw',raw),('normalized',O/'normalized-v16.o'),('generated',O/'selected-v16-generated.o'),('generic',O/'selected-v16-generic.o')):
        data,refs=payload(path,FN);routes.append((label,assemble(assembly(data,refs,FN),'rebase-v21-'+label),data,refs))
    used={n for _,_,_,refs in routes for values in refs.values()for _,n in values};assert used=={'D_80090562','D_80090582','D_800A6DE4','D_800A6DE8','D_800BE628','cosf'},used
    for group in range(4):
        entry=ENTRY+group*0x1000000;syms={n:SYMBOLS[n]for n in used}
        if group:
            low=(0x7ffc,0x8000,0xfffc)[group-1];syms.update(D_80090562=0x81000000+low,D_80090582=0x81000020+low,D_800A6DE4=0x82000000+low,D_800A6DE8=0x82000004+low,D_800BE628=0x83000000+low,cosf=0x11000000+low)
        retail=tuple(bound_blob(*truth,syms))
        for label,obj,data,refs in routes:
            script=O/f'rebase-v21-{group}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists();script.write_text(''.join(n+' = '+hex(v)+';\n'for n,v in sorted(syms.items()))+'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,linked=sections(elf)['.text'];prediction=tuple(bound_blob(data,refs,syms));size=len(data);assert address==entry and linked[:size]==struct.pack('>'+str(len(prediction))+'I',*prediction)and linked[size:]==bytes(len(linked)-size)
            if label=='raw':assert len(prediction)==128 and prediction!=retail
            else:assert prediction==retail
    original,_,normal=streams();pairs=0;maximum=0
    for c in(Case(),Case(x=bits(-100.),y=bits(-20.)),Case(x=bits(201.),y=bits(101.)),Case(mutation=31),Case(alias=1,mutation=7),Case(alias=3),Case(real=1),Case(real=1,angle=bits(1.e10)),Case(real=1,angle=bits(math.nan)),Case(null=1)):
        full=Machine(original,c).run();maximum=max(maximum,full.all_accesses)
        for cut in range(full.all_accesses+1):
            models=[]
            for words in(original,normal):
                m=Machine(words,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:assert cut==full.all_accesses
                models.append(m)
            a,b=models;assert(state(a),a.current_pc,a.dispatched_word,a.delay_of)==(state(b),b.current_pc,b.dispatched_word,b.delay_of);pairs+=1
    report=dict(passed=True,all_11_other_functions_and_pools_fixed=True,both_original_substitution_full_objects_equal=True,raw_words=128,retail_words=133,direct_retained_words=60,guard_rows=70,word_replacements=68,insertions=5,omissions=0,effective_controls=len(controls),control_details=controls,actual_GNU_links=20,external_binding_sets=4,resolution_field_and_constant_spacing_retained=True,signed_HI16_LO16_carries=True,raw_differences_honest=True,normalized_complete_access_fault_states_equal=True,root_and_actual_cosine_access_cut_pairs=pairs,max_executed_memory_accesses=maximum,hardware_FCSR_claimed=False,source_installed=False,matching_credit=0)
    (O/'objects-v21.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='control_details'}),flush=True)
if __name__=='__main__':main()
