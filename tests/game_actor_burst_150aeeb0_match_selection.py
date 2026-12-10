"""Expected-word normalization only after independent full-owner substitution."""
from tools.experiments.game_actor_burst_150aeeb0_match import *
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
    return pg.emit_padded_assembly(path,B/'conker/asm/DC360.s',**options)if kind=='generated'else restore_labels(pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',**options),B/'conker/asm/DC360.s')

def main():
    dest=O/'selection-v20.json';assert not dest.exists()
    for n in ('baseline-qualified-v2','inventory-v7'):assert json.loads((O/(n+'.json')).read_bytes())['passed']
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v20')
    raw=O/'candidate-v19-owner.o';a,refs=payload(raw,FN);b,tr=payload(original,FN)
    assert len(a)==len(b)==784
    x,y=struct.unpack('>196I',a),struct.unpack('>196I',b)
    bound,truth=tuple(bound_blob(a,refs,SYMBOLS)),tuple(bound_blob(b,tr,SYMBOLS))
    assert truth==struct.unpack('>196I',(O/'original-target.bin').read_bytes())
    assert Counter(pair for values in refs.values()for pair in values)==Counter(pair for values in tr.values()for pair in values)
    assert bound[0]==0x27bdfed0 and truth[0]==0x27bdfee0
    for words in (bound,truth):
        assert [(i,w)for i,w in enumerate(words)if w>>26 in(53,61)]==[(i,w)for i,w in enumerate(truth)if w>>26 in(53,61)]
    baseline=O/'baseline-v2-owner.o';_,functions,_=parse_object(baseline);neighbors=[n for n in functions if n!=FN];assert neighbors==['func_150AF1C0']
    assert payload(baseline,neighbors[0])==payload(raw,neighbors[0])and normalized_pools(baseline)==normalized_pools(raw)
    (O/'neighbor-screen-v20.json').write_text(json.dumps(dict(passed=True,neighbors=neighbors,raw_words_bindings_and_pools_unchanged=True),indent=2)+'\n')
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())))
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n');rows=[]
    spec=lambda rr:';'.join(k+':'+n for k,n in rr)or'-'
    for i,(u,v)in enumerate(zip(x,y)):
        if(u,refs.get(4*i,[]))==(v,tr.get(4*i,[])):continue
        row=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(u),replacement=hex(v),expected_relocations=spec(refs.get(4*i,[])),replacement_relocations=spec(tr.get(4*i,[])),
            note='Normalize actor-burst private frame and packet homes, byte-angle/register allocation, and independent integer/FP schedules; preserve helper order and packet values',insert_after='',insert_after_relocations='',omit='false')
        writer.writerow(row);rows.append(row)
    guards=O/'selected-guards-v20.csv';assert not guards.exists();guards.write_bytes(head+out.getvalue().encode());(O/'guard-suffix-v20.csv').write_bytes(out.getvalue().encode())
    routes={}
    for kind in ('generated','generic'):
        before=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv'),'baseline-v20-'+kind)
        assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv',{FN:original}),'original-substitution-v20-'+kind)
        selected=assemble(emit(raw,kind,guards),'selected-v20-'+kind)
        assert selected.read_bytes()==reference.read_bytes()and payload(selected,FN)==(b,tr)
        assert same_functions(before,selected,(FN,))==1 and normalized_pools(before)==normalized_pools(selected)
        routes[kind]=dict(object=selected.name,SHA256=sha(selected))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    result=dict(passed=True,selected_source='candidate-v19.c',raw_words=196,retail_words=196,raw_frame=304,retail_frame=288,direct_bound_words=sum(u==v for u,v in zip(bound,truth)),expected_word_rows=len(rows),insertions=0,omissions=0,
        no_padding_locals_register_hints_or_new_profiles=True,
        raw_entry_homes=dict(request=-28,payload=-60,render=-92,saved_RA=-148),retail_entry_homes=dict(request=-28,payload=-60,render=-100,saved_RA=-132),
        six_FPR_pair_save_restore_words_and_positions_fixed=True,raw_FP_temporaries_and_commutative_operand_schedule_normalized=True,
        all1_neighbor_and0_old_guards_and_pools_unchanged=True,whole_owner_equals_independent_original_substitution=True,
        raw_physical_private_stack_identity_not_claimed=True,ABI_guest_native_provider_and_image_gates_still_required=True,routes=routes,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
