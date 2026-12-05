"""Both complete owner padders and independent original-assembly substitution."""
from pathlib import Path
import csv,io,json,struct,subprocess,sys
from tools.experiments import game_trail_history_update_151b7998_match as p
from tools.tests.game_trail_history_update_151b7998_normalize import normalize
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER=p.OWNER;MASTER=p.B/'conker/asm/1E37D0.s'
def assemble(text,label):
    source,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def rels(rows):return '|'.join(kind+':'+name for kind,name in rows)if rows else'-'
def same_functions(a,b):
    names=p.parse_object(a)[1];assert set(names)==set(p.parse_object(b)[1]);fixed=[n for n in names if n!=p.FN and p.payload(a,n)==p.payload(b,n)];assert len(fixed)==len(names)-1==16;return len(fixed)
def main():
    proof=json.loads((p.O/'closed-proof.json').read_bytes());assert proof['terminal_segments']==120 and len(proof['effective_controls'])==8
    report=json.loads((p.O/'selected-report.json').read_bytes());selected=p.O/'selected-owner.o'
    if selected.exists():assert selected.read_bytes()==(p.R/report['raw_object']).read_bytes()
    else:selected.write_bytes((p.R/report['raw_object']).read_bytes())
    original=p.O/'original-qualified.o';before=p.O/'before-owner.o';blob,refs=p.payload(selected,p.FN);normal,nrefs,prov=normalize(blob,refs);assert(normal,nrefs)==p.payload(original,p.FN)
    assert same_functions(before,selected)==16 and p.normalized_pools(before)==p.normalized_pools(selected)
    metadata_before,metadata_after=alloc_pools(before),alloc_pools(selected);assert set(metadata_before)==set(metadata_after)=={'.reginfo'}
    x,y=metadata_before['.reginfo'],metadata_after['.reginfo'];assert x[:4]==y[:4]and x[5:]==y[5:]
    a,b=struct.unpack('>6I',x[4]),struct.unpack('>6I',y[4]);assert a==(0xa301fffe,0,0xffff7ffd,0,0,0x7ff0)and b==(0xa301fffe,0,0xffffffff,0,0,0x7ff0)
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;assert not any(r['function']==p.FN for r in reader)
    raw=struct.unpack('>166I',blob);words=struct.unpack('>168I',normal);inserted={91,95,114};omitted={155};ordinary=[i for i in range(168)if i not in inserted];rows=[];cursor=0
    for s in range(166):
        if s in omitted:
            row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=p.FN,offset=hex(4*s),expected=f'0x{raw[s]:08X}',replacement=f'0x{raw[s]:08X}',expected_relocations=rels(refs.get(4*s,[])),replacement_relocations='-',note='Fold proved BEQ plus unconditional backedge into one BNEL',omit='true');rows.append(row);continue
        i=ordinary[cursor];cursor+=1;incoming,outgoing=refs.get(4*s,[]),nrefs.get(4*i,[]);extra=words[i+1]if i+1 in inserted else None
        if raw[s]==words[i]and incoming==outgoing and extra is None:continue
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=p.FN,offset=hex(4*s),expected=f'0x{raw[s]:08X}',replacement=f'0x{words[i]:08X}',expected_relocations=rels(incoming),replacement_relocations=rels(outgoing),note='Normalize proved trail distance roles, private phi stores, frame and schedule',omit='false')
        if extra is not None:row.update(insert_after=f'0x{extra:08X}',insert_after_relocations=rels(nrefs.get(4*(i+1),[])))
        rows.append(row)
    assert cursor==165 and sum(bool(r['insert_after'])for r in rows)==3 and sum(r['omit']=='true'for r in rows)==1
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items);path=p.O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    guards=ledger('selected-guards.csv',rows);(p.O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n')
    def emit(obj,kind,rules,**extra):return pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=rules,**extra)if kind=='generic'else pg.emit_padded_assembly(obj,MASTER,filename=OWNER,word_patches_path=rules,**extra)
    padded={}
    for phase,obj,rules in(('before',before,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,guards)):
        for kind in('generic','generated'):padded[phase,kind]=assemble(emit(obj,kind,rules),phase+'-'+kind)
    assert padded['before','generated'].read_bytes()==(p.B/'conker/build/src/game/generated_1E37D0.c.o').read_bytes()
    for kind in('generic','generated'):
        reference=assemble(emit(before,kind,p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original}),'original-substitution-'+kind)
        assert reference.read_bytes()==padded['selected',kind].read_bytes()and same_functions(padded['before',kind],reference)==16
    controls=[]
    for name,field,value in(('word','expected','0x10000071'),('binding','expected_relocations','R_MIPS_HI16:guMtxIdentF')):
        bad=[dict(r)for r in rows];assert bad[0][field]!=value;bad[0][field]=value;rules=ledger('negative-'+name+'.csv',bad)
        for kind in('generic','generated'):
            try:emit(selected,kind,rules)
            except ValueError as ex:assert 'stale'in str(ex);controls.append([name,kind])
            else:raise AssertionError(('Stale guard accepted',name,kind))
    inserted_controls=[]
    for number,row in enumerate(r for r in rows if r['insert_after']):
        bad=[dict(r)for r in rows];at=next(i for i,r in enumerate(bad)if r['offset']==row['offset']);bad[at]['insert_after']=f"0x{int(row['insert_after'],16)^1:08X}";rules=ledger('negative-insertion-'+str(number)+'.csv',bad)
        for kind in('generic','generated'):
            mutant=assemble(emit(selected,kind,rules),'negative-insertion-'+str(number)+'-'+kind);assert p.payload(mutant,p.FN)!=p.payload(original,p.FN);inserted_controls.append([number,kind])
    row=dict(function=p.FN,raw_words=166,retail_words=168,raw_frame=80,retail_frame=72,target_guards=len(rows),insertions=3,omissions=1,logical_insertions=[91,95,114],omitted_raw_branch=155,private_phi_store_folding_proved=True,all_16_raw_and_padded_neighbors_fixed=True,raw_nonmetadata_data_pools_fixed=True,explicit_register_metadata=dict(old_CPR1_mask='0xFFFF7FFD',new_CPR1_mask='0xFFFFFFFF',added_mask_bits=[1,15],other_fields_fixed=True),both_complete_padders_equal_independent_original_substitution=True,effective_stale_guard_controls=controls,effective_inserted_word_byte_controls=inserted_controls,relocations=sum(map(len,nrefs.values())),source_sha256=p.sha(p.O/'selected-source.c'),padded_owner_sha256=p.sha(p.O/'selected-generated.o'),guards_sha256=p.sha(guards),old_guard_prefix_bytes=len(old),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
