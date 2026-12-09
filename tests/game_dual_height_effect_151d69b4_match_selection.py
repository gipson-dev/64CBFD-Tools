"""Qualify a closed frame/spill correspondence and both complete owner padders."""
from tools.experiments.game_dual_height_effect_151d69b4_match import *
from tools.tests.game_dual_height_effect_151d69b4_match_static import plan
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
    return pg.emit_padded_assembly(path,B/'conker/asm/203E20.s',**opts) if kind=='generated' else restore_labels(pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/203E20.s')


def main():
    dest=O/'selection-v9.json';assert not dest.exists()
    for name in ('baseline-qualified-v2','inventory-v3','shape-v7','interfaces-v8'):
        assert json.loads((O/(name+'.json')).read_bytes())['passed']
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v9')
    raw=O/'candidate-v4-owner.o';data,refs=payload(raw,FN);truth,tr=payload(original,FN)
    a=struct.unpack('>147I',data);b=struct.unpack('>146I',truth)
    assert tuple(bound_blob(truth,tr,SYMBOLS))==struct.unpack('>146I',(O/'original-target.bin').read_bytes())
    _,_,lowered,positions,ops,conflicts,edges=plan();assert not conflicts
    spill=next(q['raw_index'] for q in ops if q['kind']=='omit-private-address-spill')
    reload=next(q['raw_index'] for q in ops if q['kind']=='rematerialize-identical-height-address')
    assert a[spill]==0xafa6002c and a[reload]==0x8fa6002c and spill<74<reload<140
    assert [i for i,w in enumerate(a) if w>>21&31==29 and (w&65535)==44]==[spill,reload]
    for reg in (16,31):
        stores=[i for i,w in enumerate(a) if w>>26==43 and w>>21&31==29 and w>>16&31==reg]
        loads=[i for i,w in enumerate(a) if w>>26==35 and w>>21&31==29 and w>>16&31==reg]
        assert len(stores)==len(loads)==1 and a[stores[0]]&65535==a[loads[0]]&65535
        assert stores[0]<4 and loads[0]>140
    head=(B/'conker/retail_word_patches.us.csv').read_bytes()
    fields=next(csv.reader(io.StringIO(head.decode())));out=io.StringIO(newline='')
    writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n');rows=[];index=0
    spec=lambda values:';'.join(t+':'+n for t,n in values) or '-'
    for i,w in enumerate(a):
        omit=i==spill;expected_refs=refs.get(4*i,[])
        replacement=w if omit else b[index];new_refs=expected_refs if omit else tr.get(4*index,[])
        if omit or (w,expected_refs)!=(replacement,new_refs):
            row=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(w),replacement=hex(replacement),
                     expected_relocations=spec(expected_refs),replacement_relocations=spec(new_refs),
                     note='Normalize proved private address spill/frame and independent scheduling; preserve entry-relative record addresses',
                     insert_after='',insert_after_relocations='',omit=str(omit).lower())
            writer.writerow(row);rows.append(row)
        if not omit:index+=1
    assert index==146
    guards=O/'selected-guards-v9.csv';assert not guards.exists();guards.write_bytes(head+out.getvalue().encode())
    (O/'guard-suffix-v9.csv').write_bytes(out.getvalue().encode());routes={}
    for kind in ('generated','generic'):
        before=assemble(emit(O/'baseline-v2-owner.o',kind,B/'conker/retail_word_patches.us.csv'),'baseline-v9-'+kind)
        assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(O/'baseline-v2-owner.o',kind,B/'conker/retail_word_patches.us.csv',{FN:original}),'original-substitution-v9-'+kind)
        after=assemble(emit(raw,kind,guards),'selected-v9-'+kind)
        assert after.read_bytes()==reference.read_bytes() and payload(after,FN)==(truth,tr)
        assert same_functions(before,after,(FN,))==6 and normalized_pools(before)==normalized_pools(after)
        routes[kind]=dict(object=after.name,SHA256=sha(after))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    result=dict(passed=True,raw_words=147,retail_words=146,raw_frame=232,retail_frame=224,
                raw_direct_words=sum(x==y for x,y in zip(bound_blob(data,refs,SYMBOLS),bound_blob(truth,tr,SYMBOLS))),
                guards=len(rows),insertions=0,omitted_private_spills=1,rematerialized_reloads=1,GP_FP_renames=0,
                lowered_complete_instruction_multiset_identical=True,register_dependencies_preserved=edges,
                address_spill_raw_index=spill,address_reload_raw_index=reload,
                raw_local_regions=[[48,120],[120,196],[196,232]],retail_local_regions=[[40,112],[112,188],[188,224]],
                all3_local_record_entry_relative_addresses_identical=True,saved_lifetimes_and_outgoing_O32_regions_preserved=True,
                full_owner_equals_independent_original_substitution=True,all6_neighbors_and_pools_unchanged=True,
                existing10_owner_guards_preserved=True,routes=routes,source_installed=False,matching_credit=0,
                semantic_native_guest_actual_providers_controls_images_production_pending=True)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


if __name__=='__main__':main()
