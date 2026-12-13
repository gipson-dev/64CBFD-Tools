"""Direct C identity, both padders, independent original substitution and GNU rebases."""
from tools.experiments.game_orientation_matrix_150440a0_match import *
from tools.tests.game_orientation_matrix_150440a0_match_interface import registers
from tools import pad_c_object as pc,pad_generated_object as pg
from tools.tests.game_owner_pool import sections
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.alternative_source_draft_word_screen import emit_function
RAW=O/'candidate-v7-owner.o';BASE=O/'baseline-v4-owner.o';ORIGINAL=O/'original-reference-v10.o';ASM=O/'diagnostic-retail-slice-v10.s';GUARDS=B/'conker/retail_word_patches.us.csv'

def assemble(text,label):
    source=O/(label+'.s');obj=source.with_suffix('.o');assert not source.exists()and not obj.exists();source.write_text(text)
    cmd=list(json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);cmd[cmd.index('-o')+1]=relative(obj);cmd[-1]=relative(source);q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);source.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr);return obj

def emit(obj,generic,overrides=None):
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS,function_objects=overrides)
    return pg.emit_padded_assembly(obj,ASM,filename=OWNER,word_patches_path=GUARDS,function_objects=overrides)

def main():
    dest=O/'objects-v10.json';assert not dest.exists()
    for n in('baseline-qualified-v4','interface-v5','selected-source-v7','owner-sdk-v7','model-v8'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    body=(O/'original-target.bin').read_bytes();data,refs=payload(RAW,FN);assert len(data)==540 and struct.pack('>135I',*bound_blob(data,refs,SYMBOLS))==body
    assert refs=={4*i:[('R_MIPS_26','sqrtf')]for i in(26,56,89)},refs
    assert not any(2 in registers(w)[1]or 1 in registers(w)[3]for w in bound_blob(data,refs,SYMBOLS))
    original_text=(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN);assert assemble(original_text,'original-reference-v10')==ORIGINAL;assert payload(ORIGINAL,FN)==(data,refs)
    # Alternate padder layout fixture: real layout boundaries and every actual
    # ROM word, including the final alignment word. Its words are not emitted
    # as production code; pad_generated_object reads only boundary annotations.
    rows=[r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())if r.get('filename')==OWNER]
    if not rows:
        raw=list(csv.reader((B/'conker/retail_layout.us.txt').read_text().splitlines()))[1:];rows=[dict(name=r[2],start=r[3],end=r[4])for r in raw if r[1]==OWNER]
    assert len(rows)==6;rom=(R/'conker/conker.us.bin').read_bytes();lines=[]
    for r in rows:
        name=r.get('name')or r.get('function');start=int(r.get('start')or r.get('address'),0);end=int(r['end'],0);lines.append('glabel '+name)
        for va in range(start,end,4):
            at=va-0x15000000+0x2D4B0;word=struct.unpack_from('>I',rom,at)[0];lines.append(f' /* {at:X} {va:08X} {word:08X} */ .word 0x{word:08X}')
        lines.append('endlabel '+name)
    ASM.write_text('\n'.join(lines)+'\n');assert pg.parse_retail_slice(ASM)[:2]==(0x15043D90,0x150442C0)
    outputs={}
    for label,generic in(('generic',True),('generated',False)):
        old=assemble(emit(BASE,generic),'baseline-v10-'+label);gold=B/('conker/build/'+SOURCE+'.o');assert old.read_bytes()==gold.read_bytes()
        reference=assemble(emit(BASE,generic,{FN:ORIGINAL}),'reference-v10-'+label);selected=assemble(emit(RAW,generic),'selected-v10-'+label);assert reference.read_bytes()==selected.read_bytes();assert same_functions(old,selected,(FN,))==5 and normalized_pools(old)==normalized_pools(selected)
        text,fns,allrefs=parse_object(selected);resolved=struct.pack('>%dI'%(len(text)//4),*bound_blob(text,allrefs,SYMBOLS));assert resolved==rom[0x71240:0x71770]
        assert fns[FN]['size']==540 and len(text)==1328
        outputs[label]=dict(SHA256=sha(selected),whole_owner_independent_original_substitution_equal=True,whole_resolved_owner_ROM_equal=True,other_functions_fixed=5)
    assert(O/'selected-v10-generic.o').read_bytes()==(O/'selected-v10-generated.o').read_bytes()
    links=0
    for j,address in enumerate((0x10026530,0x15200000,0x15207F80,0x15208000)):
        anchors={'sqrtf':address};linked={}
        for label,obj in(('original',ORIGINAL),('raw',RAW),('generic',O/'selected-v10-generic.o'),('generated',O/'selected-v10-generated.o')):
            txt,fns,rs=parse_object(obj);code,missing=emit_function(txt,fns[FN],rs,FN,anchors);assert not missing;ob=assemble(code,'link-v10-%d-%s'%(j,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf');ld.write_text('SECTIONS { . = 0x150440A0; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\nsqrtf = 0x%X;\n'%address)
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);ld.with_suffix('.link.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            linked[label]=sections(elf)['.text'][1][:540];assert linked[label]==struct.pack('>135I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert len(set(linked.values()))==1
    controls=[]
    mutants=[('wrong-frame',data[:3]+bytes([data[3]^8])+data[4:],refs),('extra-alignment-as-body',data+bytes(4),refs),('body-overflows-slot',data+bytes(8),refs)]
    for offset in refs:mutants.append(('wrong-sqrt-binding-'+str(offset),data,{k:([('R_MIPS_26','sinf')]if k==offset else v)for k,v in refs.items()}))
    for name,blob,rs in mutants:
        obj=assemble(assembly(blob,rs,FN),'control-v10-'+name)
        for label,generic in(('generic',True),('generated',False)):
            try:bad=assemble(emit(BASE,generic,{FN:obj}),'bad-v10-'+name+'-'+label)
            except ValueError:reason='slot overflow rejected'
            else:assert bad.read_bytes()!=(O/('reference-v10-'+label+'.o')).read_bytes();reason='independent whole object rejects changed code, binding or function size'
            controls.append(dict(name=name,padder=label,reason=reason))
    assert sha(C/'retail_word_patches.us.csv')==sha(GUARDS)and not any(r['filename']==OWNER for r in csv.DictReader(GUARDS.open()))
    row=dict(passed=True,direct_unmodified_C_words=135,retail_slot_words=136,alignment_words=1,raw_frame=72,retail_frame=72,raw_original_payload_and_relocations_literal_equal=True,whole_owner_functions=6,unchanged_neighbors=5,pools_fixed=True,guard_rows_added=0,insertions=0,omissions=0,profile_changes=0,guard_manifest_unchanged=True,both_padders_and_independent_original_reference_whole_equal=True,alternate_layout_fixture_only_not_production_ASM=True,original_and_selected_incidental_GP2_FP1_transparent=True,GNU_rebased_links=links,root_external_bindings=1,root_relocation_records=3,effective_object_controls=controls,outputs=outputs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_object_controls'}),flush=True)

if __name__=='__main__':main()
