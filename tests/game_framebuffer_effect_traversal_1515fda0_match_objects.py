"""Closed FDA0 allocation/boolean normalization and complete owner/caller audit."""
from tools.experiments.game_framebuffer_effect_traversal_1515fda0_match import *
import csv,io,re
from tools.experiments import game_framebuffer_effect_traversal_1515fda0_match as owner
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
from tools.tests.game_framebuffer_effect_traversal_1515fda0_match_guest import SYMBOLS,ENTRY
OWNER='generated_18D250'

def assemble(text,label):
    src,obj=O/(label+'.s'),O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True)
    (O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj

def emit(obj,kind,rules,**kwargs):
    if kind=='generated':return pg.emit_padded_assembly(obj,B/'conker/asm/18D250.s',filename=OWNER,word_patches_path=rules,**kwargs)
    return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',filename=OWNER,word_patches_path=rules,**kwargs)

def alignment():
    # Each entry names exactly which retail word(s) replace one emitted word.
    # This is a semantic-block schedule, not a similarity-selected alignment.
    result={i:[i]for i in range(14)}
    result.update({i:[]for i in range(14,18)})
    result.update({18:[14],19:[15],20:[16,17],21:[18,19]})
    result.update({i:[i-2]for i in range(22,28)})
    result.update({28:[26,27],29:[28],30:[29],31:[30,31],32:[32,33],33:[34,35],34:[36,37],35:[38],36:[39],37:[],38:[40,41]})
    result.update({i:[i+3]for i in range(39,46)})
    result.update({46:[49,50],47:[51,52],48:[53],49:[54],50:[55],51:[56],52:[57],53:[],54:[]})
    result.update({i:[i+3]for i in range(55,83)})
    result.update({83:[86,87],84:[88,89],85:[90,91],86:[92],87:[93],88:[94],89:[95,96],90:[97,98],91:[99,100],92:[101],93:[102],94:[103],95:[104],96:[]})
    result.update({i:[i+8]for i in range(97,109)})
    assert list(sorted(result))==list(range(109))
    assert [j for i in range(109)for j in result[i]]==list(range(117))
    return result

def main():
    assert not(O/'objects-progress-v30.json').exists()
    for name in ('guest-progress-v24.json','native-progress-v26.json','ABI-progress-v27.json','caller-progress-v28.json','providers-progress-v29.json'):assert json.loads((O/name).read_bytes())['passed']
    assert sha(O/'selected-source-v23.c')=='d327cac4766b59bfc148cd565b834bf47ae9c34db262eeb80b7a7dadb8666187'
    snippet=(O/'original-target.s').read_text().replace('glabel '+FN,'.globl '+FN+'\n.type '+FN+', @function\n'+FN+':').replace('endlabel '+FN,'.size '+FN+', .-'+FN)
    original=assemble('.set noat\n.set noreorder\n.section .text,"ax"\n'+snippet,'original-v30')
    desired,desired_refs=payload(original,FN);assert tuple(bound_blob(desired,desired_refs,SYMBOLS))==struct.unpack('>117I',(O/'original-target.bin').read_bytes())
    selected=O/'selected-v23-owner.o';raw,refs=payload(selected,FN);raw=struct.unpack('>109I',raw);desired=struct.unpack('>117I',desired)
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;assert not any(row['function']==FN for row in reader)
    spec=lambda r:';'.join(kind+':'+name for kind,name in r)if r else '-'
    rows=[];direct=0
    for i,targets in alignment().items():
        replacement=desired[targets[0]]if targets else raw[i];rrefs=desired_refs.get(4*targets[0],[])if targets else[]
        if len(targets)==1 and raw[i]==replacement and refs.get(4*i,[])==rrefs:direct+=1;continue
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=FN,offset=hex(4*i),expected='0x%08X'%raw[i],replacement='0x%08X'%replacement,expected_relocations=spec(refs.get(4*i,[])),replacement_relocations=spec(rrefs),omit='false'if targets else'true',note='Normalize qualified framebuffer effect traversal saved roles, rematerialized cursor bases, equivalent byte gates and independent schedule')
        if len(targets)==2:row.update(insert_after='0x%08X'%desired[targets[1]],insert_after_relocations=spec(desired_refs.get(4*targets[1],[])))
        rows.append(row)
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items);path=O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    rules=ledger('selected-guards-v30.csv',rows);(O/'new-guard-rows-v30.json').write_text(json.dumps(rows,indent=2)+'\n')
    names=set(parse_object(selected)[1]);assert names==set(parse_object(O/'before-owner.o')[1])and len(names)==6
    for n in names-{FN}:assert payload(selected,n)==payload(O/'before-owner.o',n),n
    assert normalized_pools(selected)==normalized_pools(O/'before-owner.o')
    for kind in ('generated','generic'):
        obj=assemble(emit(selected,kind,rules),'selected-v30-'+kind)
        reference=assemble(emit(selected,kind,B/'conker/retail_word_patches.us.csv',function_objects={FN:original}),'original-substitution-v30-'+kind)
        assert obj.read_bytes()==reference.read_bytes()and payload(obj,FN)==payload(original,FN)
        for n in names-{FN}:assert payload(obj,n)==payload(B/'conker/build/src/game/generated_18D250.c.o',n),n
        assert alloc_pools(obj)==alloc_pools(B/'conker/build/src/game/generated_18D250.c.o')
    assert(O/'selected-v30-generated.o').read_bytes()==(O/'selected-v30-generic.o').read_bytes()
    controls=[]
    for label,field,value in(('word','expected','0x00000000'),('binding','expected_relocations','R_MIPS_HI16:D_800BE9C0')):
        changed=[dict(row)for row in rows];changed[0][field]=value;bad=ledger('negative-v30-'+label+'.csv',changed)
        for kind in ('generated','generic'):
            try:emit(selected,kind,bad)
            except ValueError as e:assert 'stale'in str(e);controls.append([label,kind])
            else:raise AssertionError(('Accepted stale guard',label,kind))
    caller=(B/'conker/src/init_49E0.c').read_text();marker='/* Generated placeholder declarations. */';assert caller.count(marker)==1 and 'void func_1515FDA0('not in caller
    caller=caller.replace(marker,'/* Run framebuffer effects before handing the completed task to VI. */\nvoid func_1515FDA0(void *framebuffer);\n\n'+marker)
    csource=O/'selected-caller-v30.c';csource.write_text(caller);previous=owner.SOURCE;owner.SOURCE='src/init_49E0.c'
    prior=compile_actual(B/'conker/src/init_49E0.c','caller-before-v30',False);before=O/'caller-before-v30.o';before.write_bytes(prior.read_bytes())
    after=compile_actual(csource,'caller-after-v30',False);cobj=O/'caller-after-v30.o';cobj.write_bytes(after.read_bytes());owner.SOURCE=previous
    cnames=set(parse_object(before)[1]);assert cnames==set(parse_object(cobj)[1])and len(cnames)==5
    for n in cnames:assert payload(before,n)==payload(cobj,n),n
    assert normalized_pools(before)==normalized_pools(cobj)
    cpadded=assemble(pc.emit_padded_assembly(cobj,B/'conker/retail_layout.us.txt',filename='init_49E0',word_patches_path=rules),'selected-caller-v30-padded')
    assert cpadded.read_bytes()==(B/'conker/build/src/init_49E0.c.o').read_bytes()
    result=dict(passed=True,raw_words=109,retail_words=117,frame=64,guards=len(rows),direct_words=direct,omissions=sum(r['omit']=='true'for r in rows),insertions=sum(bool(r['insert_after'])for r in rows),other_raw_and_padded_neighbors_fixed=5,all_allocatable_pools_fixed=True,both_complete_padders_equal_original_substitution=True,caller_functions_fixed=5,void_caller_prototype_preserves_entire_padded_object=True,stale_controls=controls,source_SHA256=sha(O/'selected-source-v23.c'),caller_source_SHA256=sha(csource),guard_SHA256=sha(rules),padded_owner_SHA256=sha(O/'selected-v30-generated.o'),source_installed=False,matching_credit=0)
    (O/'objects-progress-v30.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
