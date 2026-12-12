"""Audit both whole-owner padders against an independent original substitution."""
from tools.experiments.game_coordinate_window_1501ffe8_match import *
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.experiments.game_actor_classifier_candidates import sections
from tools import pad_generated_object as pg,pad_c_object as pc
from collections import Counter
import io
RAW=O/'candidate-v12c-owner.o';BASE=O/'baseline-v3-owner.o';ORIGINAL=O/'original-reference-v15.o';GUARDS=O/'selected-guards-v15.csv';ASM=B/'conker/asm/49D30.s'
def assemble(text,label):
    source=O/(label+'.s');obj=O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    cmd=list(json.loads((O/'baseline-v3-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);cmd[cmd.index('-o')+1]=relative(obj);cmd[-1]=relative(source)
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);source.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    return obj
def emit(obj,guards,generic=True,overrides=None):
    # Preserve all 56 neighbors from their established no-unroll object.
    if obj==RAW:obj=O/'candidate-v12c-base-owner.o';overrides={FN:RAW,**(overrides or{})}
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=overrides or{})
    return pg.emit_padded_assembly(obj,ASM,filename=OWNER,word_patches_path=guards,function_objects=overrides or{})
def csv_variant(rows,label):
    p=O/(label+'.csv');assert not p.exists();columns=next(csv.reader((B/'conker/retail_word_patches.us.csv').read_text().splitlines()));stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows)
    p.write_bytes((B/'conker/retail_word_patches.us.csv').read_bytes()+stream.getvalue().encode());return p
def main():
    dest=O/'objects-v16.json';assert not dest.exists()and json.loads((O/'normalization-v15.json').read_bytes())['passed']
    truth,trefs=payload(ORIGINAL,FN);raw,rrefs=payload(RAW,FN);assert len(truth)==928 and len(raw)==928
    assert Counter(v for vs in rrefs.values()for v in vs)==Counter(v for vs in trefs.values()for v in vs)
    assert len(parse_object(BASE)[1])==len(parse_object(RAW)[1])==57
    derived=assemble(assembly(truth,trefs,FN),'derived-target-v16');assert payload(derived,FN)==(truth,trefs)
    gold=B/('conker/build/'+SOURCE+'.o');outputs={}
    for label,generic in(('generic',True),('generated',False)):
        before=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic),'baseline-v16-'+label)
        selected=assemble(emit(RAW,GUARDS,generic),'selected-v16-'+label)
        reference=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic,{FN:ORIGINAL}),'reference-v16-'+label)
        assert before.read_bytes()==gold.read_bytes(),(label,'frozen baseline')
        assert selected.read_bytes()==reference.read_bytes(),(label,'independent whole-owner reference')
        assert payload(selected,FN)==(truth,trefs)and normalized_pools(selected)==normalized_pools(gold)
        assert same_functions(selected,gold,(FN,))==56
        assert struct.pack('>232I',*bound_blob(*payload(selected,FN),SYMBOLS))==(O/'original-target.bin').read_bytes()
        outputs[label]=dict(SHA256=sha(selected),whole_owner_equals_original_substitution=True,neighbors=56)
    assert(O/'selected-v16-generic.o').read_bytes()==(O/'selected-v16-generated.o').read_bytes()
    keys=sorted({n for vs in trefs.values()for _,n in vs});links=0
    for j,low in enumerate((0,0x7FFC,0x8000,0xFFFC)):
        anchors={n:(0x15200000 if n.startswith('func_')else 0x80400000)+i*0x10000+low for i,n in enumerate(keys)};linked={}
        for label,obj in(('original',ORIGINAL),('derived',derived),('generic',O/'selected-v16-generic.o'),('generated',O/'selected-v16-generated.o')):
            txt,fns,refs=parse_object(obj);code,missing=emit_function(txt,fns[FN],refs,FN,anchors);assert not missing
            ob=assemble(code,'rebase-v16-%d-%s'%(j,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf');ld.write_text('SECTIONS { . = 0x1501FFE8; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\n'+'\n'.join('%s = 0x%X;'%(n,v)for n,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);assert q.returncode==0,q.stderr
            linked[label]=sections(elf)['.text'][1][:928];assert linked[label]==struct.pack('>232I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert len(set(linked.values()))==1
    columns=next(csv.reader((B/'conker/retail_word_patches.us.csv').read_text().splitlines()));additions=list(csv.DictReader((O/'guard-additions-v15.csv').read_text().splitlines(),fieldnames=columns));assert len(additions)==25
    rejects=0
    for i in range(len(additions)):
        rows=[dict(r)for r in additions];rows[i]['expected']='0x%08X'%(int(rows[i]['expected'],0)^1);bad=csv_variant(rows,'bad-expected-v16-%02d'%i)
        for generic in(True,False):
            try:emit(RAW,bad,generic)
            except ValueError as error:assert 'expected'in str(error).lower()or'mismatch'in str(error).lower();rejects+=1
            else:raise AssertionError(('Stale guard accepted',i,generic))
    rows=[dict(r)for r in additions];rows[0]['expected_relocations']='R_MIPS_LO16:D_800969D4';bad=csv_variant(rows,'bad-binding-v16')
    for generic in(True,False):
        try:emit(RAW,bad,generic)
        except ValueError as error:assert'relocation'in str(error).lower();rejects+=1
        else:raise AssertionError('Stale binding accepted')
    controls=0
    for field in('replacement',):
        rows=[dict(r)for r in additions];i=next(i for i,r in enumerate(rows)if r[field]);rows[i][field]='0x%08X'%(int(rows[i][field],0)^1);bad=csv_variant(rows,'bad-'+field+'-v16')
        wrong=assemble(emit(RAW,bad),'bad-'+field+'-v16');assert payload(wrong,FN)!=(truth,trefs);controls+=1
    for generic in(True,False):
        try:emit(BASE,GUARDS,generic)
        except ValueError:controls+=1
        else:raise AssertionError('Selected guards accepted the stub')
    row=dict(passed=True,raw_words=232,retail_words=232,frame=8,whole_owner_functions=57,unchanged_neighbors=56,prior_owner_guards=777,new_guards=25,insertions=0,omissions=0,retirements=0,slot_growth=0,pools_fixed=True,root_only_unrolled_function_object_selected=True,all56_neighbors_keep_existing_no_unroll_profile=True,both_padders_and_independent_whole_owner_reference_equal=True,external_bindings=len(keys),relocation_records=sum(map(len,trefs.values())),GNU_rebased_links=links,stale_expected_and_binding_rejections=rejects,effective_replacement_and_stub_controls=controls,outputs=outputs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
