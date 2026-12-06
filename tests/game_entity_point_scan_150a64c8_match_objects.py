"""Check the exact wrapper slot, both whole-owner padders and caller narrowing."""
from tools.experiments.game_entity_point_scan_150a64c8_match import *
import csv,io
from tools.experiments import game_entity_point_scan_150a64c8_match as owner
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
from tools.experiments.game_actor_state_tick_integration import symbol_rows
OWNER='generated_D3040';LAYOUT=O/'selected-layout-v6.txt'
MAPPING={'func_150A67D0':('func_150A6760',0x70)}

def assemble(text,label):
    src,obj=O/(label+'.s'),O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True)
    (O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj

def export_generic(text):
    parent='func_150A6760';marker='.globl '+parent+'\n';assert text.count(marker)==1
    prefix,tail=text.split(marker,1);out=[];current=0;emitted=False
    for line in tail.splitlines():
        if not emitted and current==112 and line.startswith(('.word ','.reloc ','.space ')):
            out+=['.globl func_150A67D0','.type func_150A67D0, @function','func_150A67D0:','.size func_150A67D0, 0'];emitted=True
        out.append(line)
        if line.startswith('.word '):current+=4
        elif line.startswith('.space '):current+=int(line.split()[1].rstrip(','),0)
    assert emitted;return prefix+marker+'\n'.join(out)+'\n'

def emit(obj,kind,rules,**kwargs):
    if kind=='generated':return pg.emit_padded_assembly(obj,B/'conker/asm/D3040.s',filename=OWNER,word_patches_path=rules,internal_labels=MAPPING,**kwargs)
    return export_generic(pc.emit_padded_assembly(obj,LAYOUT,filename=OWNER,word_patches_path=rules,**kwargs))

def main():
    assert not(O/'objects-qualification-v6.json').exists();assert json.loads((O/'ABI-qualification-v5.json').read_bytes())['passed']
    layout=(B/'conker/retail_layout.us.txt').read_bytes();oldrow=b'game,generated_D3040,func_150A6360,0x150A6360,0x150A6500'
    newrow=b'game,generated_D3040,func_150A6360,0x150A6360,0x150A64C8\ngame,generated_D3040,func_150A64C8,0x150A64C8,0x150A6500'
    assert layout.count(oldrow)==1 and not LAYOUT.exists();LAYOUT.write_bytes(layout.replace(oldrow,newrow))
    source=O/'selected-source-v6.c';source.write_bytes((O/'base-candidate-v1.c').read_bytes())
    selected=O/'selected-owner-v6.o';selected.write_bytes((O/'candidate-base-v3-owner.o').read_bytes())
    words=list(struct.unpack('>14I',(O/'original-target.bin').read_bytes()));lines=['.section .text,"ax"','.globl '+FN,'.type '+FN+', @function',FN+':']
    for i,w in enumerate(words):
        if i==8:assert w==0x0d42995a;lines+=['.reloc ., R_MIPS_26, func_150A6568'];w=0x0c000000
        lines+=['.word 0x%08X'%w]
    lines+=['.size '+FN+', .-'+FN];original=assemble('\n'.join(lines)+'\n','original-qualified-v6')
    d,refs=payload(selected,FN);truth,trefs=payload(original,FN);raw=struct.unpack('>15I',d);desired=struct.unpack('>14I',truth)
    assert bound_blob(truth,trefs,{'func_150A6568':0x150a6568})==words
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;assert not any(row['function']==FN for row in reader)
    rows=[];target=0;direct=0
    spec=lambda r:';'.join(kind+':'+name for kind,name in r)if r else '-'
    for i,w in enumerate(raw):
        omit=i==3
        if omit:assert w==0x8faf0034 and not refs.get(i*4);replacement=w;rrefs=[]
        else:
            replacement=desired[target];rrefs=trefs.get(target*4,[]);target+=1
            if w==replacement and refs.get(i*4,[])==rrefs:direct+=1;continue
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=FN,offset=hex(i*4),expected='0x%08X'%w,replacement='0x%08X'%replacement,expected_relocations=spec(refs.get(i*4,[])),replacement_relocations=spec(rrefs),omit='true'if omit else'false',note='Normalize proved point entity-scan argument setup, private RA/home allocation and return schedule')
        rows.append(row)
    assert target==14 and len(rows)==10 and direct==5 and sum(r['omit']=='true'for r in rows)==1
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items);path=O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    rules=ledger('selected-guards-v6.csv',rows);(O/'new-guard-rows-v6.json').write_text(json.dumps(rows,indent=2)+'\n')
    before=O/'before-owner.o';names=set(parse_object(selected)[1]);assert names==set(parse_object(before)[1])and len(names)==16
    for n in names-{FN}:assert payload(selected,n)==payload(before,n),n
    assert normalized_pools(selected)==normalized_pools(before)
    for kind in('generated','generic'):
        obj=assemble(emit(selected,kind,rules),'selected-v6-'+kind)
        ref=assemble(emit(selected,kind,B/'conker/retail_word_patches.us.csv',function_objects={FN:original}),'original-substitution-v6-'+kind)
        assert obj.read_bytes()==ref.read_bytes()and payload(obj,FN)==payload(original,FN)
        for n in names-{FN}:assert payload(obj,n)==payload(B/'conker/build/src/game/generated_D3040.c.o',n),n
        assert alloc_pools(obj)==alloc_pools(B/'conker/build/src/game/generated_D3040.c.o')
        syms={n:r for _,n,r,_ in symbol_rows(obj.read_bytes())if n};assert syms['func_150A67D0'][1]==syms['func_150A6760'][1]+112 and syms['func_150A67D0'][2]==0
    assert(O/'selected-v6-generated.o').read_bytes()==(O/'selected-v6-generic.o').read_bytes()
    controls=[]
    for label,field,value in(('word','expected','0x00000000'),('binding','expected_relocations','R_MIPS_HI16:D_800BE9C0')):
        changed=[dict(row)for row in rows];changed[0][field]=value;bad=ledger('negative-v6-'+label+'.csv',changed)
        for kind in('generated','generic'):
            try:emit(selected,kind,bad)
            except ValueError as e:assert 'stale'in str(e);controls.append([label,kind])
            else:raise AssertionError(('Accepted stale guard',label,kind))
    caller=(B/'conker/src/game/generated_13BB20.c').read_text();a='s32 func_150A64C8(s16, s16, s32 *, s32);';b='func_150A64C8(intX, intZ, &value, (s32)y);';assert caller.count(a)==caller.count(b)==1
    caller=caller.replace(a,'s32 func_150A64C8(s32, s32, s32 *, s32);').replace(b,'func_150A64C8((s16)intX, (s16)intZ, &value, (s32)y);')
    csource=O/'selected-caller-v6.c';csource.write_text(caller);previous=owner.SOURCE;owner.SOURCE='src/game/generated_13BB20.c'
    prior=compile_actual(B/'conker/src/game/generated_13BB20.c','caller-before-v6',True);pobj=O/'caller-before-v6.o';pobj.write_bytes(prior.read_bytes())
    after=compile_actual(csource,'caller-after-v6',True);cobj=O/'caller-after-v6.o';cobj.write_bytes(after.read_bytes());owner.SOURCE=previous
    cnames=set(parse_object(pobj)[1]);assert cnames==set(parse_object(cobj)[1])
    for n in cnames:assert payload(pobj,n)==payload(cobj,n),n
    assert normalized_pools(pobj)==normalized_pools(cobj)
    ctext=pg.emit_padded_assembly(cobj,B/'conker/asm/13BB20.s',filename='generated_13BB20',word_patches_path=rules)
    cpadded=assemble(ctext,'selected-caller-v6-padded');assert cpadded.read_bytes()==(B/'conker/build/src/game/generated_13BB20.c.o').read_bytes()
    row=dict(passed=True,function=FN,raw_words=15,retail_words=14,frame=40,guards=10,replacements=9,omissions=1,insertions=0,direct_words=5,raw_and_padded_neighbors_fixed=15,caller_functions_fixed=len(cnames),caller_explicit_sign_narrowing_preserves_complete_padded_object=True,both_complete_padders_equal_original_substitution=True,all_allocatable_pools_fixed=True,all_retained_ASM_fixed=True,interior_67D0_export_preserved=True,stale_controls=controls,source_SHA256=sha(source),caller_source_SHA256=sha(csource),padded_owner_SHA256=sha(O/'selected-v6-generated.o'),guards_SHA256=sha(rules),source_installed=False,matching_credit=0)
    (O/'objects-qualification-v6.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
