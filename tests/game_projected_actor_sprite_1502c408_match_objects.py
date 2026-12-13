"""Both complete owner padders, retail substitution and independent GNU links."""
from tools.experiments.game_projected_actor_sprite_1502c408_match import *
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.tests.game_owner_pool import sections
from tools import pad_generated_object as pg,pad_c_object as pc
import io,re
RAW=O/'candidate-v5-owner.o';BASE=O/'baseline-v4-owner.o';STALE=BASE;ORIGINAL=O/'original-reference-v16.o';GUARDS=O/'selected-guards-v16.csv';ASM=B/'conker/asm/58F80.s'
JUMP_ALIASES=set(re.findall(r"jlabel (\.L[A-Za-z0-9_]+)",ASM.read_text()))

def assemble(text,label):
    source=O/(label+'.s');obj=O/(label+'.o')
    if source.exists() or obj.exists():
        assert source.exists() and obj.exists() and source.read_text()==text and source.with_suffix('.log').read_text()==''
        return obj
    source.write_text(text)
    cmd=list(json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);cmd[cmd.index('-o')+1]=relative(obj);cmd[-1]=relative(source)
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);source.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr)
    return obj
def emit(obj,guards,generic=True,overrides=None):
    selected=dict(overrides or{})
    if obj==RAW:assert normalized_pools(obj)==normalized_pools(BASE)
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=selected,rodata_symbol='jtbl_80096DF8_game')
    return pg.emit_padded_assembly(obj,ASM,filename=OWNER,word_patches_path=guards,function_objects=selected,rodata_symbol='jtbl_80096DF8_game')
def equivalent(a,b):
    aa,bb=sections(a),sections(b)
    assert set(aa)==set(bb)
    for n in aa:
        if n not in ('.symtab','.strtab','.rel.text'):assert aa[n][1]==bb[n][1],n
    ta,fa,ra=parse_object(a);tb,fb,rb=parse_object(b);assert (ta,fa,ra)==(tb,fb,rb)
    rows=lambda p:{n:row[1:]for _,n,row,_ in symbol_rows(p.read_bytes())if n and n not in JUMP_ALIASES}
    assert rows(a)==rows(b)
    return True

NEGATIVE_RECIPES=[]
OWNER_PREFIX=None
OWNER_COLUMNS=None
POSITIVE_ADDITIONS=None
def owner_scope():
    global OWNER_PREFIX,OWNER_COLUMNS,POSITIVE_ADDITIONS
    if OWNER_PREFIX is not None:return
    original=(B/'conker/retail_word_patches.us.csv').read_text().splitlines();OWNER_COLUMNS=next(csv.reader(original));prior=[r for r in csv.DictReader(original)if r['filename']==OWNER];assert len(prior)==2001
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=OWNER_COLUMNS,lineterminator='\n');writer.writeheader();writer.writerows(prior);OWNER_PREFIX=stream.getvalue().encode()
    POSITIVE_ADDITIONS=list(csv.DictReader((O/'guard-additions-v16.csv').read_text().splitlines(),fieldnames=OWNER_COLUMNS));stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=OWNER_COLUMNS,lineterminator='\n').writerows(POSITIVE_ADDITIONS)
    p=O/'negative-owner-positive-v17.csv';p.write_bytes(OWNER_PREFIX+stream.getvalue().encode())
    for loader in(pg.load_word_patches,pc.load_word_patches):
        complete,scoped=loader(GUARDS,OWNER),loader(p,OWNER);assert len(complete)==2080 and complete==scoped
    (O/'owner-manifest-equivalence-v17.json').write_text(json.dumps(dict(passed=True,complete_manifest_SHA256=sha(GUARDS),owner_scoped_manifest_SHA256=sha(p),applicable_records=2080,both_real_parser_maps_literal_equal=True,all_positive_emissions_use_full_manifest=True,negative_expected_and_binding_checks=160),indent=2)+'\n')
def csv_variant(rows,label):
    owner_scope();p=O/'negative-working-v17.csv';stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=OWNER_COLUMNS,lineterminator='\n').writerows(rows);p.write_bytes(OWNER_PREFIX+stream.getvalue().encode())
    mutations=[dict(index=i,fields={k:v for k,v in row.items()if v!=POSITIVE_ADDITIONS[i][k]})for i,row in enumerate(rows)if row!=POSITIVE_ADDITIONS[i]];NEGATIVE_RECIPES.append(dict(label=label,SHA256=sha(p),mutations=mutations));return p
