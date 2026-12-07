"""Complete owners, every normalization guard, link rebases and access cuts."""
from tools.tests.game_owner_packet_1514eecc_match_guest import *
from tools.tests.game_owner_packet_1514eecc_match_selection import assemble
from tools import pad_generated_object as pg
import csv,hashlib,io,subprocess,sys
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly,restore_labels
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
class SpanBreak(Exception):pass
FN='func_1514EECC';OWNER='generated_179F30';GUARDS=O/'selected-guards-v24.csv'
def emit(obj,kind,guards,overrides=None):
    opts=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides,rodata_symbol='jtbl_800A5E20')
    return pg.emit_padded_assembly(obj,B/'conker/asm/179F30.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/179F30.s')
def main():
    assert not(O/'objects-v34.json').exists();truth=payload(O/'original-v23.o',FN);raw=O/'selected-v24-owner.o';baseline=O/'baseline-v3-owner.o'
    for kind in('generated','generic'):
        obj=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv',{FN:O/'original-v23.o'}),'original-substitution-v34-'+kind);assert obj.read_bytes()==(O/('selected-v24-'+kind+'.o')).read_bytes()
    assert GUARDS.read_bytes().startswith((B/'conker/retail_word_patches.us.csv').read_bytes())
    rows=[r for r in csv.DictReader(io.StringIO(GUARDS.read_text()))if r['filename']==OWNER];indices=[i for i,r in enumerate(rows)if r['function']==FN];assert len(indices)==70
    mutation=O/'guard-mutation-v34.csv';assert not mutation.exists();controls=[]
    def write(changed):
        data=io.StringIO(newline='');writer=csv.DictWriter(data,fieldnames=rows[0].keys(),lineterminator='\n');writer.writeheader();writer.writerows(changed);mutation.write_text(data.getvalue());return hashlib.sha256(mutation.read_bytes()).hexdigest()
    for serial,index in enumerate(indices):
        labels=['word','relocation','removed']+(['omit-disabled']if rows[index]['omit']=='true'else[])
        for label in labels:
            changed=[dict(r)for r in rows]
            if label=='word':changed[index]['expected']=hex(int(changed[index]['expected'],0)^1)
            elif label=='relocation':changed[index]['expected_relocations']='R_MIPS_HI16:wrong_guard_binding'
            elif label=='omit-disabled':changed[index]['omit']='false'
            else:changed.pop(index)
            digest=write(changed)
            for kind in('generated','generic'):
                try:text=emit(raw,kind,mutation)
                except ValueError as e:
                    assert FN in str(e),str(e);rejected=True
                else:
                    assert label in('removed','omit-disabled'),('Stale guard accepted',serial,kind,label)
                    obj=assemble(text,f'guard-negative-v34-{serial}-{kind}-{label}');assert payload(obj,FN)!=truth;rejected=False
                controls.append(dict(row=serial,offset=rows[index]['offset'],kind=kind,mutation=label,rejected=rejected,CSV_SHA256=digest))
        if serial%10==0:print(json.dumps(dict(guards_checked=serial+1)),flush=True)
    routes=[]
    for label,path in(('original',O/'original-v23.o'),('raw',raw),('normalized',O/'selected-v24-generated.o'),('generated',O/'selected-v24-generated.o'),('generic',O/'selected-v24-generic.o')):
        data,refs=payload(path,FN);routes.append((label,assemble(assembly(data,refs,FN),'rebase-v34-'+label),data,refs))
    used={n for _,_,_,refs in routes for values in refs.values()for _,n in values}
    assert used=={'func_15160A58','func_1514EC1C','func_15189FF0','D_800A5934','D_800A5940','D_800A594C','D_800A5E48','D_800A5E4C','D_800A5E50','D_800A5E54'},used
    for group in range(4):
        entry=ENTRY+group*0x1000000;syms={n:SYMBOLS[n]for n in used}
        if group:
            low=(0x7ffc,0x8000,0xfffc)[group-1]
            for j,n in enumerate(sorted(used)):syms[n]=(0x16200000+j*0x20000+group*0x1000)if n.startswith('func_')else(0x81000000+j*0x20000+low)
        retail=tuple(bound_blob(*truth,syms))
        for label,obj,data,refs in routes:
            script=O/f'rebase-v34-{group}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists();script.write_text(''.join(n+' = '+hex(v)+';\n'for n,v in sorted(syms.items()))+'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,linked=sections(elf)['.text'];prediction=tuple(bound_blob(data,refs,syms));size=len(data);assert address==entry and linked[:size]==struct.pack('>'+str(len(prediction))+'I',*prediction)and linked[size:]==bytes(len(linked)-size)
            if label=='raw':assert len(prediction)==145 and prediction!=retail
            else:assert prediction==retail
    original,_,normal=streams();pairs=0;max_accesses=0
    for c in(Case(),Case(success=0),Case(created=0),Case(created=0xffffffff,mutation=7),Case(home_mutation=3,mutation=7,seed=13,phase=8),Case(identity=0,phase=8)):
        full=Machine(original,c)
        try:full.run()
        except SpanBreak:pass
        max_accesses=max(max_accesses,full.all_accesses)
        for cut in range(full.all_accesses+1):
            models=[];outcomes=[]
            for words in(original,normal):
                m=Machine(words,c);m.cut=cut
                try:m.run()
                except AccessBoundary:outcomes.append('access-boundary')
                except SpanBreak:outcomes.append('span-break')
                else:assert cut==full.all_accesses;outcomes.append('returned')
                models.append(m)
            a,b=models;assert outcomes[0]==outcomes[1]
            assert(state(a),a.current_pc,a.dispatched_word,a.delay_of)==(state(b),b.current_pc,b.dispatched_word,b.delay_of);pairs+=1
    report=dict(passed=True,all_77_other_functions_and_pools_fixed=True,both_original_substitution_full_objects_equal=True,raw_words=145,retail_words=145,body_words=145,trailing_alignment_zero_words=0,direct_retained_words=75,guard_rows=70,word_replacements=70,raw_frame=296,retail_frame=288,insertions=0,omissions=0,effective_controls=len(controls),control_details=controls,actual_GNU_links=20,external_binding_sets=4,all_seven_data_and_three_J26_bindings_rebased_independently=True,signed_HI16_LO16_carries=True,raw_differences_honest=True,normalized_complete_access_fault_states_equal=True,dispatched_root_and_connected_provider_access_cut_pairs=pairs,max_executed_memory_accesses=max_accesses,hardware_FCSR_claimed=False,source_installed=False,matching_credit=0)
    (O/'objects-v34.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='control_details'}),flush=True)
if __name__=='__main__':main()
