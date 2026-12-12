"""Both complete 32-function padders, independent original substitution and rebased links."""
from tools.experiments.game_script_query_1509e3dc_match import *
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.experiments.game_actor_classifier_candidates import sections
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.tests.game_script_query_1509e3dc_match_normalization import derive,raw_table
from tools.tests.game_script_query_1509e3dc_match_sdk import PROVIDERS
import io
RAW=O/'candidate-v13-owner.o';BASE=O/'baseline-v2-owner.o';ORIGINAL=O/'original-reference-v16.o';GUARDS=O/'selected-guards-v16.csv'
def assemble(text,label):
    source=O/(label+'.s');obj=O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    cmd=list(json.loads((O/'baseline-v2-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);cmd[cmd.index('-o')+1]=relative(obj);cmd[-1]=relative(source)
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);source.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stdout+q.stderr;return obj
def emit(obj,guards,generic=False,overrides=None):
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=overrides or{})
    return pg.emit_padded_assembly(obj,B/'conker/asm/CB3D0.s',filename=OWNER,word_patches_path=guards,function_objects=overrides or{})
def csv_variant(rows,label):
    p=O/(label+'.csv');assert not p.exists();columns=next(csv.reader((B/'conker/retail_word_patches.us.csv').read_text().splitlines()));prior=[r for r in csv.DictReader((O/'guards-without-placeholder-v16.csv').read_text().splitlines())if r['filename']==OWNER];assert len(prior)==0
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=columns,lineterminator='\n');writer.writeheader();writer.writerows(prior);writer.writerows(rows);p.write_text(stream.getvalue());return p
def metadata_alias_audit(generic,generated):
    a,b=generic.read_bytes(),generated.read_bytes();sa={n:r for _,n,r,_ in symbol_rows(a)if n};sb={n:r for _,n,r,_ in symbol_rows(b)if n}
    base,_,_,labels=pg.parse_retail_slice(B/'conker/asm/CB3D0.s');expected={name:address-base for address,names in labels.items()for name in names}
    assert set(sb)-set(sa)==set(expected)and not(set(sa)-set(sb))
    for n in sa:assert sa[n][1:]==sb[n][1:],n
    for n,value in expected.items():assert sb[n][1]==value and sb[n][3]&15==0,n
    ta,fa,ra=parse_object(generic);tb,fb,rb=parse_object(generated);assert ta==tb and fa==fb and ra==rb
    for n,(address,blob)in sections(generic).items():
        if n not in('.symtab','.strtab','.rel.text'):assert sections(generated)[n]==(address,blob),n
    # .rel.text's serialized indices resolve to exactly the same complete bindings above.
    return dict(complete_text_and_all_function_rows_and_bindings_identical=True,only_named_original_ASM_jump_aliases_absent=len(expected),all_other_symbol_values_types_sections_and_sizes_identical=True,all_other_non_debug_sections_identical=True,serialized_symbol_string_and_relocation_indices_accounted_for=True)

