"""Complete owner padding, derived guards and explicit ABI-only stub audits."""
import csv,io,json,struct,sys
from tools.experiments import game_actor_resource_hit_scan_151becb8_match as p
from tools.tests.game_actor_resource_hit_scan_151becb8_programs import normalize,ORDER
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_1E73B0';MASTER=p.B/'conker/asm/1E73B0.s'
PREFIXES=dict(func_151BEEE0=[0xe7ac0000,0xafa50004,0xafa60008,0xafa7000c],func_151BF0C8=[0xafa40000],func_151BF340=[0xafa40000,0xafa50004])
def assemble(text,label):
    path,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not path.exists()and not obj.exists();path.write_text(text);q=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
    src='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text().replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN);original=assemble(src,'original-target-qualified');before,selected=p.O/'before-owner.o',p.O/'selected-owner.o';raw,refs=p.payload(selected,p.FN);truth,desired=p.payload(original,p.FN);normalized=normalize(list(struct.unpack('>119I',raw)));assert struct.pack('>119I',*normalized)==truth
    projected_refs={new*4:refs[i*4]for new,i in enumerate(ORDER)if i*4 in refs};assert projected_refs==desired
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;existing=list(reader);assert not any(row['function']==p.FN for row in existing);bindings=lambda r:';'.join(k+':'+n for k,n in r)or'-';rows=[]
    for i,w in enumerate(struct.unpack('>119I',raw)):
        a,b=refs.get(i*4,[]),projected_refs.get(i*4,[])
        if w==normalized[i]and a==b:continue
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=p.FN,offset=hex(i*4),expected=f'0x{w:08X}',replacement=f'0x{normalized[i]:08X}',expected_relocations=bindings(a),replacement_relocations=bindings(b),note='Normalize independent setup and setter schedule and closed byte-mode V0/V1 roles',omit='false');rows.append(row)
    assert len(rows)==17;out=io.StringIO(newline='');writer=csv.DictWriter(out,fields,lineterminator='\n');writer.writerows(rows);guards=p.O/'selected-guards.csv';guards.write_bytes(old+out.getvalue().encode());(p.O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n');assert guards.read_bytes().startswith(old)
    assert p.same_functions(before,selected,{p.FN,*PREFIXES})==53 and p.normalized_pools(before)==p.normalized_pools(selected)
    reference_overrides={p.FN:original};stub_rows=[]
    for name,prefix in PREFIXES.items():
        blob,bindings_before=p.payload(before,name);value,bindings_after=p.payload(selected,name);assert not bindings_before and not bindings_after and blob==struct.pack('>3I',0x00001025,0x03e00008,0);wanted=struct.pack('>'+str(len(prefix))+'I',*prefix)+blob;assert value==wanted,(name,value.hex(),wanted.hex());reference_overrides[name]=assemble(assembly(wanted,{},name),'ABI-reference-'+name);stub_rows.append(dict(function=name,before_words=3,after_words=len(value)//4,only_incoming_argument_home_stores_added=True,matching_credit=0))
    before_alloc,after_alloc=alloc_pools(before),alloc_pools(selected);assert{k:v for k,v in before_alloc.items()if k!='.reginfo'}=={k:v for k,v in after_alloc.items()if k!='.reginfo'};masks=[list(struct.unpack('>6I',a['.reginfo'][4]))for a in(before_alloc,after_alloc)]
    padded={}
    for phase,obj,ledger in(('before',before,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,guards)):
        for kind in('generic','generated'):
            text=pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=ledger)if kind=='generic'else pg.emit_padded_assembly(obj,MASTER,filename=OWNER,word_patches_path=ledger);padded[phase,kind]=assemble(text,phase+'-'+kind)
    assert padded['before','generated'].read_bytes()==(p.O/'before-padded-owner.o').read_bytes()
    for kind in('generic','generated'):
        text=pc.emit_padded_assembly(before,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects=reference_overrides)if kind=='generic'else pg.emit_padded_assembly(before,MASTER,filename=OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects=reference_overrides);reference=assemble(text,'original-substitution-'+kind);assert reference.read_bytes()==padded['selected',kind].read_bytes();assert p.payload(reference,p.FN)==(truth,desired);assert p.same_functions(padded['before',kind],reference,{p.FN,*PREFIXES})==53
    controls=[]
    for control,field,new in(('word','expected','0x27BDFF51'),('binding','expected_relocations','R_MIPS_HI16:D_800CC260')):
        changed=[dict(row)for row in rows];changed[0][field]=new;out=io.StringIO(newline='');writer=csv.DictWriter(out,fields,lineterminator='\n');writer.writerows(changed);bad=p.O/('negative-'+control+'.csv');bad.write_bytes(old+out.getvalue().encode())
        for kind in('generic','generated'):
            try:
                if kind=='generic':pc.emit_padded_assembly(selected,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=bad)
                else:pg.emit_padded_assembly(selected,MASTER,filename=OWNER,word_patches_path=bad)
            except ValueError as exc:assert 'stale'in str(exc)and p.FN in str(exc);controls.append(dict(padder=kind,control=control,rejected=True))
            else:raise AssertionError(('Ineffective guard control',kind,control))
    report=dict(function=p.FN,raw_words=119,retail_words=119,frame=176,raw_same_index_words=102,new_guards=17,insertions=0,omissions=0,old_guard_bytes_preserved=len(old),unchanged_raw_and_padded_neighbors=53,ABI_only_stub_changes=stub_rows,raw_register_masks=masks,raw_other_allocated_sections_and_pools_fixed=True,both_complete_padders_equal_independent_target_plus_ABI_substitution=True,complete_padded_metadata_equal_independent_reference=True,effective_guard_controls=controls,source_sha256=p.sha(p.O/'selected-source.c'),padded_owner_sha256=p.sha(padded['selected','generated']),source_installed=False,matching_credit=0);(p.O/'objects-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
