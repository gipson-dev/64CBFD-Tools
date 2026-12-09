"""Qualify all compact switch entries and both complete owner padders."""
from tools.experiments.game_actor_effect_dispatch_151c9ba0_match import *
import io,re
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
    return pg.emit_padded_assembly(path,B/'conker/asm/1F4650.s',**opts) if kind=='generated' else restore_labels(pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/1F4650.s')

def main():
    dest=O/'selection-v15.json';assert not dest.exists()
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+re.sub(r'^\s*jlabel (\S+)$',r'\1:',(O/'original-target.s').read_text(),flags=re.M)+'\n.size '+FN+',.-'+FN+'\n','original-v15')
    raw=O/'candidate-v13-owner.o';data,refs=payload(raw,FN);truth,tr=payload(original,FN)
    assert len(data)==len(truth)==584
    assert tuple(bound_blob(truth,tr,SYMBOLS))==struct.unpack('>146I',(O/'original-target.bin').read_bytes())
    # Prove the compiled table's complete function-relative ownership before
    # using the persistent retail table as the compact table's binding.
    before_pools=normalized_pools(O/'baseline-v2-owner.o');pools=normalized_pools(raw)
    assert before_pools=={'.rodata':None,'.data':None},before_pools
    table=struct.unpack('>51I',(O/'original-dispatch-table-v3.bin').read_bytes())
    assert pools['.rodata']==(bytes(208),tuple((4*i,FN,t-0x151C9BA0)for i,t in enumerate(table)))
    assert pools['.data'] is None
    symbols={**SYMBOLS,'.rodata':SYMBOLS['jtbl_800AADBC']}
    assert SYMBOLS['D_800CC2D0']-808==SYMBOLS['D_800CBFA8']
    assert bound_blob(data,refs,symbols)==bound_blob(truth,tr,SYMBOLS)
    assert same_functions(O/'baseline-v2-owner.o',raw,(FN,))==45
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())))
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n');rows=[]
    spec=lambda rr:';'.join(t+':'+n for t,n in rr)or'-'
    for i,(w,replacement)in enumerate(zip(struct.unpack('>146I',data),struct.unpack('>146I',truth))):
        expected,newrefs=refs.get(4*i,[]),tr.get(4*i,[])
        if(w,expected)!=(replacement,newrefs):
            assert {n for k,n in expected}<={'.rodata','D_800CC2D0'}
            row=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(w),replacement=hex(replacement),
                     expected_relocations=spec(expected),replacement_relocations=spec(newrefs),
                     note='Bind proved 51-entry switch table and equivalent SDK actor-pool base alias; no scheduling changes',
                     insert_after='',insert_after_relocations='',omit='false')
            writer.writerow(row);rows.append(row)
    assert len(rows)==4
    guards=O/'selected-guards-v15.csv';assert not guards.exists();guards.write_bytes(head+out.getvalue().encode())
    (O/'guard-suffix-v15.csv').write_bytes(out.getvalue().encode());routes={}
    for kind in('generated','generic'):
        before=assemble(emit(O/'baseline-v2-owner.o',kind,B/'conker/retail_word_patches.us.csv'),'baseline-v15-'+kind)
        assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(O/'baseline-v2-owner.o',kind,B/'conker/retail_word_patches.us.csv',{FN:original}),'original-substitution-v15-'+kind)
        after=assemble(emit(raw,kind,guards),'selected-v15-'+kind)
        assert after.read_bytes()==reference.read_bytes() and payload(after,FN)==(truth,tr)
        assert same_functions(before,after,(FN,))==45 and normalized_pools(before)==normalized_pools(after)
        routes[kind]=dict(object=after.name,SHA256=sha(after))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    result=dict(passed=True,raw_words=146,retail_words=146,raw_frame=40,retail_frame=40,raw_direct_words=146,
                guards=4,register_or_scheduling_guards=0,insertions=0,omissions=0,all51_compact_table_entries_qualified=True,
                SDK_pool_alias_relation_bytes=-808,compiled_table_alignment_tail_bytes=4,compact_rodata_discarded_by_existing_text_padders=True,
                whole_owner_equals_independent_original_substitution=True,all45_neighbors_and_pools_unchanged=True,
                existing143_owner_guards_preserved=True,routes=routes,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
