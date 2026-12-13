"""Qualify the twelve-function owner and the exact natural root at rebased addresses."""
from tools.experiments.game_segment_emitter_150b6110_match import *
from tools import pad_c_object as pc,pad_generated_object as pg
from tools.tests.game_owner_pool import sections
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.alternative_source_draft_word_screen import emit_function
RAW=O/'candidate-v28-owner.o';BASE=O/'baseline-v4-owner.o';ORIGINAL=O/'original-reference-v44.o';ASM=B/'conker/asm/E2DA0.s';GUARDS=O/'proposed-retail-word-patches-v41.csv';OLD_GUARDS=B/'conker/retail_word_patches.us.csv'
def assemble(text,label):
    p=O/(label+'.s');obj=p.with_suffix('.o');assert not p.exists()and not obj.exists();p.write_text(text)
    cmd=list(json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);cmd[cmd.index('-o')+1]=relative(obj);cmd[-1]=relative(p)
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr);return obj
def emit(obj,generic,overrides=None,old_guards=False):
    selected_guards=OLD_GUARDS if old_guards else GUARDS
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=selected_guards,function_objects=overrides)
    return pg.emit_padded_assembly(obj,ASM,filename=OWNER,word_patches_path=selected_guards,function_objects=overrides)
def main():
    dest=O/'objects-v44.json';assert not dest.exists()
    for n in('baseline-qualified-v4','interface-v36','owner-sdk-v43b','model-v42b','schedule-v41'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    data,refs=payload(RAW,FN);assert len(data)==832
    from tools.tests.game_segment_emitter_150b6110_match_schedule import certificate
    certificate(tuple(bound_blob(data,refs,SYMBOLS)),struct.unpack('>208I',(O/'original-target.bin').read_bytes()),refs)
    text=(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN);assert assemble(text,'original-reference-v44')==ORIGINAL
    assert struct.pack('>208I',*bound_blob(*payload(ORIGINAL,FN),SYMBOLS))==(O/'original-target.bin').read_bytes()
    assert len(parse_object(RAW)[1])==12 and same_functions(RAW,BASE,(FN,))==11 and normalized_pools(RAW)==normalized_pools(BASE)
    outputs={};rom=(R/'conker/conker.us.bin').read_bytes()
    for label,generic in(('generic',True),('generated',False)):
        old=assemble(emit(BASE,generic,old_guards=True),'baseline-v44-'+label);assert old.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(BASE,generic,{FN:ORIGINAL},old_guards=True),'reference-v44-'+label);selected=assemble(emit(RAW,generic),'selected-v44-'+label);assert reference.read_bytes()==selected.read_bytes()
        positive=assemble(emit(BASE,generic,{FN:RAW}),'override-positive-v44-'+label);assert positive.read_bytes()==selected.read_bytes()
        assert same_functions(selected,old,(FN,))==11 and normalized_pools(selected)==normalized_pools(old)
        code,fns,rs=parse_object(selected);assert fns[FN]['size']==832
        assert struct.pack('>208I',*bound_blob(*payload(selected,FN),SYMBOLS))==rom[0xE35C0:0xE3900]
        outputs[label]=dict(SHA256=sha(selected),whole_original_substitution_equal=True,all832_root_ROM_bytes_equal=True,other11_functions_fixed=True)
    assert(O/'selected-v44-generic.o').read_bytes()==(O/'selected-v44-generated.o').read_bytes()
    names=sorted({n for rr in refs.values()for _,n in rr});assert names;links=0
    for j,low in enumerate((0,0x7F80,0x8000,0xFF80)):
        anchors={n:(0x15400000 if n.startswith('func_')else 0x80400000)+i*0x10000+low for i,n in enumerate(names)};linked=[]
        for label,obj in(('original',ORIGINAL),('raw',RAW),('generic',O/'selected-v44-generic.o'),('generated',O/'selected-v44-generated.o')):
            code,fns,rs=parse_object(obj);source,missing=emit_function(code,fns[FN],rs,FN,anchors);assert not missing
            ob=assemble(source,'link-v44-%d-%s'%(j,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf')
            ld.write_text('SECTIONS { . = 0x150B6110; .text : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\n'+'\n'.join('%s = 0x%X;'%(n,v)for n,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);ld.with_suffix('.link.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            found=[r for _,n,r,_ in symbol_rows(elf.read_bytes())if n==FN];assert len(found)==1 and found[0][1]==0x150B6110
            result=sections(elf)['.text'][1][:832];assert result==struct.pack('>208I',*bound_blob(*payload(obj,FN),anchors));linked.append(result);links+=1
        assert linked[0]==linked[2]==linked[3]
        certificate(tuple(struct.unpack('>208I',linked[1])),tuple(struct.unpack('>208I',linked[0])),refs)
    mutants=[('changed-code',data[:11]+bytes([data[11]^1])+data[12:],refs),('wrong-frame',struct.pack('>I',0x27BDFF88)+data[4:],refs),('truncated-body',data[:-4],refs),('slot-overflow',data+bytes(4),refs)]
    for n in names:mutants.append(('wrong-binding-'+n,data,{at:[(kind,name+'1'if name==n else name)for kind,name in rr]for at,rr in refs.items()}))
    controls=[]
    for name,body,rs in mutants:
        ob=assemble(assembly(body,rs,FN),'control-v44-'+name)
        for label,generic in(('generic',True),('generated',False)):
            try:bad=assemble(emit(BASE,generic,{FN:ob}),'bad-v44-'+name+'-'+label)
            except ValueError:reason='padder rejects'
            else:assert bad.read_bytes()!=(O/('reference-v44-'+label+'.o')).read_bytes();reason='independent complete object rejects code/frame/binding/size'
            controls.append(dict(name=name,padder=label,reason=reason))
    guards=[r for r in csv.DictReader(GUARDS.open())if r['filename']==OWNER];assert len(guards)==136 and sum(r['function']==FN for r in guards)==13
    assert sha(C/'retail_word_patches.us.csv')==sha(OLD_GUARDS)
    row=dict(passed=True,direct_unmodified_C_words=195,retail_slot_words=208,alignment_words=0,raw_frame=200,retail_frame=200,raw_original_only13_disjoint_private_store_order_differences=True,whole_owner_functions=12,unchanged_raw_and_padded_neighbors=11,pools_fixed=True,guard_rows_added=13,prior_owner_guards_preserved=123,insertions=0,omissions=0,profile_changes=0,only13_new_guard_rows=True,both_padders_and_independent_original_reference_whole_equal=True,GNU_exact_root_VA_links=links,root_external_bindings=len(names),root_relocation_records=sum(map(len,refs.values())),effective_object_controls=controls,outputs=outputs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n')
    selected=dict(passed=True,source_SHA256=sha(O/'candidate-v28.c'),raw_words=208,retail_words=208,slot_words=208,frame=200,direct_words=195,guards=13,normalized_original_payload_and_bindings_independent_GNU_equal=True,whole_owner_substitution_and_all11_neighbors_equal=True,source_installed=False,new_matching_credit=0)
    (O/'selected-source-v28.json').write_text(json.dumps(selected,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_object_controls'}),flush=True)
if __name__=='__main__':main()
