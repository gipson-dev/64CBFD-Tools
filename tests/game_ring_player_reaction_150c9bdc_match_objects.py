"""Both complete owners, every guard/insertion, actual links and access cuts."""
from tools.tests.game_ring_player_reaction_150c9bdc_match_guest import *
from tools.tests.game_ring_player_reaction_150c9bdc_match_selection import assemble
from tools import pad_generated_object as pg
import csv,hashlib,io,subprocess,sys
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly,restore_labels
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
FN='func_150C9BDC';OWNER='generated_F5800';GUARDS=O/'selected-guards-v10.csv'
def emit(obj,kind,guards,overrides=None):
    opts=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides)
    return pg.emit_padded_assembly(obj,B/'conker/asm/F5800.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/F5800.s')
def main():
    assert not(O/'objects-v17.json').exists();truth=payload(O/'original-v10.o',FN);raw=O/'selected-v10-owner.o';baseline=O/'baseline-v5-owner.o'
    for kind in('generated','generic'):
        obj=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv',{FN:O/'original-v10.o'}),'original-substitution-v17-'+kind);assert obj.read_bytes()==(O/('selected-v10-'+kind+'.o')).read_bytes()
    assert GUARDS.read_bytes().startswith((B/'conker/retail_word_patches.us.csv').read_bytes())
    rows=[r for r in csv.DictReader(io.StringIO(GUARDS.read_text()))if r['filename']==OWNER];indices=[i for i,r in enumerate(rows)if r['function']==FN];assert len(indices)==38
    mutation=O/'guard-mutation-v17.csv';assert not mutation.exists();controls=[]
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
                if label!='removed':
                    try:emit(raw,kind,mutation)
                    except ValueError as e:assert FN in str(e),str(e)
                    else:raise AssertionError(('stale guard accepted',serial,kind,label))
                else:
                    obj=assemble(emit(raw,kind,mutation),f'guard-removal-v17-{serial}-{kind}');assert payload(obj,FN)!=truth
                controls.append(dict(row=serial,offset=rows[index]['offset'],kind=kind,mutation=label,CSV_SHA256=digest))
        if serial%10==0:print(json.dumps(dict(guards_checked=serial+1)),flush=True)
    inserted=[i for i in indices if rows[i]['insert_after']];assert len(inserted)==1
    for label in('inserted-word','inserted-binding'):
        changed=[dict(r)for r in rows];row=changed[inserted[0]]
        if label=='inserted-word':row['insert_after']=hex(int(row['insert_after'],0)^4)
        else:row['insert_after_relocations']='R_MIPS_LO16:wrong_inserted_binding'
        digest=write(changed)
        for kind in('generated','generic'):
            obj=assemble(emit(raw,kind,mutation),'negative-v17-'+label+'-'+kind);assert payload(obj,FN)!=truth;controls.append(dict(kind=kind,mutation=label,CSV_SHA256=digest))
    routes=[]
    for label,path in(('original',O/'original-v10.o'),('raw',raw),('normalized',O/'normalized-v10.o'),('generated',O/'selected-v10-generated.o'),('generic',O/'selected-v10-generic.o')):
        data,refs=payload(path,FN);routes.append((label,assemble(assembly(data,refs,FN),'rebase-v17-'+label),data,refs))
    used={n for _,_,_,refs in routes for values in refs.values()for _,n in values};assert used=={'func_1505D024','D_800CC2D0','D_800D121C'},used
    for group in range(4):
        entry=ENTRY+group*0x1000000;syms={n:SYMBOLS[n]for n in used}
        if group:
            base=0x81000000+(0x7ffc,0x8000,0xfffc)[group-1];syms={'D_800CC2D0':base,'D_800D121C':base+25*812,'func_1505D024':0x11000000+(0x7ffc,0x8000,0xfffc)[group-1]}
        retail=tuple(bound_blob(*truth,syms))
        for label,obj,data,refs in routes:
            script=O/f'rebase-v17-{group}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists();script.write_text(''.join(n+' = '+hex(v)+';\n'for n,v in sorted(syms.items()))+'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,linked=sections(elf)['.text'];prediction=tuple(bound_blob(data,refs,syms));size=len(data);assert address==entry and linked[:size]==struct.pack('>'+str(len(prediction))+'I',*prediction)and linked[size:]==bytes(len(linked)-size)
            if label=='raw':assert len(prediction)==121 and sum(w==retail[i+(i>=29)]for i,w in enumerate(prediction))==84
            else:assert prediction==retail
    original,_,normal=streams();pairs=0;max_accesses=0
    assert not hasattr(Machine(original,Case()),'fcsr'),'Unexpected FCSR model change'
    for c in(Case(active=0),Case(),Case(kind=83,peer=25,peerflag=255),Case(radius=bits(155.)),Case(active=2,real=1,mutation=3,peer=24),Case(real=1,gate=1),Case(real=1,health=0),Case(active=2,geometry=8,origin=bits(1000.),realm=1,mutation=8,peer=24)):
        full=Machine(original,c).run();max_accesses=max(max_accesses,full.all_accesses)
        for cut in range(full.all_accesses+1):
            models=[]
            for words in(original,normal):
                m=Machine(words,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:assert cut==full.all_accesses
                models.append(m)
            a,b=models;assert(state(a),a.current_pc,a.dispatched_word,a.delay_of)==(state(b),b.current_pc,b.dispatched_word,b.delay_of);pairs+=1
    report=dict(passed=True,all_18_other_functions_and_pools_fixed=True,both_original_substitution_full_objects_equal=True,raw_words=121,retail_words=122,direct_retained_words=84,guard_rows=38,word_replacements=37,insertions=1,omissions=0,effective_controls=len(controls),control_details=controls,actual_GNU_links=20,external_binding_sets=4,table_end_alias_retained_in_rebases=True,signed_HI16_LO16_carries=True,raw_differences_honest=True,normalized_complete_access_fault_states_equal=True,dispatched_root_and_connected_provider_access_cut_pairs=pairs,max_executed_memory_accesses=max_accesses,FCSR_model_present=False,hardware_FCSR_claimed=False,source_installed=False,matching_credit=0)
    (O/'objects-v17.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='control_details'}),flush=True)
if __name__=='__main__':main()
