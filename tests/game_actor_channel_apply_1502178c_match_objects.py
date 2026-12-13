"""Both complete owner padders, retail substitution and independent GNU links."""
from tools.experiments.game_actor_channel_apply_1502178c_match import *
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.tests.game_owner_pool import sections
from tools import pad_generated_object as pg,pad_c_object as pc
import io
RAW=O/'candidate-final-v28-owner.o';AUX=O/'candidate-final-v28-unrolled-owner.o';BASE=O/'baseline-v3-owner.o';BASE_AUX=O/'baseline-v3-unrolled-owner.o';ORIGINAL=O/'original-reference-v32.o';GUARDS=O/'selected-guards-v32.csv';ASM=B/'conker/asm/49D30.s'
def assemble(text,label):
    source=O/(label+'.s');obj=O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    cmd=list(json.loads((O/'baseline-v3-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);cmd[cmd.index('-o')+1]=relative(obj);cmd[-1]=relative(source)
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);source.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr)
    return obj
def emit(obj,guards,generic=True,overrides=None):
    selected={HELPER:AUX if obj==RAW else BASE_AUX,'func_15020878':AUX if obj==RAW else BASE_AUX,**(overrides or{})}
    if obj==RAW:assert sections(obj)['.rodata'][1]==bytes.fromhex('3c23d70a'*4+'c61c3c00'+'3c23d70a'*3+'c61c3c00c61c40003c23d70a43360b61')
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=selected)
    return pg.emit_padded_assembly(obj,ASM,filename=OWNER,word_patches_path=guards,function_objects=selected)
NEGATIVE_RECIPES=[]
OWNER_PREFIX=None
OWNER_COLUMNS=None
POSITIVE_ADDITIONS=None
def owner_scope():
    global OWNER_PREFIX,OWNER_COLUMNS,POSITIVE_ADDITIONS
    if OWNER_PREFIX is not None:return
    original=(B/'conker/retail_word_patches.us.csv').read_text().splitlines();OWNER_COLUMNS=next(csv.reader(original));prior=[r for r in csv.DictReader(original)if r['filename']==OWNER];assert len(prior)==1717
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=OWNER_COLUMNS,lineterminator='\n');writer.writeheader();writer.writerows(prior);OWNER_PREFIX=stream.getvalue().encode()
    POSITIVE_ADDITIONS=list(csv.DictReader((O/'guard-additions-v32.csv').read_text().splitlines(),fieldnames=OWNER_COLUMNS));stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=OWNER_COLUMNS,lineterminator='\n').writerows(POSITIVE_ADDITIONS)
    p=O/'negative-owner-positive-v33.csv';p.write_bytes(OWNER_PREFIX+stream.getvalue().encode())
    for loader in(pg.load_word_patches,pc.load_word_patches):
        complete,scoped=loader(GUARDS,OWNER),loader(p,OWNER);assert len(complete)==1981 and complete==scoped
    (O/'owner-manifest-equivalence-v33.json').write_text(json.dumps(dict(passed=True,complete_manifest_SHA256=sha(GUARDS),owner_scoped_manifest_SHA256=sha(p),applicable_records=1981,both_real_parser_maps_literal_equal=True,all_positive_emissions_use_full_manifest=True,negative_expected_and_binding_checks=530),indent=2)+'\n')
def csv_variant(rows,label):
    owner_scope();p=O/'negative-working-v33.csv';stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=OWNER_COLUMNS,lineterminator='\n').writerows(rows);p.write_bytes(OWNER_PREFIX+stream.getvalue().encode())
    mutations=[dict(index=i,fields={k:v for k,v in row.items()if v!=POSITIVE_ADDITIONS[i][k]})for i,row in enumerate(rows)if row!=POSITIVE_ADDITIONS[i]];NEGATIVE_RECIPES.append(dict(label=label,SHA256=sha(p),mutations=mutations));return p
