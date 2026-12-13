"""Both complete owner padders, retail substitution and independent GNU links."""
from tools.experiments.game_path_coordinate_transform_15022ba4_match import *
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.tests.game_owner_pool import sections
from tools import pad_generated_object as pg,pad_c_object as pc
import io
RAW=O/'candidate-final-v23-owner.o';AUX=O/'candidate-final-v23-unrolled-owner.o';BASE=O/'baseline-v3-owner.o';BASE_AUX=O/'baseline-v3-unrolled-owner.o';ORIGINAL=O/'original-reference-v29.o';GUARDS=O/'selected-guards-v29.csv';ASM=B/'conker/asm/49D30.s'
def assemble(text,label):
    source=O/(label+'.s');obj=O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    cmd=list(json.loads((O/'baseline-v3-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);cmd[cmd.index('-o')+1]=relative(obj);cmd[-1]=relative(source)
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);source.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr)
    return obj
def emit(obj,guards,generic=True,overrides=None):
    selected={HELPER:AUX if obj==RAW else BASE_AUX,'func_15020878':AUX if obj==RAW else BASE_AUX,**(overrides or{})}
    if obj==RAW:assert sections(obj)['.rodata'][1]==bytes.fromhex('3c23d70a'*4+'c61c3c00'+'3c23d70a'*3+'c61c3c00c61c40003c23d70a43360b61c7c34f80'+'00'*12)
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=selected)
    return pg.emit_padded_assembly(obj,ASM,filename=OWNER,word_patches_path=guards,function_objects=selected)
NEGATIVE_RECIPES=[]
OWNER_PREFIX=None
OWNER_COLUMNS=None
POSITIVE_ADDITIONS=None
def owner_scope():
    global OWNER_PREFIX,OWNER_COLUMNS,POSITIVE_ADDITIONS
    if OWNER_PREFIX is not None:return
    original=(B/'conker/retail_word_patches.us.csv').read_text().splitlines();OWNER_COLUMNS=next(csv.reader(original));prior=[r for r in csv.DictReader(original)if r['filename']==OWNER];assert len(prior)==2111
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=OWNER_COLUMNS,lineterminator='\n');writer.writeheader();writer.writerows(prior);OWNER_PREFIX=stream.getvalue().encode()
    POSITIVE_ADDITIONS=list(csv.DictReader((O/'guard-additions-v29.csv').read_text().splitlines(),fieldnames=OWNER_COLUMNS));stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=OWNER_COLUMNS,lineterminator='\n').writerows(POSITIVE_ADDITIONS)
    p=O/'negative-owner-positive-v31.csv';p.write_bytes(OWNER_PREFIX+stream.getvalue().encode())
    for loader in(pg.load_word_patches,pc.load_word_patches):
        complete,scoped=loader(GUARDS,OWNER),loader(p,OWNER);assert len(complete)==2498 and complete==scoped
    (O/'owner-manifest-equivalence-v31.json').write_text(json.dumps(dict(passed=True,complete_manifest_SHA256=sha(GUARDS),owner_scoped_manifest_SHA256=sha(p),applicable_records=2498,both_real_parser_maps_literal_equal=True,all_positive_emissions_use_full_manifest=True,negative_expected_and_binding_checks=776),indent=2)+'\n')
def csv_variant(rows,label):
    owner_scope();p=O/'negative-working-v31.csv';stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=OWNER_COLUMNS,lineterminator='\n').writerows(rows);p.write_bytes(OWNER_PREFIX+stream.getvalue().encode())
    mutations=[dict(index=i,fields={k:v for k,v in row.items()if v!=POSITIVE_ADDITIONS[i][k]})for i,row in enumerate(rows)if row!=POSITIVE_ADDITIONS[i]];NEGATIVE_RECIPES.append(dict(label=label,SHA256=sha(p),mutations=mutations));return p
