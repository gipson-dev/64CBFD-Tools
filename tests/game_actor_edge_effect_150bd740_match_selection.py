"""Normalize only the measured private frame, actual homes and integer schedule."""
from tools.experiments.game_actor_edge_effect_150bd740_match import *
import io
from collections import Counter
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import restore_labels
def assemble(text,label):
    source,obj=O/(label+'.s'),O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj
def emit(path,kind,guards,overrides=None):
    options=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides or{})
    return pg.emit_padded_assembly(path,B/'conker/asm/E8C10.s',**options)if kind=='generated'else restore_labels(pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',**options),B/'conker/asm/E8C10.s')
def main():
    dest=O/'selection-v12.json';assert not dest.exists()
    for n in ('baseline-qualified-v2','inventory-v7'):assert json.loads((O/(n+'.json')).read_bytes())['passed']
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v12')
    raw=O/'candidate-v24-owner.o';a,refs=payload(raw,FN);b,tr=payload(original,FN)
    x,y=struct.unpack('>133I',a),struct.unpack('>133I',b)
    bound,truth=tuple(bound_blob(a,refs,SYMBOLS)),tuple(bound_blob(b,tr,SYMBOLS))
    assert truth==struct.unpack('>133I',(O/'original-target.bin').read_bytes())
    assert Counter(pair for values in refs.values() for pair in values)==Counter(pair for values in tr.values() for pair in values)
    assert bound[0]==0x27bdfee0 and truth[0]==0x27bdfec8
    fp=lambda w:w>>26 in (17,49,57)
    assert [i for i,w in enumerate(bound)if fp(w)]==[i for i,w in enumerate(truth)if fp(w)]
    mapped_fp_memory=[]
    for i,(u,v)in enumerate(zip(bound,truth)):
        if not fp(u):continue
        if u>>26 in (49,57)and u>>21&31==29:
            old,new=u&65535,v&65535
            if old in (16,20,24,36):assert u==v
            else:
                assert old>=120 and (u&0xffff0000)==(v&0xffff0000)
                adjustment=20 if 120<=old<=140 else 24
                assert new==old+adjustment,(i,old,new)
                mapped_fp_memory.append(dict(index=i,raw_SP=old,retail_SP=new))
        else:assert u==v,(i,hex(u),hex(v))
    baseline=O/'baseline-v2-owner.o';_,functions,_=parse_object(baseline);neighbors=[n for n in functions if n!=FN];assert len(neighbors)==8
    for n in neighbors:assert payload(baseline,n)==payload(raw,n),n
    assert normalized_pools(baseline)==normalized_pools(raw)
    (O/'neighbor-screen-v12.json').write_text(json.dumps(dict(passed=True,neighbors=neighbors,raw_words_bindings_and_pools_unchanged=True),indent=2)+'\n')
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())))
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n');rows=[]
    spec=lambda rr:';'.join(k+':'+n for k,n in rr)or'-'
    for i,(u,v)in enumerate(zip(x,y)):
        if(u,refs.get(4*i,[]))==(v,tr.get(4*i,[])):continue
        row=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(u),replacement=hex(v),expected_relocations=spec(refs.get(4*i,[])),replacement_relocations=spec(tr.get(4*i,[])),
            note='Normalize edge-effect private frame, real array/direction homes and integer schedule; preserve every FP operation and memory order',insert_after='',insert_after_relocations='',omit='false')
        writer.writerow(row);rows.append(row)
    guards=O/'selected-guards-v12.csv';assert not guards.exists();guards.write_bytes(head+out.getvalue().encode());(O/'guard-suffix-v12.csv').write_bytes(out.getvalue().encode())
    routes={}
    for kind in ('generated','generic'):
        before=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv'),'baseline-v12-'+kind)
        assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv',{FN:original}),'original-substitution-v12-'+kind)
        selected=assemble(emit(raw,kind,guards),'selected-v12-'+kind)
        assert selected.read_bytes()==reference.read_bytes()and payload(selected,FN)==(b,tr)
        assert same_functions(before,selected,(FN,))==8 and normalized_pools(before)==normalized_pools(selected)
        routes[kind]=dict(object=selected.name,SHA256=sha(selected))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    result=dict(passed=True,selected_source='candidate-v24.c',raw_words=133,retail_words=133,raw_frame=288,retail_frame=312,direct_bound_words=sum(u==v for u,v in zip(bound,truth)),expected_word_rows=len(rows),insertions=0,omissions=0,
        no_padding_locals_register_hints_or_new_profiles=True,private_frame_expansion=24,
        raw_entry_homes=dict(first=-48,second=-96,third=-144,firstDirection=-168,secondDirection=-156,saved_RA=-204),
        retail_entry_homes=dict(first=-48,second=-96,third=-144,firstDirection=-172,secondDirection=-160,saved_RA=-228),
        raw_FP_stack_address_words_mapped=mapped_fp_memory,all_FP_operations_register_operands_and_instruction_order_fixed=True,
        FP_stack_address_changes_only_measured_real_object_mapping=True,all8_neighbors_and42_old_guards_and_pools_unchanged=True,whole_owner_equals_independent_original_substitution=True,
        raw_physical_private_stack_identity_not_claimed=True,ABI_guest_native_escaped_direction_provider_and_image_gates_still_required=True,routes=routes,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='raw_FP_stack_address_words_mapped'}),flush=True)
if __name__=='__main__':main()
