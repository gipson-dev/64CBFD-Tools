"""Guard the complete proved decoder and compare both whole-owner padders."""
from tools.experiments.game_visibility_bitplane_150a6760_match import *
import csv,io
from tools.tests.game_visibility_bitplane_150a6760_match_proof import certify,programs
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
from tools.experiments.game_actor_state_tick_integration import symbol_rows
MAPPING={'func_150A67D0':(FN,0x70)}
OWNER='generated_D3040'

def assemble(text,label):
    src,obj=O/(label+'.s'),O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True)
    (O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj

def export_generic(text):
    marker='.globl '+FN+'\n';assert text.count(marker)==1;prefix,tail=text.split(marker,1);out=[];current=0;emitted=False
    for line in tail.splitlines():
        if not emitted and current==0x70 and line.startswith(('.word ','.reloc ','.space ')):
            out+=['.globl func_150A67D0','.type func_150A67D0, @function','func_150A67D0:','.size func_150A67D0, 0'];emitted=True
        assert not line.startswith('.space ')or current>=248,('Unexpected internal padding',current,line)
        out.append(line)
        if line.startswith('.word '):current+=4
        elif line.startswith('.space '):current+=int(line.split()[1].rstrip(','),0)
    assert emitted;return prefix+marker+'\n'.join(out)+'\n'

def emit(obj,kind,rules,**kwargs):
    if kind=='generated':return pg.emit_padded_assembly(obj,B/'conker/asm/D3040.s',filename=OWNER,word_patches_path=rules,internal_labels=MAPPING,**kwargs)
    return export_generic(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',filename=OWNER,word_patches_path=rules,**kwargs))

def main():
    proof=certify();assert proof['passed']and proof['partitions']==75
    assert json.loads((O/'proof-controls-v7.json').read_bytes())['passed']
    selected=O/'selected-v8-owner.o';base=O/'candidate-v18-owned-label-owner.o';original=O/'original-qualified-v24-embedded.o'
    assert payload(selected,FN)==payload(O/'candidate-v2-defined-widths-owner.o',FN)
    raw,refs=payload(selected,FN);normal,nrefs=payload(original,FN)
    words=struct.unpack('>65I',raw);desired=struct.unpack('>62I',normal)
    omitted={5:0x00004025,22:0x3083001f,37:0x314e001f}
    assert all(words[i]==value and not refs.get(i*4)for i,value in omitted.items())
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames
    assert not any(row['function']==FN for row in reader)
    spec=lambda rows:';'.join(kind+':'+name for kind,name in rows)if rows else '-'
    rows=[];target=0;direct=0
    for i,word in enumerate(words):
        if i in omitted:
            replacement=word;replacement_refs=[];omit=True
        else:
            replacement=desired[target];replacement_refs=nrefs.get(target*4,[]);omit=False;target+=1
            if replacement==word and refs.get(i*4,[])==replacement_refs:direct+=1;continue
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=FN,offset=hex(i*4),expected=f'0x{word:08X}',replacement=f'0x{replacement:08X}',expected_relocations=spec(refs.get(i*4,[])),replacement_relocations=spec(replacement_refs),omit='true'if omit else'false',note='Normalize proved visibility decoder phase schedule, child selection and eight-bit loop; preserve full-width shifts')
        rows.append(row)
    assert target==62 and sum(row['omit']=='true'for row in rows)==3
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items)
        path=O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    rules=ledger('selected-guards-v9.csv',rows)
    (O/'new-guard-rows-v9.json').write_text(json.dumps(rows,indent=2)+'\n')
    before=O/'before-owner.o';assert before.is_file()
    names=set(parse_object(selected)[1]);assert len(names)==16 and set(parse_object(before)[1])-names=={'func_150A67D0'}
    for n in names-{FN}:assert payload(before,n)==payload(selected,n),n
    assert normalized_pools(before)==normalized_pools(selected)
    for kind in('generated','generic'):
        obj=assemble(emit(selected,kind,rules),'selected-v9-'+kind)
        ref=assemble(emit(selected,kind,B/'conker/retail_word_patches.us.csv',function_objects={FN:original}),'original-substitution-v9-'+kind)
        assert obj.read_bytes()==ref.read_bytes()
        assert payload(obj,FN)==payload(original,FN)
        for n in names-{FN}:assert payload(obj,n)==payload(B/'conker/build/src/game/generated_D3040.c.o',n),n
        assert alloc_pools(obj)==alloc_pools(B/'conker/build/src/game/generated_D3040.c.o')
        syms={name:value for _,name,value,_ in symbol_rows(obj.read_bytes())if name}
        assert syms['func_150A67D0'][1]==syms[FN][1]+112 and syms['func_150A67D0'][2:4]==(0,0x12)
    assert (O/'selected-v9-generated.o').read_bytes()==(O/'selected-v9-generic.o').read_bytes()
    controls=[]
    for label,field,value in(('word','expected','0x00000000'),('binding','expected_relocations','R_MIPS_HI16:D_800BE9C0')):
        changed=[dict(row)for row in rows];changed[0][field]=value;bad=ledger('negative-v9-'+label+'.csv',changed)
        for kind in('generated','generic'):
            try:emit(selected,kind,bad)
            except ValueError as error:assert 'stale'in str(error);controls.append([label,kind])
            else:raise AssertionError(('Accepted stale guard',label,kind))
    report=dict(passed=True,function=FN,raw_words=65,retail_words=62,slot_words=64,frame=0,target_guards=len(rows),direct_retained_words=direct,target_omissions=3,target_insertions=0,omitted_raw_word_indices=sorted(omitted),proof_partitions=75,old_guard_prefix_bytes=len(old),real_raw_and_padded_neighbors_fixed=15,all_allocatable_pools_fixed=True,all_retained_GLOBAL_ASM_bodies_fixed=True,both_complete_padders_equal_independent_original_substitution=True,interior_export_offset=112,interior_export_extent=0,interior_export_type='STT_FUNC',stale_guard_controls=controls,padded_owner_SHA256=sha(O/'selected-v9-generated.o'),guards_SHA256=sha(rules),source_installed=False,matching_credit=0)
    (O/'objects-qualification-v9.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
