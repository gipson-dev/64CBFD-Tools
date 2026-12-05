"""Both complete padders, three guarded insertions and independent retail substitution."""
from pathlib import Path
import csv,io,json,struct,subprocess,sys
from tools.experiments import game_actor_trail_update_151b65d4_match as p
from tools.tests.game_actor_trail_update_151b65d4_normalize import LABEL,normalize
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_1E37D0';MASTER=p.B/'conker/asm/1E37D0.s'
def assemble(text,label):
    source,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def rels(rows):return '|'.join(kind+':'+name for kind,name in rows)if rows else'-'
def same_functions(a,b):
    names=p.parse_object(a)[1];assert set(names)==set(p.parse_object(b)[1]);fixed=[n for n in names if n!=p.FN and p.payload(a,n)==p.payload(b,n)];assert len(fixed)==len(names)-1;return len(fixed)
def target_register_metadata(before,selected):
    a,b=alloc_pools(before),alloc_pools(selected);assert set(a)==set(b)=={'.reginfo'};x,y=a['.reginfo'],b['.reginfo'];assert x[:4]==y[:4]and x[5:]==y[5:]
    old,new=struct.unpack('>6I',x[4]),struct.unpack('>6I',y[4]);assert old==(0xa301fffe,0,0xd3ff5,0,0,0x7ff0)and new==(0xa301fffe,0,0xffff7ffd,0,0,0x7ff0)
    return dict(section='.reginfo',old_cpr1_mask=hex(old[2]),new_cpr1_mask=hex(new[2]),added_compiler_cpr1_mask_bits=[i for i in range(32)if new[2]>>i&1 and not old[2]>>i&1],other_fields_fixed=True)
def main():
    proof=json.loads((p.O/'closed-proof.json').read_bytes());assert proof['terminal_segments']==62 and len(proof['effective_controls'])==8
    report=json.loads((p.O/(LABEL+'-report.json')).read_bytes());selected=p.O/'selected-owner.o'
    for target,source in((selected,p.R/report['raw_object']),(p.O/'selected-source.c',p.O/(LABEL+'-source.c'))):
        if target.exists():assert target.read_bytes()==source.read_bytes()
        else:target.write_bytes(source.read_bytes())
    before=p.O/'before-owner.o';original=p.O/'original-qualified.o';blob,refs=p.payload(selected,p.FN);normal,nrefs,prov=normalize(blob,refs);assert(normal,nrefs)==p.payload(original,p.FN)
    assert same_functions(before,selected)==16 and p.normalized_pools(before)==p.normalized_pools(selected);metadata=target_register_metadata(before,selected)
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;assert not any(r['function']==p.FN for r in reader);raw=struct.unpack('>210I',blob);words=struct.unpack('>213I',normal);rows=[];physical_insertions={81,83,103};ordinary=[i for i in range(213)if i not in physical_insertions]
    assert len(ordinary)==210
    for s,i in enumerate(ordinary):
        incoming,outgoing=refs.get(4*s,[]),nrefs.get(4*i,[]);extra=words[i+1]if i+1 in physical_insertions else None
        if raw[s]==words[i]and incoming==outgoing and extra is None:continue
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=p.FN,offset=hex(4*s),expected=f'0x{raw[s]:08X}',replacement=f'0x{words[i]:08X}',expected_relocations=rels(incoming),replacement_relocations=rels(outgoing),note='Normalize proved trail roles, private cells and scheduling with three measured guarded insertions',omit='false')
        if extra is not None:row.update(insert_after=f'0x{extra:08X}',insert_after_relocations=rels(nrefs.get(4*(i+1),[])))
        rows.append(row)
    assert sum(bool(r['insert_after'])for r in rows)==3
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items);path=p.O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    guards=ledger('selected-guards.csv',rows);(p.O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n');padded={}
    def emit(obj,kind,rules,**extra):return pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=rules,**extra)if kind=='generic'else pg.emit_padded_assembly(obj,MASTER,filename=OWNER,word_patches_path=rules,**extra)
    for phase,obj,rules in(('before',before,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,guards)):
        for kind in('generic','generated'):padded[phase,kind]=assemble(emit(obj,kind,rules),phase+'-'+kind)
    assert padded['before','generated'].read_bytes()==(p.B/'conker/build/src/game/generated_1E37D0.c.o').read_bytes()
    for kind in('generic','generated'):
        reference=assemble(emit(before,kind,p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original}),'original-substitution-'+kind);assert reference.read_bytes()==padded['selected',kind].read_bytes()and same_functions(padded['before',kind],reference)==16
    controls=[]
    for name,field,value in(('word','expected','0x10000071'),('binding','expected_relocations','R_MIPS_HI16:guMtxIdentF')):
        bad=[dict(r)for r in rows];assert bad[0][field]!=value;bad[0][field]=value;rules=ledger('negative-'+name+'.csv',bad)
        for kind in('generic','generated'):
            try:emit(selected,kind,rules)
            except ValueError as ex:assert 'stale'in str(ex);controls.append([name,kind])
            else:raise AssertionError(('Stale guard accepted',name,kind))
    insertion_controls=[]
    for number,row in enumerate(r for r in rows if r['insert_after']):
        bad=[dict(r)for r in rows];at=next(i for i,r in enumerate(bad)if r['offset']==row['offset']);bad[at]['insert_after']='0x00000000';rules=ledger('negative-insertion-'+str(number)+'.csv',bad)
        for kind in('generic','generated'):
            mutant=assemble(emit(selected,kind,rules),'negative-insertion-'+str(number)+'-'+kind);assert p.payload(mutant,p.FN)!=p.payload(original,p.FN);insertion_controls.append([number,kind])
    result=dict(function=p.FN,raw_words=210,retail_words=213,frame=184,target_guards=len(rows),insertions=3,omissions=0,logical_new_instructions=[81,82,103],physical_insert_after_output_positions=sorted(physical_insertions),new_spill_reload_and_float_copy_proved=True,old_guard_bytes_preserved=len(old),all_16_raw_and_padded_neighbors_fixed=True,no_GLOBAL_ASM_owner_references=True,all_allocatable_raw_data_pools_fixed=True,explicit_target_register_metadata=metadata,both_complete_padders_equal_independent_original_substitution=True,effective_controls=controls,effective_inserted_word_controls=insertion_controls,relocations=sum(map(len,nrefs.values())),source_sha256=p.sha(p.O/'selected-source.c'),padded_owner_sha256=p.sha(p.O/'selected-generated.o'),guards_sha256=p.sha(guards),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
