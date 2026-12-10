"""Bind every scheduled word and retain retail's unreachable return tail."""
from tools.experiments.game_pulse_model_constructor_151b5bf0_match import *
import io,re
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
    return pg.emit_padded_assembly(path,B/'conker/asm/1E30A0.s',**options) if kind=='generated' else restore_labels(pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',**options),B/'conker/asm/1E30A0.s')

def main():
    dest=O/'selection-v12.json';assert not dest.exists()
    for n in ('baseline-qualified-v2','inventory-v7'):assert json.loads((O/(n+'.json')).read_bytes())['passed']
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v12')
    raw=O/'candidate-v17-owner.o';a,refs=payload(raw,FN);b,tr=payload(original,FN)
    x,y=struct.unpack('>167I',a),struct.unpack('>169I',b)
    bound,truth=tuple(bound_blob(a,refs,SYMBOLS)),tuple(bound_blob(b,tr,SYMBOLS))
    assert truth==struct.unpack('>169I',(O/'original-target.bin').read_bytes())
    fp=lambda values:[w for w in values if w>>26 in (17,49,57)]
    assert fp(bound)==fp(truth),'FP operations or ordered FP memory instructions changed'
    assert bound[0]==truth[0]==0x27bdff38
    assert bound[-5:]==truth[162:167] and truth[-2:]==(0x03e00008,0)
    # The first epilogue unconditionally returns at165; no branch targets167/168.
    for i,w in enumerate(truth[:167]):
        if w>>26 in (1,4,5,6,7,20,21,22,23) or w>>26==17 and w>>21&31==8:
            target=i+1+((w&65535)^32768)-32768
            assert target not in (167,168)
    assert truth[165]==0x03e00008 and truth[166]==0
    baseline=O/'baseline-v2-owner.o';_,functions,_=parse_object(baseline)
    neighbors=[name for name in functions if name!=FN]
    assert len(neighbors)==2
    for name in neighbors:assert payload(baseline,name)==payload(raw,name),name
    assert normalized_pools(baseline)==normalized_pools(raw)
    (O/'neighbor-screen-v12.json').write_text(json.dumps(dict(passed=True,neighbors=neighbors,raw_payloads_and_relocations_identical=True,pools_identical=True),indent=2)+'\n')
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())))
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n');rows=[]
    spec=lambda rr:';'.join(k+':'+n for k,n in rr)or'-'
    for i,(w,v) in enumerate(zip(x,y)):
        tail=i in (165,166)
        if not tail and (w,refs.get(4*i,[]))==(v,tr.get(4*i,[])):continue
        row=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(w),replacement=hex(0x03e00008 if i==166 else v),expected_relocations=spec(refs.get(4*i,[])),replacement_relocations=spec(tr.get(4*i,[])),
            note='Normalize pulse constructor integer schedule and scratch allocation; preserve FP, private homes and checksum; retain unreachable retail return tail' if tail else 'Normalize pulse constructor integer schedule and scratch allocation; preserve FP, private homes and checksum',
            insert_after='0x00000000' if tail else '',insert_after_relocations='-' if tail else '',omit='false')
        writer.writerow(row);rows.append(row)
    guards=O/'selected-guards-v12.csv';assert not guards.exists();guards.write_bytes(head+out.getvalue().encode());(O/'guard-suffix-v12.csv').write_bytes(out.getvalue().encode())
    routes={}
    for kind in ('generated','generic'):
        before=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv'),'baseline-v12-'+kind)
        assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv',{FN:original}),'original-substitution-v12-'+kind)
        selected=assemble(emit(raw,kind,guards),'selected-v12-'+kind)
        assert selected.read_bytes()==reference.read_bytes() and payload(selected,FN)==(b,tr)
        assert same_functions(before,selected,(FN,))==2 and normalized_pools(before)==normalized_pools(selected)
        routes[kind]=dict(object=selected.name,SHA256=sha(selected))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    result=dict(passed=True,selected_source='candidate-v17.c',raw_words=167,retail_words=169,raw_frame=200,retail_frame=200,direct_bound_words=sum(a==b for a,b in zip(bound,truth)),expected_word_rows=len(rows),insertions=2,omissions=0,
        inserted_words_are_unreachable_original_return_tail=True,inserted_tail_no_live_semantics=True,all_FP_operations_and_FP_memory_instructions_preserve_order_and_bits=True,
        real_private_entry_homes=dict(payload=-136,descriptor=-128,return_spill=-4,saved_RA=-172),whole_owner_equals_independent_original_substitution=True,two_neighbors_and7_prior_guards_and_pools_unchanged=True,
        no_new_profile_padding_locals_or_register_hints=True,routes=routes,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
