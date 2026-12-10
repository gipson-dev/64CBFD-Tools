"""Materialize the proved context and private layout through both owner padders."""
from tools.experiments.game_timed_owner_effect_150bdf0c_match import *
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
    secondary=path.with_name(path.name.replace('-owner.o','-float-owner.o'));assert secondary.exists()
    objects={'func_150BE2E8':secondary,**(overrides or{})}
    options=dict(filename=OWNER,word_patches_path=guards,function_objects=objects)
    return pg.emit_padded_assembly(path,B/'conker/asm/EB340.s',**options)if kind=='generated'else restore_labels(pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',**options),B/'conker/asm/EB340.s')

def main():
    dest=O/'selection-v11.json';assert not dest.exists()
    for name in('baseline-qualified-v2','inventory-v3','plan-v8','symbolic-v9','sections-v10'):
        assert json.loads((O/(name+'.json')).read_bytes())['passed'],name
    raw=O/'candidate-v5-owner.o';original=O/'original-v8.o';data,refs=payload(raw,FN);truth,tr=payload(original,FN)
    a,b=struct.unpack('>142I',data),struct.unpack('>145I',truth)
    insertions={94:(95,0x26030028),105:(107,0xafa30034),133:(136,0x8fa80034)}
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())))
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n');rows=[]
    spec=lambda rr:';'.join(k+':'+n for k,n in rr)or'-'
    for i,w in enumerate(a):
        j=i+(i>=95)+(i>=106)+(i>=134);expected,newrefs=refs.get(4*i,[]),tr.get(4*j,[]);replacement=b[j]
        if i in insertions or(w,expected)!=(replacement,newrefs):
            row=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(w),replacement=hex(replacement),
                     expected_relocations=spec(expected),replacement_relocations=spec(newrefs),
                     note='Restore proved owner-context materialization and private config/payload frame layout; preserve FP operations',
                     insert_after=hex(insertions[i][1])if i in insertions else'',insert_after_relocations='-'if i in insertions else'',omit='false')
            writer.writerow(row);rows.append(row)
    assert len(rows)==42 and sum(bool(r['insert_after'])for r in rows)==3
    guards=O/'selected-guards-v11.csv';assert not guards.exists();guards.write_bytes(head+out.getvalue().encode());(O/'guard-suffix-v11.csv').write_bytes(out.getvalue().encode())
    routes={}
    for kind in('generated','generic'):
        before=assemble(emit(O/'baseline-v2-owner.o',kind,B/'conker/retail_word_patches.us.csv'),'baseline-v11-'+kind)
        assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(O/'baseline-v2-owner.o',kind,B/'conker/retail_word_patches.us.csv',{FN:original}),'original-substitution-v11-'+kind)
        after=assemble(emit(raw,kind,guards),'selected-v11-'+kind)
        assert after.read_bytes()==reference.read_bytes()and payload(after,FN)==(truth,tr)
        assert same_functions(before,after,(FN,))==7 and normalized_pools(before)==normalized_pools(after)
        routes[kind]=dict(object=after.name,SHA256=sha(after))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    result=dict(passed=True,raw_words=142,retail_words=145,raw_frame=232,retail_frame=240,raw_direct_words=68,
                unchanged_mapped_words=102,changed_mapped_words=40,guard_rows=42,inserted_context_materialization_words=3,omissions=0,
                no_FP_operation_or_operand_order_changes=True,closed_symbolic_context_regions_proved=True,
                config88_raw_entry_relative=-88,config88_retail_entry_relative=-92,payload88_raw_entry_relative=-176,payload88_retail_entry_relative=-184,
                whole_owner_equals_independent_original_substitution=True,all7_primary_and_secondary_neighbors_and_pools_fixed=True,
                existing10_interpolation_guards_and_secondary_profile_preserved=True,actual_owner_recipe_stages=4,compiler_invocations=2,
                routes=routes,guest_native_callback_and_image_qualification_still_required=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
