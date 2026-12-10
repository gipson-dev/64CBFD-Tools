"""Normalize measured frame/homes and call scheduling; restore one retail NOP."""
from tools.experiments.game_randomized_model_burst_15152190_match import *
import io
from collections import Counter
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import restore_labels
def assemble(text,label):
    source,obj=O/(label+'.s'),O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    return obj
def emit(path,kind,guards,overrides=None):
    kw=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides or{})
    return pg.emit_padded_assembly(path,B/'conker/asm/17CAF0.s',**kw)if kind=='generated'else restore_labels(pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',**kw),B/'conker/asm/17CAF0.s')
def mapped(i):return i if i<=176 else i+1
def stack_word(word):
    op,rs,rt,off=word>>26,word>>21&31,word>>16&31,word&65535
    if op==9 and rs==rt==29:
        assert off in(0xff08,248);return(word&~65535)|(0xff10 if off==0xff08 else 240)
    if rs==29 and op in(9,32,33,35,36,37,40,41,43,49,53,57,61):
        if off>=248:off-=8
        elif 0x7c<=off<=0xf4:off-=12
        return(word&~65535)|off
    return word
def swap_multiply(word):return(word&~((31<<16)|(31<<11)))|((word>>16&31)<<11)|((word>>11&31)<<16)
def main():
    dest=O/'selection-v11.json';assert not dest.exists()
    for n in('baseline-qualified-v2','inventory-v3','neighbors-v8'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v9')
    raw=O/'candidate-v10-owner.o';a,refs=payload(raw,FN);b,tr=payload(original,FN);assert len(a)==908 and len(b)==912
    x,y=struct.unpack('>227I',a),struct.unpack('>228I',b)
    bound,truth=tuple(bound_blob(a,refs,SYMBOLS)),tuple(bound_blob(b,tr,SYMBOLS))
    assert truth==struct.unpack('>228I',(O/'original-target.bin').read_bytes())and(bound[0],truth[0])==(0x27bdff08,0x27bdff10)
    normalized=list(map(stack_word,bound));commutations=[];branch_maps=[]
    for i,word in enumerate(normalized):
        if i in(175,176)or 197<=i<=208:continue
        target=truth[mapped(i)]
        if word==target:continue
        if word>>26==17 and word>>21&31==16 and word&63==2 and swap_multiply(word)==target:
            commutations.append(i);continue
        if word>>26 in(1,4,5,6,7,20,21,22,23):
            offset=((word&65535)^32768)-32768;old_target=i+1+offset
            expected=(word&~65535)|((mapped(old_target)-mapped(i)-1)&65535)
            assert expected==target,(i,hex(word),hex(target),hex(expected));branch_maps.append(i);continue
        raise AssertionError(('Unclassified change',i,hex(word),hex(target)))
    assert len(commutations)==4
    assert normalized[175]==truth[176]and refs.get(700)==tr.get(704)
    assert normalized[176]==truth[175]and not refs.get(704)and not tr.get(700)and truth[177]==0
    token=lambda words,bindings,i:(words[i],tuple(bindings.get(4*i,())))
    assert Counter(token(normalized,refs,i)for i in range(197,209))==Counter(token(truth,tr,j)for j in range(198,210))
    baseline=O/'baseline-v2-owner.o';_,functions,_=parse_object(baseline);neighbors=[n for n in functions if n!=FN];assert len(neighbors)==40
    for n in neighbors:assert payload(baseline,n)==payload(raw,n),n
    assert normalized_pools(baseline)==normalized_pools(raw)
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));out=io.StringIO(newline='')
    writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n');rows=[]
    for i in range(227):
        j=mapped(i);oldrefs=refs.get(4*i,[]);newrefs=tr.get(4*j,[])
        if x[i]==y[j]and oldrefs==newrefs and i!=176:continue
        row=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(x[i]),replacement=hex(y[j]),
            expected_relocations=';'.join(k+':'+n for k,n in oldrefs)or'-',replacement_relocations=';'.join(k+':'+n for k,n in newrefs)or'-',
            note='Normalize burst frame, real descriptor home, four commutative FP operands and closed call scheduling; restore the measured retail delay-slot NOP',
            insert_after='0x00000000'if i==176 else'',insert_after_relocations='-'if i==176 else'',omit='false')
        writer.writerow(row);rows.append(row)
    guards=O/'selected-guards-v9.csv';assert not guards.exists();guards.write_bytes(head+out.getvalue().encode());(O/'guard-suffix-v9.csv').write_bytes(out.getvalue().encode())
    routes={}
    for kind in('generated','generic'):
        before=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv'),'baseline-v9-'+kind)
        assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv',{FN:original}),'original-substitution-v9-'+kind)
        selected=assemble(emit(raw,kind,guards),'selected-v11-'+kind)
        assert selected.read_bytes()==reference.read_bytes()and payload(selected,FN)==(b,tr)
        assert same_functions(before,selected,(FN,))==40 and normalized_pools(before)==normalized_pools(selected)
        routes[kind]=dict(object=selected.name,SHA256=sha(selected))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    result=dict(passed=True,selected_source='candidate-v10.c',raw_words=227,retail_words=228,raw_frame=248,retail_frame=240,
        direct_positional_bound_words=sum(u==v for u,v in zip(bound,truth)),expected_word_rows=len(rows),insertions=1,inserted_words=[0],omissions=0,
        inserted_NOP_emitted_index=177,guarded_parent_raw_index=176,reordered_position_store_and_integer_RNG_call_indices=[175,176],
        closed_factory_call_preparation_raw_indices=[197,208],commutative_FP_multiply_indices=commutations,branch_count_shift_indices=branch_maps,
        all_other_changes_measured_SP_frame_argument_or_descriptor_homes=True,
        raw_entry_homes=dict(descriptor=-124,savedRA=-156),retail_entry_homes=dict(descriptor=-128,savedRA=-148),
        all_saved_GPR_FPR_slots_and_instruction_lifetimes_fixed=True,no_padding_locals_register_hints_or_new_profile=True,
        all40_neighbors417_prior_guards_and_pools_fixed=True,whole_owner_equals_original_substitution=True,routes=routes,
        ABI_guest_native_callers_providers_fault_prefix_and_image_gates_still_required=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
