"""Both complete owner padders, independent reference and real rebased links."""
from tools.tests.game_linked_trail_sprite_151bc104_match_normalization import *
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.experiments.game_actor_classifier_candidates import sections

from tools import pad_generated_object as pg,pad_c_object as pc
def assemble(text,label):
    source=O/(label+'.s');obj=O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    command=list(json.loads((O/'baseline-v2-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);command[command.index('-o')+1]=relative(obj);command[-1]=relative(source)
    q=subprocess.run(command,cwd=C,capture_output=True,text=True);source.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stdout+q.stderr
    return obj

RAW=O/'candidate-v32-owner.o';BASE=O/'baseline-v2-owner.o';ORIGINAL=O/'original-v33.o'
GUARDS=O/'selected-guards-v33.csv'

def emit(obj,guards,generic=False,overrides=None):
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,
                   word_patches_path=guards,function_objects=overrides or{})
    return pg.emit_padded_assembly(obj,B/'conker/asm/1E73B0.s',filename=OWNER,
                   word_patches_path=guards,function_objects=overrides or{})

def csv_variant(rows,label):
    p=O/(label+'.csv');assert not p.exists()
    original=(B/'conker/retail_word_patches.us.csv').read_bytes()
    columns=next(csv.reader(io.StringIO(original.decode())));buffer=io.StringIO(newline='')
    prior=[r for r in csv.DictReader(io.StringIO(original.decode()))if r['filename']==OWNER]
    assert len(prior)==352
    writer=csv.DictWriter(buffer,fieldnames=columns,lineterminator='\n');writer.writeheader();writer.writerows(prior);writer.writerows(rows)
    p.write_bytes(buffer.getvalue().encode());return p

def main():
    dest=O/'objects-v36.json';assert not dest.exists()
    for n in ('normalization-v33','owner-sdk-v34','guest-v35'):
        assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    raw,refs=payload(RAW,FN);normal,nrefs,_=derive(raw,refs);truth,trefs=payload(ORIGINAL,FN)
    assert (normal,nrefs)==(truth,trefs)
    assert same_functions(BASE,RAW,(FN,))==56 and normalized_pools(BASE)==normalized_pools(RAW)
    normalized=assemble(assembly(normal,nrefs,FN),'derived-target-v36')
    assert payload(normalized,FN)==(truth,trefs)
    gold=B/('conker/build/'+SOURCE+'.o');outputs={}
    for label,generic in (('generated',False),('generic',True)):
        before=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic),'baseline-v36-'+label)
        selected=assemble(emit(RAW,GUARDS,generic),'selected-v36-'+label)
        reference=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic,{FN:ORIGINAL}),'reference-v36-'+label)
        assert before.read_bytes()==gold.read_bytes()
        assert selected.read_bytes()==reference.read_bytes() and payload(selected,FN)==(truth,trefs)
        assert same_functions(selected,gold,(FN,))==56 and normalized_pools(selected)==normalized_pools(gold)
        outputs[label]=dict(SHA256=sha(selected),whole_owner_equals_independent_original_substitution=True)
    assert (O/'selected-v36-generated.o').read_bytes()==(O/'selected-v36-generic.o').read_bytes()
    keys={name for values in trefs.values()for _,name in values}
    assert keys=={'D_80082FA0','D_8008FD8C','D_800AA830','D_800DCA24','func_15134908','func_15147A80','func_15163414','memcpy'},keys
    links=0
    for n,entry in enumerate((0x15008000,0x1f00fff0,0x10018010,0x15007ff0)):
        anchors={name:0x10010000+n*0x01000000+i*0x7ff8+(0,0x10,0x8000,0x8010)[n] for i,name in enumerate(sorted(keys))}
        results={}
        for label,obj in (('original',ORIGINAL),('derived',normalized),('generated',O/'selected-v36-generated.o'),('generic',O/'selected-v36-generic.o')):
            txt,functions,relocations=pg.parse_object(obj)
            code,missing=emit_function(txt,functions[FN],relocations,FN,anchors);assert not missing
            ob=assemble(code,'rebase-v36-%d-%s'%(n,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf')
            ld.write_text('SECTIONS{. = 0x%X; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) }}\n'%entry+'\n'.join('%s = 0x%X;'%(k,v)for k,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True)
            assert q.returncode==0,q.stderr
            results[label]=sections(elf)['.text'][1][:620]
            assert results[label]==struct.pack('>155I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert len(set(results.values()))==1
    columns=next(csv.reader((B/'conker/retail_word_patches.us.csv').read_text().splitlines()))
    additions=list(csv.DictReader((O/'guard-additions-v33.csv').read_text().splitlines(),fieldnames=columns))
    assert len(additions)==52
    # Both full production manifests were used above. Prove the scoped control
    # context has exactly the same complete owner before mutating its rows.
    scoped=csv_variant(additions,'scoped-owner-positive-v36')
    for label,generic in (('generated',False),('generic',True)):
        good=assemble(emit(RAW,scoped,generic),'scoped-owner-positive-v36-'+label)
        assert good.read_bytes()==(O/'selected-v36-generated.o').read_bytes()
    stale_word=[]
    # Each expected compiler word has an independent effective reject in both
    # padders; rejection cannot be inferred only from the final ROM comparison.
    for index in range(len(additions)):
        rows=[dict(r)for r in additions];rows[index]['expected']='0x%08X'%(int(rows[index]['expected'],0)^1)
        bad=csv_variant(rows,'bad-guard-word-v36-%02d'%index)
        for generic in (False,True):
            try:emit(RAW,bad,generic)
            except ValueError as e:
                assert 'expected'in str(e).lower()or'mismatch'in str(e).lower(),str(e)
            else:raise AssertionError(('stale expected word accepted',index,generic))
        stale_word.append(index)
    at=0;assert additions[at]['expected_relocations']=='-'
    rows=[dict(r)for r in additions];rows[at]['expected_relocations']='R_MIPS_LO16:D_800AA830'
    bad=csv_variant(rows,'bad-guard-binding-v36')
    for generic in (False,True):
        try:emit(RAW,bad,generic)
        except ValueError as e:assert 'relocation'in str(e).lower(),str(e)
        else:raise AssertionError('stale relocation guard accepted')
    wrong_replacement=[dict(r)for r in additions];wrong_replacement[0]['replacement']='0x%08X'%(int(wrong_replacement[0]['replacement'],0)^1)
    bad=csv_variant(wrong_replacement,'bad-replacement-v36')
    wrong=assemble(emit(RAW,bad),'wrong-replacement-v36')
    assert payload(wrong,FN)!=(truth,trefs)
    # A current placeholder remains a placeholder and is rejected by the full
    # function gate even when a padder itself has no matching compiled offsets.
    placeholder_rejected=0
    for label,generic in (('generated',False),('generic',True)):
        try:code=emit(BASE,GUARDS,generic)
        except ValueError:placeholder_rejected+=1
        else:
            obj=assemble(code,'wrong-placeholder-v36-'+label)
            assert payload(obj,FN)!=(truth,trefs);placeholder_rejected+=1
    row=dict(passed=True,body_words=155,alignment_words=0,frame=224,direct_words=103,guards_added=52,
             insertions=0,omissions=0,whole_owner_functions=57,other56_complete_functions_relocations_and_pools_fixed=True,
             both_padders_equal_complete_independent_original_substitution=True,owner_scoped_control_context_independently_equal_to_full_global_manifest=True,GNU_rebased_links=links,
             all_four_helper_JAL_bindings_and_four_globals_checked=True,all_four_global_HI_LO_signed_carry_bindings_checked=True,
             effective_stale_word_guard_rejects=len(stale_word)*2,effective_stale_binding_rejects=2,
             effective_replacement_and_placeholder_controls=1+placeholder_rejected,
             outputs=outputs,source_SHA256=sha(O/'candidate-v32.c'),raw_SHA256=sha(RAW),
             native_and_full_image_gates_still_pending=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
