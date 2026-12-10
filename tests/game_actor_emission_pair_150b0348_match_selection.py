"""Preserve the complete owner; normalize only two closed FP allocation phases."""
from tools.experiments.game_actor_emission_pair_150b0348_match import *
import io
from collections import Counter
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import restore_labels
def assemble(text,label):
    s,p=O/(label+'.s'),O/(label+'.o');assert not s.exists()and not p.exists();s.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(p),str(s)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return p
def emit(path,kind,guards,overrides=None):
    kw=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides or{})
    return pg.emit_padded_assembly(path,B/'conker/asm/DC6B0.s',**kw)if kind=='generated'else restore_labels(pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',**kw),B/'conker/asm/DC6B0.s')
def main():
    dest=O/'selection-v8.json';assert not dest.exists()
    for n in('baseline-qualified-v2','inventory-v3'):assert json.loads((O/(n+'.json')).read_bytes())['passed']
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v8')
    raw=O/'candidate-v7-owner.o';a,refs=payload(raw,FN);b,tr=payload(original,FN);assert len(a)==len(b)==708
    x,y=struct.unpack('>177I',a),struct.unpack('>177I',b);bound,truth=tuple(bound_blob(a,refs,SYMBOLS)),tuple(bound_blob(b,tr,SYMBOLS))
    assert truth==struct.unpack('>177I',(O/'original-target.bin').read_bytes())and bound[0]==truth[0]==0x27bdff20
    # The entire difference is one permutation before either service call.
    # Instruction/binding tokens and every operand are preserved, including
    # repeated HI16 materializations. Guest checks qualify final state;
    # original/normalized fault prefixes are a separate gate.
    token=lambda words,bindings,i:(words[i],tuple(bindings.get(4*i,())))
    assert all(token(x,refs,i)==token(y,tr,i)for i in list(range(9))+list(range(67,177)))
    assert Counter(token(x,refs,i)for i in range(9,67))==Counter(token(y,tr,i)for i in range(9,67))
    differences=[i for i,(u,v)in enumerate(zip(bound,truth))if u!=v or refs.get(4*i,[])!=tr.get(4*i,[])]
    assert len(differences)==53 and min(differences)==9 and max(differences)==66
    baseline=O/'baseline-v2-owner.o';_,funcs,_=parse_object(baseline);neighbors=[n for n in funcs if n!=FN];assert len(neighbors)==17
    for n in neighbors:assert payload(baseline,n)==payload(raw,n),n
    assert normalized_pools(baseline)==normalized_pools(raw)
    (O/'neighbor-screen-v8.json').write_text(json.dumps(dict(passed=True,neighbors=neighbors,all17_raw_payloads_bindings_and_pools_fixed=True),indent=2)+'\n')
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n');rows=[]
    for i in differences:
        row=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(x[i]),replacement=hex(y[i]),expected_relocations=';'.join(k+':'+n for k,n in refs.get(4*i,[]))or'-',replacement_relocations=';'.join(k+':'+n for k,n in tr.get(4*i,[]))or'-',note='Normalize closed initialization scheduling permutation; preserve every instruction, operand, object home and service call position',insert_after='',insert_after_relocations='',omit='false')
        writer.writerow(row);rows.append(row)
    guards=O/'selected-guards-v8.csv';assert not guards.exists();guards.write_bytes(head+out.getvalue().encode());(O/'guard-suffix-v8.csv').write_bytes(out.getvalue().encode())
    routes={}
    for kind in('generated','generic'):
        before=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv'),'baseline-v8-'+kind);assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv',{FN:original}),'original-substitution-v8-'+kind)
        selected=assemble(emit(raw,kind,guards),'selected-v8-'+kind);assert selected.read_bytes()==reference.read_bytes()and payload(selected,FN)==(b,tr)
        assert same_functions(before,selected,(FN,))==17 and normalized_pools(before)==normalized_pools(selected);routes[kind]=dict(object=selected.name,SHA256=sha(selected))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    result=dict(passed=True,selected_source='candidate-v7.c',raw_words=177,retail_words=177,
        raw_frame=224,retail_frame=224,direct_bound_words=124,expected_word_rows=53,insertions=0,omissions=0,
        single_closed_initialization_permutation_indices=[9,66],all_instruction_and_binding_tokens_and_operands_preserved=True,
        all_words_outside_that_block_and_both_call_positions_fixed=True,
        entry_homes=dict(position=-12,emission=-120,burst=-180,savedRA=-188),
        no_padding_locals_register_hints_or_new_profile=True,all17_neighbors36_prior_guards_and_pools_fixed=True,
        whole_owner_equals_original_substitution=True,routes=routes,raw_fault_prefix_identity_claimed=False,
        ABI_guest_native_caller_provider_and_image_gates_still_required=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
