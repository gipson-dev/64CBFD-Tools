"""Whole natural owner, independent original, exact-address GNU links and controls."""
from tools.experiments.game_white_view_overlay_15172f70_match import *
from tools import pad_c_object as pc,pad_generated_object as pg
from tools.tests.game_owner_pool import sections
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.alternative_source_draft_word_screen import emit_function
RAW=O/'candidate-v7-owner.o';BASE=O/'baseline-v4-owner.o';ORIGINAL=O/'original-reference-v10.o';ASM=B/'conker/asm/1A0420.s';GUARDS=B/'conker/retail_word_patches.us.csv'
def assemble(text,label):
    p=O/(label+'.s');obj=p.with_suffix('.o');assert not p.exists()and not obj.exists();p.write_text(text)
    cmd=list(json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);cmd[cmd.index('-o')+1]=relative(obj);cmd[-1]=relative(p)
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr);return obj
def emit(obj,generic,overrides=None):
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS,function_objects=overrides)
    return pg.emit_padded_assembly(obj,ASM,filename=OWNER,word_patches_path=GUARDS,function_objects=overrides)
def main():
    dest=O/'objects-v10.json';assert not dest.exists()
    for n in('baseline-qualified-v4','owner-sdk-v9','model-v8'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    data,refs=payload(RAW,FN);assert len(data)==876 and struct.pack('>219I',*bound_blob(data,refs,SYMBOLS))==(O/'original-target.bin').read_bytes()
    text=(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN);assert assemble(text,'original-reference-v10')==ORIGINAL and payload(ORIGINAL,FN)==(data,refs)
    assert len(parse_object(RAW)[1])==1 and normalized_pools(RAW)==normalized_pools(BASE)
    assert not any((w>>21&31)==29 and w>>26 in(8,9,32,33,35,36,37,40,41,43,49,53,57,61)for w in bound_blob(data,refs,SYMBOLS))
    outputs={};rom=(R/'conker/conker.us.bin').read_bytes()
    for label,generic in(('generic',True),('generated',False)):
        old=assemble(emit(BASE,generic),'baseline-v10-'+label);assert old.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(BASE,generic,{FN:ORIGINAL}),'reference-v10-'+label);selected=assemble(emit(RAW,generic),'selected-v10-'+label);assert reference.read_bytes()==selected.read_bytes()
        code,fns,rs=parse_object(selected);assert len(code)==880 and fns[FN]['size']==876
        resolved=struct.pack('>220I',*bound_blob(code,rs,SYMBOLS));assert resolved==rom[0x1A0420:0x1A0790]
        assert normalized_pools(selected)==normalized_pools(old)
        outputs[label]=dict(SHA256=sha(selected),whole_original_substitution_equal=True,all880_owner_ROM_bytes_equal=True)
    assert(O/'selected-v10-generic.o').read_bytes()==(O/'selected-v10-generated.o').read_bytes()
    names=sorted({n for rr in refs.values()for _,n in rr});assert names==['D_800BE628','D_800DD2D0'];links=0
    for j,low in enumerate((0,0x7F80,0x8000,0xFF80)):
        anchors={n:0x80400000+i*0x10000+low for i,n in enumerate(names)};linked=[]
        for label,obj in(('original',ORIGINAL),('raw',RAW),('generic',O/'selected-v10-generic.o'),('generated',O/'selected-v10-generated.o')):
            code,fns,rs=parse_object(obj);source,missing=emit_function(code,fns[FN],rs,FN,anchors);assert not missing
            ob=assemble(source,'link-v10-%d-%s'%(j,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf')
            ld.write_text('SECTIONS { . = 0x15172F70; .text : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\n'+'\n'.join('%s = 0x%X;'%(n,v)for n,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);ld.with_suffix('.link.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            found=[r for _,n,r,_ in symbol_rows(elf.read_bytes())if n==FN];assert len(found)==1 and found[0][1]==0x15172F70
            result=sections(elf)['.text'][1][:876];assert result==struct.pack('>219I',*bound_blob(*payload(obj,FN),anchors));linked.append(result);links+=1
        assert len(set(linked))==1
    controls=[];mutants=[('changed-code',data[:11]+bytes([data[11]^1])+data[12:],refs),('alignment-as-body',data+bytes(4),refs),('slot-overflow',data+bytes(8),refs)]
    for n in names:mutants.append(('wrong-binding-'+n,data,{at:[(kind,name+'1'if name==n else name)for kind,name in rr]for at,rr in refs.items()}))
    for name,body,rs in mutants:
        ob=assemble(assembly(body,rs,FN),'control-v10-'+name)
        for label,generic in(('generic',True),('generated',False)):
            try:bad=assemble(emit(BASE,generic,{FN:ob}),'bad-v10-'+name+'-'+label)
            except ValueError:reason='padder rejects'
            else:assert bad.read_bytes()!=(O/('reference-v10-'+label+'.o')).read_bytes();reason='independent whole object rejects code/binding/size'
            controls.append(dict(name=name,padder=label,reason=reason))
    assert sha(C/'retail_word_patches.us.csv')==sha(GUARDS)and not any(r['filename']==OWNER for r in csv.DictReader(GUARDS.open()))
    row=dict(passed=True,direct_unmodified_C_words=219,retail_slot_words=220,alignment_words=1,raw_frame=0,retail_frame=0,no_SP_memory_operations=True,raw_original_unbound_payload_and_relocations_literal_equal=True,whole_owner_functions=1,unchanged_neighbors=0,pools_fixed=True,guard_rows_added=0,insertions=0,omissions=0,profile_changes=0,guard_manifest_unchanged=True,both_padders_and_independent_original_reference_whole_equal=True,actual_retail_ASM_unchanged=True,GNU_exact_callback_VA_links=links,root_external_bindings=len(names),root_relocation_records=sum(map(len,refs.values())),effective_object_controls=controls,outputs=outputs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n')
    selected=dict(passed=True,source_SHA256=sha(O/'candidate-v7.c'),raw_words=219,retail_words=219,slot_words=220,frame=0,direct_words=219,guards=0,raw_original_payload_and_bindings_independent_GNU_equal=True,whole_owner_and_padded_alignment_equal=True,source_installed=False,new_matching_credit=0)
    (O/'selected-source-v7.json').write_text(json.dumps(selected,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_object_controls'}),flush=True)
if __name__=='__main__':main()