def main():
    dest=O/'objects-v33.json';assert not dest.exists()and json.loads((O/'normalization-v32.json').read_bytes())['passed']
    truth,trefs=payload(ORIGINAL,FN);raw,rrefs=payload(RAW,FN);assert len(truth)==len(raw)==1580
    assert len(parse_object(BASE)[1])==len(parse_object(RAW)[1])==57
    assert same_functions(RAW,BASE,(FN,))==56 and same_functions(AUX,BASE_AUX,(FN,))==56
    derived=assemble(assembly(truth,trefs,FN),'derived-target-v33');assert payload(derived,FN)==(truth,trefs)
    gold=B/('conker/build/'+SOURCE+'.o');outputs={}
    for label,generic in(('generic',True),('generated',False)):
        before=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic),'baseline-v33-'+label)
        selected=assemble(emit(RAW,GUARDS,generic),'selected-v33-'+label)
        reference=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic,{FN:ORIGINAL}),'reference-v33-'+label)
        assert before.read_bytes()==gold.read_bytes(),(label,'baseline')
        assert selected.read_bytes()==reference.read_bytes(),(label,'independent owner substitution')
        assert payload(selected,FN)==(truth,trefs)and normalized_pools(selected)==normalized_pools(gold)
        assert same_functions(selected,gold,(FN,))==56 and payload(selected,HELPER)==payload(gold,HELPER) and payload(selected,'func_15020878')==payload(gold,'func_15020878')
        assert struct.pack('>395I',*bound_blob(*payload(selected,FN),SYMBOLS))==(O/'original-target.bin').read_bytes()
        outputs[label]=dict(SHA256=sha(selected),whole_owner_equals_original_substitution=True,neighbors=56)
    assert(O/'selected-v33-generic.o').read_bytes()==(O/'selected-v33-generated.o').read_bytes()
    keys=sorted({n for vs in trefs.values()for _,n in vs});links=0
    for j,low in enumerate((0,0x7F80,0x8000,0xFF80)):
        anchors={n:(0x15200000 if n.startswith('func_')else 0x80400000)+i*0x10000+low for i,n in enumerate(keys)};linked={}
        # Preserve the actual busy/count overlap and the immutable four-word
        # literal bank. Other globals/functions move independently; the synthetic
        # integer used by unsigned conversion and heading bias never moves.
        packet=0x80A00000+low
        for name,offset in {'D_800C3638':0,'D_800C363A':2}.items():
            if name in anchors:anchors[name]=packet+offset
        literals=0x80D00000+low
        for i,name in enumerate(('D_80096A00','D_80096A04','D_80096A08','D_80096A0C')):
            if name in anchors:anchors[name]=literals+4*i
        if 'D_7FFFC000'in anchors:anchors['D_7FFFC000']=0x7FFFC000
        assert len({(anchors[n]+0x8000)>>16 for n in ('D_80096A00','D_80096A04','D_80096A08','D_80096A0C')})==1
        for label,obj in(('original',ORIGINAL),('derived',derived),('generic',O/'selected-v33-generic.o'),('generated',O/'selected-v33-generated.o')):
            txt,fns,refs=parse_object(obj);code,missing=emit_function(txt,fns[FN],refs,FN,anchors);assert not missing
            ob=assemble(code,'rebase-v33-%d-%s'%(j,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf');ld.write_text('SECTIONS { . = 0x1502178C; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\n'+'\n'.join('%s = 0x%X;'%(n,v)for n,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);assert q.returncode==0,q.stderr
            linked[label]=sections(elf)['.text'][1][:1580];assert linked[label]==struct.pack('>395I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert len(set(linked.values()))==1
    columns=next(csv.reader((B/'conker/retail_word_patches.us.csv').read_text().splitlines()));additions=list(csv.DictReader((O/'guard-additions-v32.csv').read_text().splitlines(),fieldnames=columns));assert len(additions)==264
    rejects=0
    for i in range(len(additions)):
        rows=[dict(r)for r in additions];rows[i]['expected']='0x%08X'%(int(rows[i]['expected'],0)^1);bad=csv_variant(rows,'bad-expected-v33-%03d'%i)
        for generic in(True,False):
            try:emit(RAW,bad,generic)
            except ValueError as error:assert'expected'in str(error).lower()or'mismatch'in str(error).lower();rejects+=1
            else:raise AssertionError(('stale guard',i,generic))
    relocation_i=next(i for i,r in enumerate(additions)if'.rodata'in r['expected_relocations']);rows=[dict(r)for r in additions];rows[relocation_i]['expected_relocations']='R_MIPS_LO16:D_800969E0';bad=csv_variant(rows,'bad-binding-v33')
    for generic in(True,False):
        try:emit(RAW,bad,generic)
        except ValueError as error:assert'relocation'in str(error).lower();rejects+=1
        else:raise AssertionError('stale binding')
    controls=0
    rows=[dict(r)for r in additions];rows[0]['replacement']='0x%08X'%(int(rows[0]['replacement'],0)^1);bad=csv_variant(rows,'bad-replacement-v33');wrong=assemble(emit(RAW,bad),'bad-replacement-v33');assert payload(wrong,FN)!=(truth,trefs);controls+=1
    for generic in(True,False):
        try:emit(BASE,GUARDS,generic)
        except ValueError:controls+=1
        else:raise AssertionError('selected guards accepted stub')
    (O/'negative-csv-recipes-v33.json').write_text(json.dumps(dict(passed=True,positive_guards_SHA256=sha(GUARDS),prior_guards_SHA256=sha(B/'conker/retail_word_patches.us.csv'),recipes=NEGATIVE_RECIPES),indent=2)+'\n')
    (O/'negative-working-v33.csv').write_bytes((O/'negative-owner-positive-v33.csv').read_bytes())
    row=dict(passed=True,raw_words=395,retail_words=395,frame=232,whole_owner_functions=57,unchanged_neighbors=56,prior_owner_guards=1717,new_guards=264,insertions=0,omissions=0,retirements=0,slot_growth=0,padded_pools_fixed=True,new_raw_literal_payload_exact_and_not_appended_to_image=True,root_from_main_existing_FFE8_and_20878_auxiliary_payloads_fixed=True,both_padders_and_independent_whole_owner_reference_equal=True,external_bindings=len(keys),relocation_records=sum(map(len,trefs.values())),GNU_rebased_links=links,true_count_and_literal_bank_offsets_and_shared_HI_carry_preserved=True,stale_expected_and_binding_rejections=rejects,effective_replacement_and_stub_controls=controls,outputs=outputs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
