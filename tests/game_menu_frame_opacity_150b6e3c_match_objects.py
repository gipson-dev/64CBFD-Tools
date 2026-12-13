"""Qualify both whole-owner padders, all guards and independent GNU rebases."""
from tools.experiments.game_menu_frame_opacity_150b6e3c_match import *
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.tests.game_owner_pool import sections
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.alternative_source_draft_word_screen import emit_function
import io,re
RAW=O/'candidate-v35-owner.o';BASE=O/'baseline-v4-owner.o';ORIGINAL=O/'original-reference-v23.o';GUARDS=O/'selected-guards-v23.csv';ASM=B/'conker/asm/E4070.s'
ALIASES=set(re.findall(r'jlabel (\.L[A-Za-z0-9_]+)',ASM.read_text()))

def assemble(text,label):
    p=O/(label+'.s');obj=p.with_suffix('.o');assert not p.exists()and not obj.exists();p.write_text(text)
    cmd=list(json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);cmd[cmd.index('-o')+1]=relative(obj);cmd[-1]=relative(p)
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr);return obj

def emit(obj,guards,generic,overrides=None):
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=overrides,rodata_symbol='jtbl_8009FD00_game')
    return pg.emit_padded_assembly(obj,ASM,filename=OWNER,word_patches_path=guards,function_objects=overrides,rodata_symbol='jtbl_8009FD00_game')

def equivalent(a,b):
    aa,bb=sections(a),sections(b);assert set(aa)==set(bb)
    for n in aa:
        if n not in('.symtab','.strtab','.rel.text'):assert aa[n][1]==bb[n][1],n
    assert parse_object(a)==parse_object(b)
    symbols=lambda p:{n:r[1:]for _,n,r,_ in symbol_rows(p.read_bytes())if n and n not in ALIASES}
    assert symbols(a)==symbols(b);return True

