"""Account for the 24 remaining integer words and emit both complete owners."""
from tools.experiments.game_phase_model_constructor_151b6010_match import *
import io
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
    return pg.emit_padded_assembly(path,B/'conker/asm/1E34C0.s',**options)if kind=='generated'else restore_labels(pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',**options),B/'conker/asm/1E34C0.s')

def main():
    dest=O/'selection-v8.json';assert not dest.exists()
    for n in('baseline-qualified-v2','inventory-v7','neighbor-screen-v5'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v8')
    raw=O/'candidate-v5-owner.o';a,refs=payload(raw,FN);b,tr=payload(original,FN)
    x,y=struct.unpack('>145I',a),struct.unpack('>145I',b);assert refs==tr
    bound=tuple(bound_blob(a,refs,SYMBOLS));truth=tuple(bound_blob(b,tr,SYMBOLS))
    assert truth==struct.unpack('>145I',(O/'original-target.bin').read_bytes())
    fp=lambda values:[w for w in values if w>>26 in(17,49,57)]
    assert fp(bound)==fp(truth),'FP operations or ordered FP memory instructions changed'
    assert bound[0]==truth[0]==0x27bdff50 and bound[-3:]==truth[-3:]
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())))
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n');rows=[]
    spec=lambda rr:';'.join(k+':'+n for k,n in rr)or'-'
    for i,(w,v)in enumerate(zip(x,y)):
        if(w,refs.get(4*i,[]))==(v,tr.get(4*i,[])):continue
        row=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(w),replacement=hex(v),
            expected_relocations=spec(refs.get(4*i,[])),replacement_relocations=spec(tr.get(4*i,[])),
            note='Normalize constructor integer schedule and scratch allocation; preserve FP and private object layout',
            insert_after='',insert_after_relocations='',omit='false')
        writer.writerow(row);rows.append(row)
    assert len(rows)==24
    guards=O/'selected-guards-v8.csv';assert not guards.exists();guards.write_bytes(head+out.getvalue().encode());(O/'guard-suffix-v8.csv').write_bytes(out.getvalue().encode())
    routes={}
    for kind in('generated','generic'):
        before=assemble(emit(O/'baseline-v2-owner.o',kind,B/'conker/retail_word_patches.us.csv'),'baseline-v8-'+kind)
        assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(O/'baseline-v2-owner.o',kind,B/'conker/retail_word_patches.us.csv',{FN:original}),'original-substitution-v8-'+kind)
        selected=assemble(emit(raw,kind,guards),'selected-v8-'+kind)
        assert selected.read_bytes()==reference.read_bytes()and payload(selected,FN)==(b,tr)
        assert same_functions(before,selected,(FN,))==1 and normalized_pools(before)==normalized_pools(selected)
        routes[kind]=dict(object=selected.name,SHA256=sha(selected))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    result=dict(passed=True,raw_words=145,retail_words=145,raw_frame=176,retail_frame=176,direct_bound_words=121,
        expected_word_rows=24,insertions=0,omissions=0,all_relocations_unchanged=True,
        all_FP_operations_and_FP_memory_instructions_preserve_order_and_bits=True,
        whole_owner_equals_independent_original_substitution=True,neighbor_and_all5_prior_guards_and_pools_unchanged=True,
        payload_entry_relative=-136,descriptor_entry_relative=-128,return_spill_entry_relative=-4,
        routes=routes,complete_integer_semantic_ABI_guest_native_guards_and_image_gates_still_required=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
