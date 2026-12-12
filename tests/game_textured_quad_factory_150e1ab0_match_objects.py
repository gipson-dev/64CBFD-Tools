"""Both complete owner padders, independent reference and real rebased links."""
from tools.tests.game_textured_quad_factory_150e1ab0_match_normalization import *
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.experiments.game_actor_classifier_candidates import sections

from tools import pad_generated_object as pg,pad_c_object as pc
def assemble(text,label):
    source=O/(label+'.s');obj=O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    command=list(json.loads((O/'baseline-v2-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);command[command.index('-o')+1]=relative(obj);command[-1]=relative(source)
    q=subprocess.run(command,cwd=C,capture_output=True,text=True);source.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stdout+q.stderr
    return obj

RAWMAIN=O/'candidate-v16-owner.o';BASEMAIN=O/'baseline-v2-owner.o';RAW=O/'joined-selected-v21.o';BASE=O/'joined-baseline-v21.o';ORIGINAL=O/'original-v12.o'
GUARDS=O/'selected-guards-v12.csv'

def wrapper_raw(label):
    cc=json.loads((O/(label+'-commands.json')).read_bytes())['executed_raw_stages'][1];return C/cc[cc.index('-o')+1]

def join_raw(main,wrapper,label):
    obj=O/(label+'.o');log=O/(label+'.log');assert not obj.exists()
    q=subprocess.run(['mips-linux-gnu-ld','-r','-o',str(obj),str(main),str(wrapper)],capture_output=True,text=True);log.write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    a,b,j=map(parse_object,(main,wrapper,obj));assert not set(a[1])&set(b[1])and set(j[1])==set(a[1])|set(b[1])and len(j[1])==8
    for source,functions in((main,a[1]),(wrapper,b[1])):
        for name in functions:assert payload(obj,name)==payload(source,name),name
    assert normalized_pools(main)==normalized_pools(wrapper)==normalized_pools(obj)
    return obj

def emit(obj,guards,generic=False,overrides=None):
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=overrides or{})
    return pg.emit_padded_assembly(obj,B/'conker/asm/10EF60.s',filename=OWNER,word_patches_path=guards,function_objects=overrides or{})

def csv_variant(rows,label):
    p=O/(label+'.csv');assert not p.exists()
    original=(B/'conker/retail_word_patches.us.csv').read_bytes()
    columns=next(csv.reader(io.StringIO(original.decode())));buffer=io.StringIO(newline='')
    prior=[r for r in csv.DictReader(io.StringIO(original.decode()))if r['filename']==OWNER]
    assert len(prior)==1
    writer=csv.DictWriter(buffer,fieldnames=columns,lineterminator='\n');writer.writeheader();writer.writerows(prior);writer.writerows(rows)
    p.write_bytes(buffer.getvalue().encode());return p

def main():
    dest=O/'objects-v21.json';assert not dest.exists()
    for n in ('normalization-v12','owner-sdk-v17','guest-v18'):
        assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    assert join_raw(BASEMAIN,wrapper_raw('baseline-v2'),'joined-baseline-v21')==BASE
    assert join_raw(RAWMAIN,wrapper_raw('candidate-v16'),'joined-selected-v21')==RAW
    raw,refs=payload(RAW,FN);normal,nrefs,_=derive(raw,refs);truth,trefs=payload(ORIGINAL,FN)
    assert (normal,nrefs)==(truth,trefs)
    assert same_functions(BASE,RAW,(FN,))==7 and normalized_pools(BASE)==normalized_pools(RAW)
    normalized=assemble(assembly(normal,nrefs,FN),'derived-target-v21')
    assert payload(normalized,FN)==(truth,trefs)
    gold=B/('conker/build/'+SOURCE+'.o');outputs={}
    for label,generic in (('generated',False),('generic',True)):
        before=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic),'baseline-v21-'+label)
        selected=assemble(emit(RAW,GUARDS,generic),'selected-v21-'+label)
        reference=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic,{FN:ORIGINAL}),'reference-v21-'+label)
        assert before.read_bytes()==gold.read_bytes()
        assert selected.read_bytes()==reference.read_bytes() and payload(selected,FN)==(truth,trefs)
        assert same_functions(selected,gold,(FN,))==7 and normalized_pools(selected)==normalized_pools(gold)
        outputs[label]=dict(SHA256=sha(selected),whole_owner_equals_independent_original_substitution=True)
    assert (O/'selected-v21-generated.o').read_bytes()==(O/'selected-v21-generic.o').read_bytes()
    actual=assemble(pc.emit_padded_assembly(RAWMAIN,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS,function_objects={n:wrapper_raw('candidate-v16')for n in('func_150E2DB4','func_150E2EA4')}),'actual-production-shape-v21')
    assert actual.read_bytes()==(O/'selected-v21-generated.o').read_bytes()
    keys={name for values in trefs.values()for _,name in values}
    assert keys=={'D_8008CA4C','func_15167A68','func_150484A0','func_1516979C'},keys
    links=0
    for n,entry in enumerate((0x15008000,0x1f00fff0,0x10018010,0x15007ff0)):
        anchors={name:0x10010000+n*0x01000000+i*0x7ff8+(0,0x10,0x8000,0x8010)[n] for i,name in enumerate(sorted(keys))}
        results={}
        for label,obj in (('original',ORIGINAL),('derived',normalized),('generated',O/'selected-v21-generated.o'),('generic',O/'selected-v21-generic.o')):
            txt,functions,relocations=pg.parse_object(obj)
            code,missing=emit_function(txt,functions[FN],relocations,FN,anchors);assert not missing
            ob=assemble(code,'rebase-v21-%d-%s'%(n,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf')
            ld.write_text('SECTIONS{. = 0x%X; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) }}\n'%entry+'\n'.join('%s = 0x%X;'%(k,v)for k,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True)
            assert q.returncode==0,q.stderr
            results[label]=sections(elf)['.text'][1][:612]
            assert results[label]==struct.pack('>153I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert len(set(results.values()))==1
    columns=next(csv.reader((B/'conker/retail_word_patches.us.csv').read_text().splitlines()))
    additions=list(csv.DictReader((O/'guard-additions-v12.csv').read_text().splitlines(),fieldnames=columns))
    assert len(additions)==10
    # Both full production manifests were used above. Prove the scoped control
    # context has exactly the same complete owner before mutating its rows.
    scoped=csv_variant(additions,'scoped-owner-positive-v21')
    for label,generic in (('generated',False),('generic',True)):
        good=assemble(emit(RAW,scoped,generic),'scoped-owner-positive-v21-'+label)
        assert good.read_bytes()==(O/'selected-v21-generated.o').read_bytes()
    stale_word=[]
    # Each expected compiler word has an independent effective reject in both
    # padders; rejection cannot be inferred only from the final ROM comparison.
    for index in range(len(additions)):
        rows=[dict(r)for r in additions];rows[index]['expected']='0x%08X'%(int(rows[index]['expected'],0)^1)
        bad=csv_variant(rows,'bad-guard-word-v21-%02d'%index)
        for generic in (False,True):
            try:emit(RAW,bad,generic)
            except ValueError as e:
                assert 'expected'in str(e).lower()or'mismatch'in str(e).lower(),str(e)
            else:raise AssertionError(('stale expected word accepted',index,generic))
        stale_word.append(index)
    at=0;assert additions[at]['expected_relocations']=='-'
    rows=[dict(r)for r in additions];rows[at]['expected_relocations']='R_MIPS_LO16:D_8008CA4C'
    bad=csv_variant(rows,'bad-guard-binding-v21')
    for generic in (False,True):
        try:emit(RAW,bad,generic)
        except ValueError as e:assert 'relocation'in str(e).lower(),str(e)
        else:raise AssertionError('stale relocation guard accepted')
    wrong_replacement=[dict(r)for r in additions];wrong_replacement[0]['replacement']='0x%08X'%(int(wrong_replacement[0]['replacement'],0)^1)
    bad=csv_variant(wrong_replacement,'bad-replacement-v21')
    wrong=assemble(emit(RAW,bad),'wrong-replacement-v21')
    assert payload(wrong,FN)!=(truth,trefs)
    # A current placeholder remains a placeholder and is rejected by the full
    # function gate even when a padder itself has no matching compiled offsets.
    placeholder_rejected=0
    for label,generic in (('generated',False),('generic',True)):
        try:code=emit(BASE,GUARDS,generic)
        except ValueError:placeholder_rejected+=1
        else:
            obj=assemble(code,'wrong-placeholder-v21-'+label)
            assert payload(obj,FN)!=(truth,trefs);placeholder_rejected+=1
    row=dict(passed=True,body_words=153,alignment_words=0,frame=72,direct_words=143,guards_added=10,
             insertions=0,omissions=0,whole_owner_functions=8,other7_padded_and5_raw_functions_relocations_and_pools_fixed=True,
             both_padders_equal_complete_independent_original_substitution=True,actual_production_main_and_wrapper_override_shape_equal=True,relocatable_join_preserves_all8_function_bodies_and_named_bindings=True,shared_generated_padder_requires_all_primary_functions_and_was_not_changed=True,owner_scoped_control_context_independently_equal_to_full_global_manifest=True,GNU_rebased_links=links,
             all_three_helper_JAL_bindings_and_one_global_checked=True,global_HI_LO_positive_and_negative_signed_carry_bindings_checked=True,
             effective_stale_word_guard_rejects=len(stale_word)*2,effective_stale_binding_rejects=2,
             effective_replacement_and_placeholder_controls=1+placeholder_rejected,
             outputs=outputs,source_SHA256=sha(O/'candidate-v16.c'),raw_SHA256=sha(RAW),
             native_and_full_image_gates_still_pending=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
