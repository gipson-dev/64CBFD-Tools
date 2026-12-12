"""Qualify both complete owner padders, rebased bindings and fail-closed controls."""
from tools.experiments.game_record_motion_emitter_15008bf0_match import *
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.experiments.game_actor_classifier_candidates import sections
from tools import pad_generated_object as pg,pad_c_object as pc
from collections import Counter
import io
RAW=O/'candidate-v26-owner.o';BASE=O/'baseline-v2-owner.o';ORIGINAL=O/'original-reference-v28.o';GUARDS=O/'selected-guards-v28.csv'
ASM=B/'conker/asm/nonmatchings/game_360A0/func_15008BF0.s'

def assemble(text,label):
    source=O/(label+'.s');obj=O/(label+'.o');assert not source.exists() and not obj.exists();source.write_text(text)
    cmd=list(json.loads((O/'baseline-v2-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);cmd[cmd.index('-o')+1]=relative(obj);cmd[-1]=relative(source)
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);source.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stdout+q.stderr
    return obj

def emit(obj,guards,generic=True,overrides=None):
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=overrides or {})
    return pg.emit_padded_assembly(obj,ASM,filename=OWNER,word_patches_path=guards,function_objects=overrides or {})

def csv_variant(rows,label):
    p=O/(label+'.csv');assert not p.exists();columns=next(csv.reader((B/'conker/retail_word_patches.us.csv').read_text().splitlines()))
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=columns,lineterminator='\n');writer.writeheader();writer.writerows(rows);p.write_text(stream.getvalue());return p

def main():
    dest=O/'objects-v31.json';assert not dest.exists()
    assert json.loads((O/'normalization-v28.json').read_bytes())['passed']
    truth,trefs=payload(ORIGINAL,FN);normal=(O/'derived-v28.bin').read_bytes();refs={int(k):[tuple(v) for v in vs] for k,vs in json.loads((O/'derived-v28-relocations.json').read_bytes()).items()}
    assert (normal,refs)==(truth,trefs)
    raw,rrefs=payload(RAW,FN);assert len(raw)==464 and len(truth)==468
    assert Counter(v for pairs in rrefs.values() for v in pairs)==Counter(v for pairs in trefs.values() for v in pairs)
    assert len(parse_object(BASE)[1])==len(parse_object(RAW)[1])==1
    assert '.rodata' not in sections(BASE) and '.rodata' not in sections(RAW)
    derived=assemble(assembly(normal,refs,FN),'derived-target-v31');assert payload(derived,FN)==(truth,trefs)
    gold=B/('conker/build/'+SOURCE+'.o');outputs={}
    for label,generic in (('generic',True),('generated',False)):
        before=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic),'baseline-v31-'+label)
        selected=assemble(emit(RAW,GUARDS,generic),'selected-v31-'+label)
        reference=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic,{FN:ORIGINAL}),'reference-v31-'+label)
        assert before.read_bytes()==gold.read_bytes(),(label,'baseline metadata')
        assert selected.read_bytes()==reference.read_bytes(),(label,'whole independent reference')
        assert payload(selected,FN)==(truth,trefs)
        assert normalized_pools(selected)==normalized_pools(gold)
        assert struct.pack('>120I',*bound_blob(sections(selected)['.text'][1],trefs,SYMBOLS))==(O/'original-slot.bin').read_bytes()
        outputs[label]=dict(SHA256=sha(selected),complete_owner_equals_independent_original_substitution=True)
    assert (O/'selected-v31-generic.o').read_bytes()==(O/'selected-v31-generated.o').read_bytes()
    keys={name for values in trefs.values() for _,name in values};assert len(keys)==8
    links=0
    for n,entry in enumerate((0x15008000,0x1F00FFF0,0x10018010,0x15007FF0)):
        anchors={name:0x10010000+n*0x01000000+i*0x7FF8+(0,0x10,0x8000,0x8010)[n] for i,name in enumerate(sorted(keys))};results={}
        for label,obj in (('original',ORIGINAL),('derived',derived),('generic',O/'selected-v31-generic.o'),('generated',O/'selected-v31-generated.o')):
            txt,functions,relocations=parse_object(obj);code,missing=emit_function(txt,functions[FN],relocations,FN,anchors);assert not missing
            ob=assemble(code,'rebase-v31-%d-%s'%(n,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf')
            ld.write_text('SECTIONS{. = 0x%X; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) }}\n'%entry+'\n'.join('%s = 0x%X;'%(k,v) for k,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);assert q.returncode==0,q.stderr
            results[label]=sections(elf)['.text'][1][:468];assert results[label]==struct.pack('>117I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert len(set(results.values()))==1
    columns=next(csv.reader((B/'conker/retail_word_patches.us.csv').read_text().splitlines()));additions=list(csv.DictReader((O/'guard-additions-v28.csv').read_text().splitlines(),fieldnames=columns));assert len(additions)==101
    scoped=csv_variant(additions,'scoped-owner-positive-v31')
    for label,generic in (('generic',True),('generated',False)):
        good=assemble(emit(RAW,scoped,generic),'scoped-owner-positive-v31-'+label);assert good.read_bytes()==(O/('selected-v31-'+label+'.o')).read_bytes()
    for i in range(len(additions)):
        rows=[dict(r) for r in additions];rows[i]['expected']='0x%08X'%(int(rows[i]['expected'],0)^1);bad=csv_variant(rows,'bad-word-v31-%03d'%i)
        for generic in (True,False):
            try:emit(RAW,bad,generic)
            except ValueError as error:assert 'expected'in str(error).lower() or 'mismatch'in str(error).lower(),str(error)
            else:raise AssertionError(('Stale expected word accepted',i,generic))
    rows=[dict(r) for r in additions];rows[0]['expected_relocations']='R_MIPS_LO16:D_80095B40';bad=csv_variant(rows,'bad-binding-v31')
    for generic in (True,False):
        try:emit(RAW,bad,generic)
        except ValueError as error:assert 'relocation'in str(error).lower(),str(error)
        else:raise AssertionError('Stale binding accepted')
    negative=0
    for i in (0,len(additions)-1):
        rows=[dict(r) for r in additions];field='insert_after' if rows[i]['insert_after'] else 'replacement';rows[i][field]='0x%08X'%(int(rows[i][field],0)^1);bad=csv_variant(rows,'bad-emission-v31-%03d'%i)
        wrong=assemble(emit(RAW,bad),'bad-emission-v31-%03d'%i);assert payload(wrong,FN)!=(truth,trefs);negative+=1
    for generic in (True,False):
        try:emit(BASE,GUARDS,generic)
        except ValueError:negative+=1
        else:raise AssertionError('Placeholder with selected guards accepted')
    row=dict(passed=True,raw_words=116,body_words=117,slot_words=120,alignment_words=3,raw_frame=128,retail_frame=120,guards_added=101,inserted_return_delay_NOPs=1,omissions=0,retired_guards=0,slot_growth=0,whole_owner_functions=1,both_complete_padders_and_independent_original_substitutions_whole_byte_identical=True,no_other_owner_functions=True,pools_fixed=True,no_new_raw_rodata=True,external_bindings=8,relocation_records=sum(map(len,trefs.values())),GNU_rebased_links=links,effective_stale_word_rejects=202,effective_stale_binding_rejects=2,effective_replacement_insertion_and_placeholder_controls=negative,outputs=outputs,source_SHA256=sha(O/'candidate-v26.c'),raw_SHA256=sha(RAW),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
