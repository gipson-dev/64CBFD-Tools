"""Qualify the twelve-function owner and the exact natural root at rebased addresses."""
from tools.experiments.game_particle_preset_150b648c_match import *
from tools import pad_c_object as pc,pad_generated_object as pg
from tools.tests.game_owner_pool import sections
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.alternative_source_draft_word_screen import emit_function
RAW=O/'candidate-v11-owner.o';BASE=O/'baseline-v4-owner.o';ORIGINAL=O/'original-reference-v15b.o';ASM=B/'conker/asm/E2DA0.s';GUARDS=B/'conker/retail_word_patches.us.csv'
def assemble(text,label):
    p=O/(label+'.s');obj=p.with_suffix('.o');assert not p.exists()and not obj.exists();p.write_text(text)
    cmd=list(json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);cmd[cmd.index('-o')+1]=relative(obj);cmd[-1]=relative(p)
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr);return obj
def emit(obj,generic,overrides=None):
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS,function_objects=overrides)
    return pg.emit_padded_assembly(obj,ASM,filename=OWNER,word_patches_path=GUARDS,function_objects=overrides)
def main():
    dest=O/'objects-v15b.json';assert not dest.exists()
    for n in('baseline-qualified-v4','interface-v12','owner-sdk-v14','model-v13'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    data,refs=payload(RAW,FN);assert len(data)==592 and struct.pack('>148I',*bound_blob(data,refs,SYMBOLS))==(O/'original-target.bin').read_bytes()
    text=(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN);assert assemble(text,'original-reference-v15b')==ORIGINAL and payload(ORIGINAL,FN)==(data,refs)
    assert len(parse_object(RAW)[1])==12 and same_functions(RAW,BASE,(FN,))==11 and normalized_pools(RAW)==normalized_pools(BASE)
    outputs={};rom=(R/'conker/conker.us.bin').read_bytes()
    for label,generic in(('generic',True),('generated',False)):
        old=assemble(emit(BASE,generic),'baseline-v15b-'+label);assert old.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(BASE,generic,{FN:ORIGINAL}),'reference-v15b-'+label);selected=assemble(emit(RAW,generic),'selected-v15b-'+label);assert reference.read_bytes()==selected.read_bytes()
        assert same_functions(selected,old,(FN,))==11 and normalized_pools(selected)==normalized_pools(old)
        code,fns,rs=parse_object(selected);assert fns[FN]['size']==592
        assert struct.pack('>148I',*bound_blob(*payload(selected,FN),SYMBOLS))==rom[0xE393C:0xE3B8C]
        outputs[label]=dict(SHA256=sha(selected),whole_original_substitution_equal=True,all592_root_ROM_bytes_equal=True,other11_functions_fixed=True)
    assert(O/'selected-v15b-generic.o').read_bytes()==(O/'selected-v15b-generated.o').read_bytes()
    names=sorted({n for rr in refs.values()for _,n in rr});assert len(names)==16,names;links=0
    for j,low in enumerate((0,0x7F80,0x8000,0xFF80)):
        anchors={n:(0x15400000 if n.startswith('func_')else 0x80400000)+i*0x10000+low for i,n in enumerate(names)};linked=[]
        for label,obj in(('original',ORIGINAL),('raw',RAW),('generic',O/'selected-v15b-generic.o'),('generated',O/'selected-v15b-generated.o')):
            code,fns,rs=parse_object(obj);source,missing=emit_function(code,fns[FN],rs,FN,anchors);assert not missing
            ob=assemble(source,'link-v15b-%d-%s'%(j,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf')
            ld.write_text('SECTIONS { . = 0x150B648C; .text : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\n'+'\n'.join('%s = 0x%X;'%(n,v)for n,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);ld.with_suffix('.link.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            found=[r for _,n,r,_ in symbol_rows(elf.read_bytes())if n==FN];assert len(found)==1 and found[0][1]==0x150B648C
            result=sections(elf)['.text'][1][:592];assert result==struct.pack('>148I',*bound_blob(*payload(obj,FN),anchors));linked.append(result);links+=1
        assert len(set(linked))==1
    mutants=[('changed-code',data[:11]+bytes([data[11]^1])+data[12:],refs),('wrong-frame',struct.pack('>I',0x27BDFF88)+data[4:],refs),('truncated-body',data[:-4],refs),('slot-overflow',data+bytes(4),refs)]
    for n in names:mutants.append(('wrong-binding-'+n,data,{at:[(kind,name+'1'if name==n else name)for kind,name in rr]for at,rr in refs.items()}))
    controls=[]
    for name,body,rs in mutants:
        ob=assemble(assembly(body,rs,FN),'control-v15b-'+name)
        for label,generic in(('generic',True),('generated',False)):
            try:bad=assemble(emit(BASE,generic,{FN:ob}),'bad-v15b-'+name+'-'+label)
            except ValueError:reason='padder rejects'
            else:assert bad.read_bytes()!=(O/('reference-v15b-'+label+'.o')).read_bytes();reason='independent complete object rejects code/frame/binding/size'
            controls.append(dict(name=name,padder=label,reason=reason))
    guards=[r for r in csv.DictReader(GUARDS.open())if r['filename']==OWNER];assert len(guards)==123 and not any(r['function']==FN for r in guards)
    assert sha(C/'retail_word_patches.us.csv')==sha(GUARDS)
    row=dict(passed=True,direct_unmodified_C_words=148,retail_slot_words=148,alignment_words=0,raw_frame=112,retail_frame=112,raw_original_unbound_payload_and_all_relocations_literal_equal=True,whole_owner_functions=12,unchanged_raw_and_padded_neighbors=11,pools_fixed=True,guard_rows_added=0,prior_owner_guards_preserved=123,insertions=0,omissions=0,profile_changes=0,guard_manifest_unchanged=True,both_padders_and_independent_original_reference_whole_equal=True,GNU_exact_root_VA_links=links,root_external_bindings=len(names),root_relocation_records=sum(map(len,refs.values())),effective_object_controls=controls,outputs=outputs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n')
    selected=dict(passed=True,source_SHA256=sha(O/'candidate-v11.c'),raw_words=148,retail_words=148,slot_words=148,frame=112,direct_words=148,guards=0,raw_original_payload_and_bindings_independent_GNU_equal=True,whole_owner_substitution_and_all11_neighbors_equal=True,source_installed=False,new_matching_credit=0)
    (O/'selected-source-v11.json').write_text(json.dumps(selected,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_object_controls'}),flush=True)
if __name__=='__main__':main()