def main():
    dest=O/'objects-v17.json';assert not dest.exists()and json.loads((O/'normalization-v16.json').read_bytes())['passed']
    truth,trefs=payload(ORIGINAL,FN);raw,rrefs=payload(RAW,FN);assert len(truth)==512 and len(raw)==472
    assert len(parse_object(BASE)[1])==len(parse_object(RAW)[1])==38
    assert same_functions(RAW,BASE,(FN,))==37
    derived=assemble(assembly(truth,trefs,FN),'derived-target-v17');assert payload(derived,FN)==(truth,trefs)
    gold=B/('conker/build/'+SOURCE+'.o');outputs={}
    for label,generic in(('generic',True),('generated',False)):
        before=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic),'baseline-v17-'+label)
        selected=assemble(emit(RAW,GUARDS,generic),'selected-v17-'+label)
        reference=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic,{FN:ORIGINAL}),'reference-v17-'+label)
        assert equivalent(before,gold),(label,'baseline')
        if not generic:assert before.read_bytes()==gold.read_bytes()
        assert selected.read_bytes()==reference.read_bytes(),(label,'independent owner substitution')
        assert payload(selected,FN)==(truth,trefs)and normalized_pools(selected)==normalized_pools(gold)
        assert same_functions(selected,gold,(FN,))==37 and payload(selected,'func_1502EA98')==payload(gold,'func_1502EA98')
        assert struct.pack('>128I',*bound_blob(*payload(selected,FN),SYMBOLS))==(O/'original-target.bin').read_bytes()
        outputs[label]=dict(SHA256=sha(selected),whole_owner_equals_original_substitution=True,neighbors=37)
    assert equivalent(O/'selected-v17-generic.o',O/'selected-v17-generated.o')
    aliases=lambda p:{n:row[1:]for _,n,row,_ in symbol_rows(p.read_bytes())if n in JUMP_ALIASES}
    alias_rows=aliases(gold);assert alias_rows and aliases(O/'selected-v17-generated.o')==alias_rows
    assert not aliases(O/'selected-v17-generic.o')
    assert set(alias_rows)==JUMP_ALIASES
    keys=sorted({n for vs in trefs.values()for _,n in vs});links=0
    for j,low in enumerate((0,0x7F80,0x8000,0xFF80)):
        anchors={n:(0x15200000 if n.startswith('func_')or n in('cosf','sinf','bzero')else 0x80400000)+i*0x10000+low for i,n in enumerate(keys)};linked={}
        # Preserve the real data-bank offsets, including the table-end alias.
        for name in anchors:
            if name.startswith('D_800'):anchors[name]=0x80A00000+low+int(name[2:],16)-0x800B0000
        for label,obj in(('original',ORIGINAL),('derived',derived),('generic',O/'selected-v17-generic.o'),('generated',O/'selected-v17-generated.o')):
            txt,fns,refs=parse_object(obj);code,missing=emit_function(txt,fns[FN],refs,FN,anchors);assert not missing
            ob=assemble(code,'rebase-v17-%d-%s'%(j,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf');ld.write_text('SECTIONS { . = 0x1502C408; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\n'+'\n'.join('%s = 0x%X;'%(n,v)for n,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);assert q.returncode==0,q.stderr
            linked[label]=sections(elf)['.text'][1][:512];assert linked[label]==struct.pack('>128I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert len(set(linked.values()))==1
    columns=next(csv.reader((B/'conker/retail_word_patches.us.csv').read_text().splitlines()));additions=list(csv.DictReader((O/'guard-additions-v16.csv').read_text().splitlines(),fieldnames=columns));assert len(additions)==79
    rejects=0
    for i in range(len(additions)):
        if i%100==0:print('STALE GUARDS',i,flush=True)
        rows=[dict(r)for r in additions];rows[i]['expected']='0x%08X'%(int(rows[i]['expected'],0)^1);bad=csv_variant(rows,'bad-expected-v17-%03d'%i)
        for generic in(True,False):
            try:emit(RAW,bad,generic)
            except ValueError as error:assert'expected'in str(error).lower()or'mismatch'in str(error).lower();rejects+=1
            else:raise AssertionError(('stale guard',i,generic))
    relocation_i=next(i for i,r in enumerate(additions)if r['expected_relocations'] not in ('','-'));rows=[dict(r)for r in additions];rows[relocation_i]['expected_relocations']='R_MIPS_LO16:D_800C363A';bad=csv_variant(rows,'bad-binding-v17')
    for generic in(True,False):
        try:emit(RAW,bad,generic)
        except ValueError as error:assert'relocation'in str(error).lower();rejects+=1
        else:raise AssertionError('stale binding')
    insertion_controls=0
    for idx,row in enumerate(additions):
        if not row['insert_after']:continue
        for mutation in ('missing','word'):
            rows=[dict(r)for r in additions]
            if mutation=='missing':rows[idx]['insert_after']='';rows[idx]['insert_after_relocations']=''
            else:rows[idx]['insert_after']='0x%08X'%(int(row['insert_after'],0)^1)
            bad=csv_variant(rows,'bad-insertion-%s-%03d'%(mutation,idx))
            for generic in(True,False):
                wrong=assemble(emit(RAW,bad,generic),'bad-insertion-v17-%s-%03d-%s'%(mutation,idx,generic))
                assert payload(wrong,FN)!=(truth,trefs);insertion_controls+=1
    assert insertion_controls==48
    omission_rejects=0;omission_effects=0
    for idx,row in enumerate(additions):
        if row['omit']!='true':continue
        rows=[dict(r)for r in additions];rows[idx]['omit']='false';bad=csv_variant(rows,'bad-missing-omission-%03d'%idx)
        for generic in(True,False):
            try:emit(RAW,bad,generic)
            except ValueError:omission_rejects+=1
            else:raise AssertionError('Removing one required omission must exceed the128-word slot')
    assert omission_rejects==4
    rows=[dict(r)for r in additions];extra=next(i for i,r in enumerate(rows)if r['omit']=='false'and not r['insert_after']);rows[extra]['omit']='true';bad=csv_variant(rows,'bad-extra-omission')
    for generic in(True,False):
        wrong=assemble(emit(RAW,bad,generic),'bad-extra-omission-v17-'+str(generic));assert payload(wrong,FN)!=(truth,trefs);omission_effects+=1
    # One extra scheduling word must exceed the original slot, in both padders.
    rows=[dict(r)for r in additions];extra=next(i for i,r in enumerate(rows)if not r['insert_after']and r['omit']=='false');rows[extra]['insert_after']='0x00000000';rows[extra]['insert_after_relocations']='-';bad=csv_variant(rows,'bad-slot-overflow')
    overflow_rejects=0
    for generic in(True,False):
        try:emit(RAW,bad,generic)
        except ValueError:overflow_rejects+=1
        else:raise AssertionError('Extra insertion exceeded slot but was accepted')
    controls=0
    rows=[dict(r)for r in additions];rows[0]['replacement']='0x%08X'%(int(rows[0]['replacement'],0)^1);bad=csv_variant(rows,'bad-replacement-v17');wrong=assemble(emit(RAW,bad),'bad-replacement-v17');assert payload(wrong,FN)!=(truth,trefs);controls+=1
    for generic in(True,False):
        try:emit(STALE,GUARDS,generic)
        except ValueError:controls+=1
        else:raise AssertionError('selected guards accepted wrong saved-register allocation')
    (O/'negative-csv-recipes-v17.json').write_text(json.dumps(dict(passed=True,positive_guards_SHA256=sha(GUARDS),prior_guards_SHA256=sha(B/'conker/retail_word_patches.us.csv'),recipes=NEGATIVE_RECIPES),indent=2)+'\n')
    (O/'negative-working-v17.csv').write_bytes((O/'negative-owner-positive-v17.csv').read_bytes())
    row=dict(passed=True,raw_words=118,retail_words=128,frame=128,whole_owner_functions=38,unchanged_neighbors=37,prior_owner_guards=2001,new_guards=79,insertions=12,omissions=2,retirements=0,slot_growth=0,net_body_growth_words=10,net_additional_private_spill_memory_accesses=10,pure_independent_register_schedule_not_claimed=True,padded_pools_fixed=True,original_raw_pool_entirely_fixed_no_new_data=True,root_from_single_default_profile_both_ASM_processor_stages_and_EA98_fixed=True,both_padders_and_independent_whole_owner_reference_equal=True,generic_missing_original_jump_data_aliases=len(alias_rows),actual_generated_recipe_retains_every_alias_exactly=True,generic_metadata_difference_explicitly_audited=True,external_bindings=len(keys),relocation_records=sum(map(len,trefs.values())),GNU_rebased_links=links,true_global_data_offsets_preserved=True,stale_expected_and_binding_rejections=rejects,effective_replacement_and_stale_stub_controls=controls,effective_insertion_controls=insertion_controls,missing_omission_overflow_rejections=omission_rejects,effective_extra_omission_controls=omission_effects,extra_insertion_slot_overflow_rejections=overflow_rejects,outputs=outputs,native_and_fitted_literal_qualification_still_pending=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