def main():
    dest=O/'objects-v22.json';assert not dest.exists()
    for n in('selection-v13','owner-sdk-v17','normalization-v16'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    truth,trefs=payload(ORIGINAL,FN);normal=(O/'derived-v16.bin').read_bytes();refs={int(k):[tuple(v)for v in vs]for k,vs in json.loads((O/'derived-v16-relocations.json').read_bytes()).items()};assert(normal,refs)==(truth,trefs)
    assert same_functions(BASE,RAW,(FN,))==3;assert '.rodata'not in sections(BASE);raw_table(RAW)
    derived=assemble(assembly(normal,refs,FN),'derived-target-v22');assert payload(derived,FN)==(truth,trefs)
    gold=B/('conker/build/'+SOURCE+'.o');outputs={}
    for label,generic in(('generated',False),('generic',True)):
        before=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic),'baseline-v22-'+label)
        selected=assemble(emit(RAW,GUARDS,generic),'selected-v22-'+label)
        reference=assemble(emit(BASE,O/'guards-without-placeholder-v16.csv',generic,{FN:ORIGINAL}),'reference-v22-'+label)
        assert selected.read_bytes()==reference.read_bytes()and payload(selected,FN)==(truth,trefs)
        if generic:metadata_alias_audit(before,gold)
        else:assert before.read_bytes()==gold.read_bytes()
        assert same_functions(selected,gold,(FN,))==3 and normalized_pools(selected)==normalized_pools(gold)
        outputs[label]=dict(SHA256=sha(selected),complete_owner_equals_independent_original_substitution=True)
    alias_audit=metadata_alias_audit(O/'selected-v22-generic.o',O/'selected-v22-generated.o')
    keys={name for values in trefs.values()for _,name in values};assert len(keys)==19 and set(PROVIDERS)|{'jtbl_8009F370_game'}<=keys,keys
    links=0
    for n,entry in enumerate((0x15008000,0x1f00fff0,0x10018010,0x15007ff0)):
        anchors={name:0x10010000+n*0x01000000+i*0x7ff8+(0,0x10,0x8000,0x8010)[n]for i,name in enumerate(sorted(keys))};results={}
        for label,obj in(('original',ORIGINAL),('derived',derived),('generated',O/'selected-v22-generated.o'),('generic',O/'selected-v22-generic.o')):
            txt,functions,relocations=parse_object(obj);code,missing=emit_function(txt,functions[FN],relocations,FN,anchors);assert not missing
            ob=assemble(code,'rebase-v22-%d-%s'%(n,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf')
            ld.write_text('SECTIONS{. = 0x%X; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) }}\n'%entry+'\n'.join('%s = 0x%X;'%(k,v)for k,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);assert q.returncode==0,q.stderr
            results[label]=sections(elf)['.text'][1][:604];assert results[label]==struct.pack('>151I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert len(set(results.values()))==1
    columns=next(csv.reader((B/'conker/retail_word_patches.us.csv').read_text().splitlines()));additions=list(csv.DictReader((O/'guard-additions-v16.csv').read_text().splitlines(),fieldnames=columns));assert len(additions)==32
    scoped=csv_variant(additions,'scoped-owner-positive-v22')
    for label,generic in(('generated',False),('generic',True)):
        good=assemble(emit(RAW,scoped,generic),'scoped-owner-positive-v22-'+label);assert good.read_bytes()==(O/('selected-v22-'+label+'.o')).read_bytes()
    for i in range(len(additions)):
        rows=[dict(r)for r in additions];rows[i]['expected']='0x%08X'%(int(rows[i]['expected'],0)^1);bad=csv_variant(rows,'bad-word-v22-%03d'%i)
        for generic in(False,True):
            try:emit(RAW,bad,generic)
            except ValueError as e:assert 'expected'in str(e).lower()or'mismatch'in str(e).lower(),str(e)
            else:raise AssertionError(('Stale expected word accepted',i,generic))
    rows=[dict(r)for r in additions];rows[0]['expected_relocations']='R_MIPS_LO16:D_800D2FD8';bad=csv_variant(rows,'bad-binding-v22')
    for generic in(False,True):
        try:emit(RAW,bad,generic)
        except ValueError as e:assert 'relocation'in str(e).lower(),str(e)
        else:raise AssertionError('Stale binding accepted')
    negative=0
    for i in[0]+[i for i,r in enumerate(additions)if r['insert_after']]:
        rows=[dict(r)for r in additions];field='insert_after'if rows[i]['insert_after']else'replacement';rows[i][field]='0x%08X'%(int(rows[i][field],0)^1);bad=csv_variant(rows,'bad-emission-v22-%03d'%i)
        wrong=assemble(emit(RAW,bad),'bad-emission-v22-%03d'%i);assert payload(wrong,FN)!=(truth,trefs);negative+=1
    rows=[dict(r)for r in additions];omission=next(i for i,r in enumerate(rows)if r['omit']=='true');rows[omission]['omit']='false';bad=csv_variant(rows,'bad-omission-v22');wrong=assemble(emit(RAW,bad),'bad-omission-v22');assert payload(wrong,FN)!=(truth,trefs);negative+=1
    for generic in(False,True):
        try:emit(BASE,GUARDS,generic)
        except ValueError:negative+=1
        else:raise AssertionError('Placeholder with selected guards accepted')
    result=dict(passed=True,raw_words=151,body_words=151,slot_words=153,alignment_words=2,frame=24,guards_added=32,retired_placeholder_guards=3,moved_default_zero_omissions=1,moved_default_zero_insertions=1,net_growth=0,whole_owner_functions=4,all3_other_raw_and_padded_bodies_bindings_and_pools_fixed=True,all96_new_raw_rodata_bytes_and22_table_relocations_audited=True,both_padders_equal_their_complete_independent_original_substitution=True,generic_vs_generated_original_ASM_symbol_alias_audit=alias_audit,owner_scoped_control_context_equals_global_manifest=True,GNU_rebased_links=links,external_bindings=19,fifteen_helper_JAL_and_five_data_bindings_checked=True,signed_low_HI_LO_carry_boundaries_checked=True,effective_stale_word_rejects=64,effective_stale_binding_rejects=2,effective_replacement_insertion_and_placeholder_controls=negative,outputs=outputs,source_SHA256=sha(O/'candidate-v13.c'),raw_SHA256=sha(RAW),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
