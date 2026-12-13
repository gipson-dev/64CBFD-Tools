"""Both owner padders, original substitution, constrained GNU rebases and guards."""
from tools.experiments.game_view_channels_150e1860_match import *
from tools.tests.game_view_channels_150e1860_match_schedule import assemble,certificate,RAW
from tools import pad_c_object as pc,pad_generated_object as pg
from tools.tests.game_owner_pool import sections
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.alternative_source_draft_word_screen import emit_function
BASE=O/'baseline-v4-owner.o';ORIGINAL=O/'original-reference-v11.o'
ASM=B/'conker/asm/10ED10.s';GUARDS=O/'proposed-retail-word-patches-v11.csv';OLD=B/'conker/retail_word_patches.us.csv'

def emit(obj,generic,overrides=None,old=False):
    guards=OLD if old else GUARDS
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=overrides)
    return pg.emit_padded_assembly(obj,ASM,filename=OWNER,word_patches_path=guards,function_objects=overrides)

def main():
    dest=O/'objects-v14.json';assert not dest.exists()
    for n in('interface-v12','model-v13','schedule-v11'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    data,refs=payload(RAW,FN);gold,gr=payload(ORIGINAL,FN)
    assert len(data)==len(gold)==588 and len(parse_object(RAW)[1])==1
    certificate(bound_blob(data,refs,SYMBOLS),bound_blob(gold,gr,SYMBOLS))
    assert normalized_pools(RAW)==normalized_pools(BASE)
    outputs={}
    for label,generic in(('generic',True),('generated',False)):
        before=assemble(emit(BASE,generic,old=True),'baseline-v14-'+label)
        assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        original=assemble(emit(BASE,generic,{FN:ORIGINAL},old=True),'reference-v14-'+label)
        selected=assemble(emit(RAW,generic),'selected-v14-'+label)
        override=assemble(emit(BASE,generic,{FN:RAW}),'override-v14-'+label)
        assert selected.read_bytes()==original.read_bytes()==override.read_bytes()
        assert normalized_pools(selected)==normalized_pools(before)
        code,functions,relocations=parse_object(selected)
        assert functions[FN]['size']==588
        assert struct.pack('>147I',*bound_blob(*payload(selected,FN),SYMBOLS))==(O/'original-target.bin').read_bytes()
        text=sections(selected)['.text'][1]
        assert len(text)==592 and text[-4:]==bytes(4)
        outputs[label]=dict(SHA256=sha(selected),independent_whole_original_substitution_equal=True)
    assert(O/'selected-v14-generic.o').read_bytes()==(O/'selected-v14-generated.o').read_bytes()
    names=sorted({n for rs in(refs,gr)for rr in rs.values()for _,n in rr});links=0
    for j,low in enumerate((0,0x7F80,0x8000,0xFF80)):
        anchors={n:(0x15400000 if n.startswith('func_')else 0x80400000)+i*0x10000+low for i,n in enumerate(names)}
        anchors['D_800889E0']=anchors['D_800889D0']+16
        linked=[]
        for label,obj in(('original',ORIGINAL),('raw',RAW),('generic',O/'selected-v14-generic.o'),('generated',O/'selected-v14-generated.o')):
            code,functions,rs=parse_object(obj);text,missing=emit_function(code,functions[FN],rs,FN,anchors);assert not missing
            ob=assemble(text,'link-v14-%d-%s'%(j,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf')
            ld.write_text('SECTIONS { . = 0x150E1860; .text : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\n'+'\n'.join('%s = 0x%X;'%(n,v)for n,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);ld.with_suffix('.link.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            found=[r for _,n,r,_ in symbol_rows(elf.read_bytes())if n==FN];assert len(found)==1 and found[0][1]==0x150E1860
            result=sections(elf)['.text'][1][:588];assert result==struct.pack('>147I',*bound_blob(*payload(obj,FN),anchors));linked.append(result);links+=1
        assert linked[0]==linked[2]==linked[3]
        certificate(tuple(struct.unpack('>147I',linked[1])),tuple(struct.unpack('>147I',linked[0])))
    guard_rows=[r for r in csv.DictReader(GUARDS.open())if r['filename']==OWNER];assert len(guard_rows)==17
    controls=[]
    mutants=[('frame',struct.pack('>I',0x27BDFF90)+data[4:],refs),('code',data[:11]+bytes([data[11]^1])+data[12:],refs),('truncate',data[:-4],refs),('overflow',data+bytes(8),refs)]
    for name in names:
        if any(n==name for rr in refs.values()for _,n in rr):
            mutants.append(('binding-'+name,data,{at:[(k,n+'1'if n==name else n)for k,n in rr]for at,rr in refs.items()}))
    for name,body,rs in mutants:
        ob=assemble(assembly(body,rs,FN),'control-v14-'+name)
        for label,generic in(('generic',True),('generated',False)):
            try:bad=assemble(emit(BASE,generic,{FN:ob}),'bad-v14-'+name+'-'+label)
            except ValueError:reason='padder rejects'
            else:assert bad.read_bytes()!=(O/('reference-v14-'+label+'.o')).read_bytes();reason='literal original object rejects'
            controls.append(dict(name=name,padder=label,reason=reason))
    stale=[]
    for row in guard_rows:
        at=int(row['offset'],0);body=data[:at]+struct.pack('>I',struct.unpack_from('>I',data,at)[0]^1)+data[at+4:]
        ob=assemble(assembly(body,refs,FN),'stale-v14-%X'%at)
        for label,generic in(('generic',True),('generated',False)):
            try:emit(BASE,generic,{FN:ob})
            except ValueError:stale.append(dict(offset=at,padder=label))
            else:raise AssertionError(('stale guard accepted',row,label))
    old=OLD.read_bytes();assert GUARDS.read_bytes().startswith(old)and(C/'retail_word_patches.us.csv').read_bytes()==old
    row=dict(passed=True,body_words=147,slot_words=148,alignment_words=1,frame=104,direct_words=131,guard_rows=17,instruction_change_rows=16,additional_end_binding_row=1,prior_guard_bytes_preserved=True,whole_owner_functions=1,pools_unchanged=True,both_padders_original_substitution_equal=True,outputs=outputs,GNU_exact_VA_links=links,external_bindings=len(names),array_end_relation_preserved_in_all_rebases=True,independent_HI16_carry_layouts=4,object_controls=controls,effective_stale_guard_controls=stale,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k not in('object_controls','effective_stale_guard_controls')}),flush=True)
    selected=dict(passed=True,source='candidate-v7-0-implicit.c',source_SHA256=sha(O/'candidate-v7-0-implicit.c'),raw_owner_SHA256=sha(RAW),padded_SHA256=sha(O/'selected-v14-generated.o'),raw_words=147,retail_slot_words=148,frame=104,direct_words=131,guard_rows=17,insertions=0,omissions=0,source_installed=False,new_matching_credit=0)
    (O/'selected-source-v14.json').write_text(json.dumps(selected,indent=2)+'\n')

if __name__=='__main__':main()