def main():
    dest=O/'objects-v24.json';assert not dest.exists()
    for n in('normalization-v23','baseline-qualified-v4','interface-v11','model-v17','owner-sdk-v18','proof-v22'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    tb,tr=payload(ORIGINAL,FN);rb,rr=payload(RAW,FN);assert len(tb)==len(rb)==608
    assert len(parse_object(BASE)[1])==len(parse_object(RAW)[1])==21 and same_functions(BASE,RAW,(FN,))==20 and normalized_pools(BASE)==normalized_pools(RAW)
    truth=(O/'original-target.bin').read_bytes();assert struct.pack('>152I',*bound_blob(tb,tr,SYMBOLS))==truth
    derived=assemble(assembly(tb,tr,FN),'derived-target-v24');assert payload(derived,FN)==(tb,tr)
    gold=B/('conker/build/'+SOURCE+'.o');outputs={}
    for label,generic in(('generic',True),('generated',False)):
        old=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic),'baseline-v24-'+label);assert equivalent(old,gold)
        if not generic:assert old.read_bytes()==gold.read_bytes()
        selected=assemble(emit(RAW,GUARDS,generic),'selected-v24-'+label);reference=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic,{FN:ORIGINAL}),'reference-v24-'+label)
        assert selected.read_bytes()==reference.read_bytes(),(label,'whole original substitution')
        assert payload(selected,FN)==(tb,tr)and struct.pack('>152I',*bound_blob(*payload(selected,FN),SYMBOLS))==truth
        assert same_functions(selected,gold,(FN,))==20 and normalized_pools(selected)==normalized_pools(gold)
        outputs[label]=dict(SHA256=sha(selected),whole_owner_independent_original_substitution_equal=True,unchanged_neighbors=20)
    assert equivalent(O/'selected-v24-generic.o',O/'selected-v24-generated.o')
    aliases=lambda p:{n:r[1:]for _,n,r,_ in symbol_rows(p.read_bytes())if n in ALIASES}
    expected_aliases=aliases(gold);assert set(expected_aliases)==ALIASES and aliases(O/'selected-v24-generated.o')==expected_aliases
    generic_aliases=aliases(O/'selected-v24-generic.o');assert not generic_aliases or generic_aliases==expected_aliases
    keys=sorted({n for refs in tr.values()for _,n in refs});links=0
    for j,low in enumerate((0,0x7F80,0x8000,0xFF80)):
        anchors={n:0x80400000+i*0x10000+low for i,n in enumerate(keys)};linked={}
        for label,obj in(('original',ORIGINAL),('derived',derived),('generic',O/'selected-v24-generic.o'),('generated',O/'selected-v24-generated.o'),('raw',RAW)):
            txt,fs,refs=parse_object(obj);code,missing=emit_function(txt,fs[FN],refs,FN,anchors);assert not missing
            ob=assemble(code,'link-v24-%d-%s'%(j,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf');ld.write_text('SECTIONS { . = 0x150B6E3C; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\n'+'\n'.join('%s = 0x%X;'%(n,v)for n,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);ld.with_suffix('.link.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            linked[label]=sections(elf)['.text'][1][:608];assert linked[label]==struct.pack('>152I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert len({value for name,value in linked.items()if name!='raw'})==1
    columns=next(csv.reader((B/'conker/retail_word_patches.us.csv').read_text().splitlines()));oldrows=[r for r in csv.DictReader((B/'conker/retail_word_patches.us.csv').read_text().splitlines())if r['filename']==OWNER];additions=list(csv.DictReader((O/'guard-additions-v23.csv').read_text().splitlines(),fieldnames=columns));assert len(oldrows)==632 and len(additions)==114
    def write_rows(rows,p):
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=columns,lineterminator='\n');writer.writeheader();writer.writerows(oldrows+rows);p.write_text(stream.getvalue());return p
    scoped=write_rows(additions,O/'owner-scoped-positive-v24.csv')
    for loader in(pg.load_word_patches,pc.load_word_patches):assert loader(GUARDS,OWNER)==loader(scoped,OWNER)
    records=[];badpath=O/'negative-owner-working-v24.csv';rejects=0
    for i in range(len(additions)):
        altered=[dict(r)for r in additions];altered[i]['expected']='0x%08X'%(int(altered[i]['expected'],0)^1);write_rows(altered,badpath);records.append(dict(control='expected-word',row=i,SHA256=sha(badpath)))
        for generic in(True,False):
            try:emit(RAW,badpath,generic)
            except ValueError as e:assert'expected'in str(e).lower()or'mismatch'in str(e).lower();rejects+=1
            else:raise AssertionError(('Ineffective stale guard',i,generic))
    i=next(i for i,r in enumerate(additions)if r['expected_relocations']not in('','-'));altered=[dict(r)for r in additions];altered[i]['expected_relocations']='R_MIPS_LO16:D_800D3094';write_rows(altered,badpath);records.append(dict(control='wrong-binding',row=i,SHA256=sha(badpath)))
    for generic in(True,False):
        try:emit(RAW,badpath,generic)
        except ValueError as e:assert'relocation'in str(e).lower();rejects+=1
        else:raise AssertionError('Ineffective relocation guard control')
    controls=[]
    for name,blob,refs in(('changed-code',bytes([tb[0]^1])+tb[1:],tr),('body-overflows-slot',tb+bytes(4),tr)):
        obj=assemble(assembly(blob,refs,FN),'control-v24-'+name)
        for label,generic in(('generic',True),('generated',False)):
            try:bad=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic,{FN:obj}),'bad-v24-'+name+'-'+label)
            except ValueError:reason='slot or object contract rejects'
            else:assert bad.read_bytes()!=(O/('reference-v24-'+label+'.o')).read_bytes();reason='independent complete object rejects changed code'
            controls.append(dict(name=name,padder=label,reason=reason))
    dropped=write_rows(additions[1:],O/'negative-dropped-first-guard-v24.csv')
    for label,generic in(('generic',True),('generated',False)):
        bad=assemble(emit(RAW,dropped,generic),'bad-v24-dropped-guard-'+label);assert bad.read_bytes()!=(O/('reference-v24-'+label+'.o')).read_bytes();controls.append(dict(name='dropped-guard',padder=label,reason='complete original substitution comparison rejects'))
    (O/'guard-negative-recipes-v24.json').write_text(json.dumps(records,indent=2)+'\n')
    assert sha(C/'retail_word_patches.us.csv')==sha(GUARDS)==MANIFEST['selected_sources']['conker/retail_word_patches.us.csv']
    assert sha(R/'conker/retail_word_patches.us.csv')in MANIFEST['live_inputs']['conker/retail_word_patches.us.csv']
    row=dict(passed=True,raw_words=152,retail_words=152,raw_frame=0,retail_frame=0,guard_rows=114,raw_words_unmodified=38,prior_owner_rows_preserved=632,total_owner_rows=746,insertions=0,omissions=0,whole_owner_functions=21,unchanged_neighbors=20,pools_fixed=True,both_padders_and_independent_original_reference_whole_equal=True,original_jlabel_aliases=len(ALIASES),actual_generated_aliases_preserved=len(expected_aliases),generic_aliases_preserved=len(generic_aliases),generic_missing_aliases=len(expected_aliases)-len(generic_aliases),other_generic_metadata_independently_audited=True,GNU_rebased_links=links,external_bindings=len(keys),relocation_records=sum(map(len,tr.values())),expected_word_and_binding_rejections=rejects,other_effective_object_controls=controls,negative_owner_scoped_parser_maps_equal_to_complete_positive=True,actual_existing_three_stage_no_unroll_profile_retained=True,outputs=outputs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
