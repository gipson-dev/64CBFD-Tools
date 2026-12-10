"""Preserve the complete owner; normalize only two closed FP allocation phases."""
from tools.experiments.game_directed_model_150b0094_match import *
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
    dest=O/'selection-v14.json';assert not dest.exists()
    for n in('baseline-qualified-v2','inventory-v3'):assert json.loads((O/(n+'.json')).read_bytes())['passed']
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v14')
    raw=O/'candidate-v11-owner.o';a,refs=payload(raw,FN);b,tr=payload(original,FN);assert len(a)==len(b)==556
    x,y=struct.unpack('>139I',a),struct.unpack('>139I',b);bound,truth=tuple(bound_blob(a,refs,SYMBOLS)),tuple(bound_blob(b,tr,SYMBOLS))
    assert truth==struct.unpack('>139I',(O/'original-target.bin').read_bytes())and bound[0]==truth[0]==0x27bdff30
    assert refs==tr
    # Constants are allocated to F0/F2/F12 until the orientation call, and to
    # F0/F2 after it. These are caller-clobbered roles; all non-FP fields stay fixed.
    differences=[]
    for i,(u,v)in enumerate(zip(bound,truth)):
        if u==v:continue
        op=u>>26;assert op==v>>26 and op in(17,49,57),(i,hex(u),hex(v))
        mapping={0:12,2:0,12:2}if i<58 else{0:2,2:0}
        rename=lambda reg:mapping.get(reg,reg)
        if op in(49,57):expected=(u&~(31<<16))|(rename(u>>16&31)<<16)
        else:
            fmt=u>>21&31;assert fmt in(4,16)
            if fmt==4:expected=(u&~(31<<11))|(rename(u>>11&31)<<11)
            else:expected=(u&~((31<<16)|(31<<11)|(31<<6)))|(rename(u>>16&31)<<16)|(rename(u>>11&31)<<11)|(rename(u>>6&31)<<6)
        assert expected==v,(i,hex(u),hex(v),hex(expected));differences.append(i)
    assert len(differences)==17
    baseline=O/'baseline-v2-owner.o';_,funcs,_=parse_object(baseline);neighbors=[n for n in funcs if n!=FN];assert len(neighbors)==17
    for n in neighbors:assert payload(baseline,n)==payload(raw,n),n
    assert normalized_pools(baseline)==normalized_pools(raw)
    (O/'neighbor-screen-v14.json').write_text(json.dumps(dict(passed=True,neighbors=neighbors,all17_raw_payloads_bindings_and_pools_fixed=True),indent=2)+'\n')
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n');rows=[]
    for i in differences:
        row=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(x[i]),replacement=hex(y[i]),expected_relocations=';'.join(k+':'+n for k,n in refs.get(4*i,[]))or'-',replacement_relocations=';'.join(k+':'+n for k,n in tr.get(4*i,[]))or'-',note='Normalize two closed volatile FP constant-register allocation phases; preserve all opcodes, arithmetic order, homes and call positions',insert_after='',insert_after_relocations='',omit='false')
        writer.writerow(row);rows.append(row)
    guards=O/'selected-guards-v14.csv';assert not guards.exists();guards.write_bytes(head+out.getvalue().encode());(O/'guard-suffix-v14.csv').write_bytes(out.getvalue().encode())
    routes={}
    for kind in('generated','generic'):
        before=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv'),'baseline-v14-'+kind);assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(baseline,kind,B/'conker/retail_word_patches.us.csv',{FN:original}),'original-substitution-v14-'+kind)
        selected=assemble(emit(raw,kind,guards),'selected-v14-'+kind);assert selected.read_bytes()==reference.read_bytes()and payload(selected,FN)==(b,tr)
        assert same_functions(before,selected,(FN,))==17 and normalized_pools(before)==normalized_pools(selected);routes[kind]=dict(object=selected.name,SHA256=sha(selected))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    result=dict(passed=True,selected_source='candidate-v11.c',raw_words=139,retail_words=139,raw_frame=208,retail_frame=208,direct_bound_words=122,expected_word_rows=17,insertions=0,omissions=0,
        only_two_closed_caller_clobbered_FP_allocation_phases=True,all_non_FP_words_arithmetic_order_call_sites_and_object_homes_fixed=True,
        entry_homes=dict(descriptor=-124,direction=-136,length=-140,reciprocalLength=-144,created=-148,payload=-156,attachment=-164,savedRA=-172),
        no_padding_locals_register_hints_or_new_profile=True,all17_neighbors19_prior_guards_and_pools_fixed=True,whole_owner_equals_original_substitution=True,routes=routes,
        ABI_guest_native_caller_provider_and_image_gates_still_required=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