def main():
    dest=O/'objects-v31.json';assert not dest.exists()and json.loads((O/'normalization-v29.json').read_bytes())['passed']
    truth,trefs=payload(ORIGINAL,FN);raw,rrefs=payload(RAW,FN);assert len(truth)==1728 and len(raw)==1672
    assert len(parse_object(BASE)[1])==len(parse_object(RAW)[1])==57
    assert same_functions(RAW,BASE,(FN,))==56 and same_functions(AUX,BASE_AUX,(FN,))==56
    derived=assemble(assembly(truth,trefs,FN),'derived-target-v31');assert payload(derived,FN)==(truth,trefs)
    gold=B/('conker/build/'+SOURCE+'.o');outputs={}
    for label,generic in(('generic',True),('generated',False)):
        before=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic),'baseline-v31-'+label)
        selected=assemble(emit(RAW,GUARDS,generic),'selected-v31-'+label)
        reference=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic,{FN:ORIGINAL}),'reference-v31-'+label)
        assert before.read_bytes()==gold.read_bytes(),(label,'baseline')
        assert selected.read_bytes()==reference.read_bytes(),(label,'independent owner substitution')
        assert payload(selected,FN)==(truth,trefs)and normalized_pools(selected)==normalized_pools(gold)
        assert same_functions(selected,gold,(FN,))==56 and payload(selected,HELPER)==payload(gold,HELPER) and payload(selected,'func_15020878')==payload(gold,'func_15020878')
        assert struct.pack('>432I',*bound_blob(*payload(selected,FN),SYMBOLS))==(O/'original-target.bin').read_bytes()
        outputs[label]=dict(SHA256=sha(selected),whole_owner_equals_original_substitution=True,neighbors=56)
    assert(O/'selected-v31-generic.o').read_bytes()==(O/'selected-v31-generated.o').read_bytes()
    keys=sorted({n for vs in trefs.values()for _,n in vs});links=0
    for j,low in enumerate((0,0x7F80,0x8000,0xFF80)):
        anchors={n:(0x15200000 if n.startswith('func_')or n in('cosf','sinf')else 0x80400000)+i*0x10000+low for i,n in enumerate(keys)};linked={}
        # Retain every real offset within the shared live-global bank.
        for name in anchors:
            if name.startswith('D_800C'):anchors[name]=0x80A00000+low+int(name[2:],16)-0x800C3500
        if 'D_80096A18'in anchors:anchors['D_80096A18']=0x80D00000+low
        for label,obj in(('original',ORIGINAL),('derived',derived),('generic',O/'selected-v31-generic.o'),('generated',O/'selected-v31-generated.o')):
            txt,fns,refs=parse_object(obj);code,missing=emit_function(txt,fns[FN],refs,FN,anchors);assert not missing
            ob=assemble(code,'rebase-v31-%d-%s'%(j,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf');ld.write_text('SECTIONS { . = 0x15022BA4; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\n'+'\n'.join('%s = 0x%X;'%(n,v)for n,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);assert q.returncode==0,q.stderr
            linked[label]=sections(elf)['.text'][1][:1728];assert linked[label]==struct.pack('>432I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert len(set(linked.values()))==1
    columns=next(csv.reader((B/'conker/retail_word_patches.us.csv').read_text().splitlines()));additions=list(csv.DictReader((O/'guard-additions-v29.csv').read_text().splitlines(),fieldnames=columns));assert len(additions)==387
    rejects=0
    for i in range(len(additions)):
        if i%100==0:print('STALE GUARDS',i,flush=True)
        rows=[dict(r)for r in additions];rows[i]['expected']='0x%08X'%(int(rows[i]['expected'],0)^1);bad=csv_variant(rows,'bad-expected-v31-%03d'%i)
        for generic in(True,False):
            try:emit(RAW,bad,generic)
            except ValueError as error:assert'expected'in str(error).lower()or'mismatch'in str(error).lower();rejects+=1
            else:raise AssertionError(('stale guard',i,generic))
    relocation_i=next(i for i,r in enumerate(additions)if r['expected_relocations'] not in ('','-'));rows=[dict(r)for r in additions];rows[relocation_i]['expected_relocations']='R_MIPS_LO16:D_800C363A';bad=csv_variant(rows,'bad-binding-v31')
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
                wrong=assemble(emit(RAW,bad,generic),'bad-insertion-%s-%03d-%s'%(mutation,idx,generic))
                assert payload(wrong,FN)!=(truth,trefs);insertion_controls+=1
    assert insertion_controls==56
    # One extra scheduling word must exceed the original slot, in both padders.
    rows=[dict(r)for r in additions];extra=next(i for i,r in enumerate(rows)if not r['insert_after']);rows[extra]['insert_after']='0x00000000';rows[extra]['insert_after_relocations']='-';bad=csv_variant(rows,'bad-slot-overflow')
    overflow_rejects=0
    for generic in(True,False):
        try:emit(RAW,bad,generic)
        except ValueError:overflow_rejects+=1
        else:raise AssertionError('Extra insertion exceeded slot but was accepted')
    controls=0
    rows=[dict(r)for r in additions];rows[0]['replacement']='0x%08X'%(int(rows[0]['replacement'],0)^1);bad=csv_variant(rows,'bad-replacement-v31');wrong=assemble(emit(RAW,bad),'bad-replacement-v31');assert payload(wrong,FN)!=(truth,trefs);controls+=1
    for generic in(True,False):
        try:emit(BASE,GUARDS,generic)
        except ValueError:controls+=1
        else:raise AssertionError('selected guards accepted stub')
    (O/'negative-csv-recipes-v31.json').write_text(json.dumps(dict(passed=True,positive_guards_SHA256=sha(GUARDS),prior_guards_SHA256=sha(B/'conker/retail_word_patches.us.csv'),recipes=NEGATIVE_RECIPES),indent=2)+'\n')
    (O/'negative-working-v31.csv').write_bytes((O/'negative-owner-positive-v31.csv').read_bytes())
    row=dict(passed=True,raw_words=418,retail_words=432,frame=184,whole_owner_functions=57,unchanged_neighbors=56,prior_owner_guards=2111,new_guards=387,insertions=14,omissions=0,retirements=0,slot_growth=0,padded_pools_fixed=True,original_raw_pool_entirely_fixed_no_new_data=True,root_from_main_existing_FFE8_and_20878_auxiliary_payloads_fixed=True,both_padders_and_independent_whole_owner_reference_equal=True,external_bindings=len(keys),relocation_records=sum(map(len,trefs.values())),GNU_rebased_links=links,true_table_offsets_and_shared_HI_carry_preserved=True,stale_expected_and_binding_rejections=rejects,effective_replacement_and_stub_controls=controls,effective_insertion_controls=insertion_controls,extra_insertion_slot_overflow_rejections=overflow_rejects,outputs=outputs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
