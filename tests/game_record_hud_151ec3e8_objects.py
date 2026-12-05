"""Both complete padders, typed placeholder preservation and stale guards."""
from pathlib import Path
import csv,io,json,struct,subprocess,sys
from tools.experiments import game_record_hud_151ec3e8_match as p
from tools.tests.game_record_hud_151ec3e8_normalize import LABEL,normalize
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_215960';MASTER=p.B/'conker/asm/215960.s';STUBS=('func_151EE184','func_151EEBE8')
def assemble(text,label):
    source,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def rels(rows):return '|'.join(kind+':'+name for kind,name in rows)if rows else'-'
def same_functions(a,b,excluded):
    names=p.parse_object(a)[1];assert set(names)==set(p.parse_object(b)[1]);fixed=[n for n in names if n not in excluded and p.payload(a,n)==p.payload(b,n)];assert len(fixed)==len(names)-len(excluded);return len(fixed)
def main():
    proof=json.loads((p.O/'closed-proof.json').read_bytes());assert proof['terminal_paths']==410 and len(proof['effective_controls'])==8
    report=json.loads((p.O/(LABEL+'-report.json')).read_bytes());selected=p.O/'selected-owner.o';assert not selected.exists();selected.write_bytes((p.R/report['raw_object']).read_bytes());(p.O/'selected-source.c').write_bytes((p.O/(LABEL+'-source.c')).read_bytes());before=p.O/'before-owner.o';original=p.O/'original-qualified.o'
    blob,refs=p.payload(selected,p.FN);normal,nrefs,_=normalize(blob,refs);truth,trefs=p.payload(original,p.FN);assert normal==truth and nrefs==trefs
    assert same_functions(before,selected,{p.FN,*STUBS})==24 and p.normalized_pools(before)==p.normalized_pools(selected)and alloc_pools(before)==alloc_pools(selected)
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;assert not any(r['function']in(p.FN,*STUBS)for r in reader);raw=struct.unpack('>153I',blob);words=struct.unpack('>152I',normal);rows=[];j=0
    for i,w in enumerate(raw):
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=p.FN,offset=hex(4*i),expected=f'0x{w:08X}',expected_relocations=rels(refs.get(4*i,[])),note='Normalize proved record-HUD address expansion, temporary roles and schedule',omit='false')
        if i in(8,12,84):row.update(replacement=f'0x{w:08X}',replacement_relocations=rels(refs.get(4*i,[])),omit='true');rows.append(row);continue
        desired=words[j];outgoing=nrefs.get(4*j,[]);row.update(replacement=f'0x{desired:08X}',replacement_relocations=rels(outgoing));changed=w!=desired or refs.get(4*i,[])!=outgoing;j+=1
        if i in(25,46):
            assert j=={25:24,46:46}[i];row.update(insert_after=f'0x{words[j]:08X}',insert_after_relocations=rels(nrefs.get(4*j,[])));changed=True;j+=1
        if changed:rows.append(row)
    assert j==152;target_count=len(rows);stub_count=0
    for name,homes in zip(STUBS,((0xafa40000,),(0xafa40000,0xafa50004))):
        value,bindings=p.payload(selected,name);assert value==struct.pack('>%dI'%(len(homes)+3),*homes,0x00001025,0x03e00008,0)and not bindings
        assert p.payload(before,name)==(bytes.fromhex('0000102503e0000800000000'),{})
        for i,w in enumerate(homes):
            row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=name,offset=hex(4*i),expected=f'0x{w:08X}',replacement=f'0x{w:08X}',expected_relocations='-',replacement_relocations='-',note='Omit unused incoming argument home from typed unrecovered HUD service placeholder',omit='true');rows.append(row);stub_count+=1
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items);path=p.O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    guards=ledger('selected-guards.csv',rows);(p.O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n');padded={}
    for phase,obj,rules in(('before',before,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,guards)):
        for kind in('generic','generated'):
            text=pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=rules)if kind=='generic'else pg.emit_padded_assembly(obj,MASTER,filename=OWNER,word_patches_path=rules);padded[phase,kind]=assemble(text,phase+'-'+kind)
    assert padded['before','generated'].read_bytes()==(p.B/'conker/build/src/game/generated_215960.c.o').read_bytes()
    for kind in('generic','generated'):
        text=pc.emit_padded_assembly(before,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original})if kind=='generic'else pg.emit_padded_assembly(before,MASTER,filename=OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original});reference=assemble(text,'original-substitution-'+kind);assert reference.read_bytes()==padded['selected',kind].read_bytes()and same_functions(padded['before',kind],reference,{p.FN})==26
    controls=[]
    for name,field,value in(('word','expected','0x10000071'),('binding','expected_relocations','R_MIPS_HI16:D_80090060')):
        bad=[dict(r)for r in rows];assert bad[0][field]!=value;bad[0][field]=value;rules=ledger('negative-'+name+'.csv',bad)
        for kind in('generic','generated'):
            try:
                if kind=='generic':pc.emit_padded_assembly(selected,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=rules)
                else:pg.emit_padded_assembly(selected,MASTER,filename=OWNER,word_patches_path=rules)
            except ValueError as ex:assert 'stale'in str(ex);controls.append([name,kind])
            else:raise AssertionError(('Stale guard accepted',name,kind))
    result=dict(function=p.FN,raw_words=153,retail_words=152,frame=48,target_guards=target_count,typed_placeholder_home_omissions=stub_count,insertions=2,target_omissions=3,old_guard_bytes_preserved=len(old),all_24_other_raw_functions_fixed=True,all_26_padded_neighbors_fixed=True,GLOBAL_ASM_function_unchanged=True,both_typed_service_placeholders_remain_identical=True,all_allocatable_raw_pools_and_register_metadata_equal=True,both_complete_padders_equal_independent_original_substitution=True,effective_controls=controls,relocations=sum(map(len,nrefs.values())),source_sha256=p.sha(p.O/'selected-source.c'),padded_owner_sha256=p.sha(p.O/'selected-generated.o'),guards_sha256=p.sha(guards),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
