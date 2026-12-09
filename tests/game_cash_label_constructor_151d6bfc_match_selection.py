"""Prove both complete owner padders and the independent original substitution."""
from tools.experiments.game_cash_label_constructor_151d6bfc_match import *
from tools.tests.game_cash_label_constructor_151d6bfc_match_static import plan
import io
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import restore_labels

def assemble(text,label):
    source,obj=O/(label+'.s'),O/(label+'.o');assert not source.exists() and not obj.exists()
    source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj

def emit(path,kind,guards,overrides=None):
    opts=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides)
    return pg.emit_padded_assembly(path,B/'conker/asm/203E20.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/203E20.s')

def main():
    dest=O/'selection-v17.json';assert not dest.exists()
    for name in ('baseline-qualified-v2','inventory-v3','shape-v15','interfaces-v27'):
        assert json.loads((O/(name+'.json')).read_bytes())['passed']
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v17')
    raw=O/'candidate-v18-owner.o';data,refs=payload(raw,FN);truth,tr=payload(original,FN)
    a=struct.unpack('>152I',data);b=struct.unpack('>153I',truth)
    assert tuple(bound_blob(truth,tr,SYMBOLS))==struct.unpack('>153I',(O/'original-target.bin').read_bytes())
    plan()
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())))
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n');rows=[]
    spec=lambda rr:';'.join(t+':'+n for t,n in rr)or'-'
    for i,w in enumerate(a):
        j=i+(i>=128);expected=refs.get(4*i,[]);replacement=b[j];newrefs=tr.get(4*j,[]);insert=i==127
        if insert or(w,expected)!=(replacement,newrefs):
            row=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(w),replacement=hex(replacement),
                     expected_relocations=spec(expected),replacement_relocations=spec(newrefs),
                     note='Normalize proved descriptor schedule and private text/frame layout; preserve control flow and unsigned product',
                     insert_after='0x0'if insert else'',insert_after_relocations='-'if insert else'',omit='false')
            writer.writerow(row);rows.append(row)
    guards=O/'selected-guards-v17.csv';assert not guards.exists();guards.write_bytes(head+out.getvalue().encode())
    (O/'guard-suffix-v17.csv').write_bytes(out.getvalue().encode());routes={}
    for kind in ('generated','generic'):
        before=assemble(emit(O/'baseline-v2-owner.o',kind,B/'conker/retail_word_patches.us.csv'),'baseline-v17-'+kind)
        assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(O/'baseline-v2-owner.o',kind,B/'conker/retail_word_patches.us.csv',{FN:original}),'original-substitution-v17-'+kind)
        after=assemble(emit(raw,kind,guards),'selected-v17-'+kind)
        assert after.read_bytes()==reference.read_bytes()and payload(after,FN)==(truth,tr)
        assert same_functions(before,after,(FN,))==6 and normalized_pools(before)==normalized_pools(after)
        routes[kind]=dict(object=after.name,SHA256=sha(after))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    result=dict(passed=True,raw_words=152,retail_words=153,raw_frame=160,retail_frame=168,raw_direct_words=51,
                guards=len(rows),inserted_timing_nops=1,omissions=0,proved_symbolic_integer_prefix=True,
                model88_entry_address_preserved=True,text20_entry_address_mapped_by_minus4=True,
                actual_pointer_escaping_text_provider_qualification_pending=True,
                whole_owner_equals_independent_original_substitution=True,all6_neighbors_and_pools_unchanged=True,
                existing106_owner_guards_preserved=True,routes=routes,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
