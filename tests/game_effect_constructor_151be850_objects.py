"""Qualify complete owner padding and the separate, byte-identical C caller."""
import csv,io,json,struct,sys
from tools.experiments import game_effect_constructor_151be850_match as p
from tools.tests.game_effect_constructor_151be850_programs import normalize
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_1E73B0';MASTER=p.B/'conker/asm/1E73B0.s'

def assemble(text,label):
    src,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    q=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=p.R,capture_output=True,text=True)
    (p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj

def main():
    original=p.O/'inventory-original.o';before,selected=p.O/'before-owner.o',p.O/'selected-owner.o';truth,desired=p.payload(original,p.FN);blob,refs=p.payload(selected,p.FN)
    raw=list(struct.unpack('>181I',blob));normal=normalize(raw);assert struct.pack('>180I',*normal)==truth
    order=json.loads((p.O/'projection-recipe.json').read_bytes())['order'];projected={i*4:refs[j*4]for i,j in enumerate(order)if j*4 in refs};assert projected==desired
    assert p.same_functions(before,selected,{p.FN})==56 and p.normalized_pools(before)==p.normalized_pools(selected)
    a,b=alloc_pools(before),alloc_pools(selected);assert a==b,('Allocated sections',a.keys(),b.keys())
    assert(p.O/'before-normalized-diagnostics.txt').read_bytes()==(p.O/'selected-normalized-diagnostics.txt').read_bytes()
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;existing=list(reader);assert not any(row['function']==p.FN for row in existing)
    bindings=lambda r:';'.join(k+':'+n for k,n in r)or '-';rows=[]
    for i,word in enumerate(raw):
        omitted=i==180;x,y=refs.get(i*4,[]),projected.get(i*4,[]);replacement=0 if omitted else normal[i]
        if not omitted and word==replacement and x==y:continue
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=p.FN,offset=hex(i*4),expected=f'0x{word:08X}',replacement=f'0x{replacement:08X}',expected_relocations=bindings(x),replacement_relocations=bindings(y),note='Normalize effect constructor register scheduling and remove its one redundant delay no-op',omit='true'if omitted else'false');rows.append(row)
    def ledger(name,entries):
        s=io.StringIO(newline='');csv.DictWriter(s,fields,lineterminator='\n').writerows(entries);path=p.O/name;assert not path.exists();path.write_bytes(old+s.getvalue().encode());return path
    guards=ledger('selected-guards.csv',rows);(p.O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n')
    padded={}
    for phase,obj,rules in(('before',before,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,guards)):
        for kind in('generic','generated'):
            text=pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=rules)if kind=='generic'else pg.emit_padded_assembly(obj,MASTER,filename=OWNER,word_patches_path=rules)
            padded[phase,kind]=assemble(text,phase+'-'+kind)
    assert padded['before','generated'].read_bytes()==(p.O/'before-padded-owner.o').read_bytes()
    for kind in('generic','generated'):
        text=pc.emit_padded_assembly(before,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original})if kind=='generic'else pg.emit_padded_assembly(before,MASTER,filename=OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original})
        reference=assemble(text,'original-substitution-'+kind);assert reference.read_bytes()==padded['selected',kind].read_bytes()and p.payload(reference,p.FN)==(truth,desired)
        assert p.same_functions(padded['before',kind],reference,{p.FN})==56
    ca,cb=p.O/'before-caller-owner.o',p.O/'selected-caller-owner.o'
    assert p.same_functions(ca,cb,set())==32 and p.normalized_pools(ca)==p.normalized_pools(cb)and alloc_pools(ca)==alloc_pools(cb)
    caller_padded=[]
    for phase,obj in(('before',ca),('selected',cb)):
        text=pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt','game_40490',rodata_symbol='jtbl_800965E4_game',word_patches_path=guards)
        caller_padded.append(assemble(text,phase+'-caller-padded'))
    assert caller_padded[0].read_bytes()==caller_padded[1].read_bytes()==(p.B/'conker/build/src/game_40490.c.o').read_bytes()
    controls=[]
    for name,field,value in(('word','expected','0x27BDFF51'),('binding','expected_relocations','R_MIPS_HI16:D_800CC260')):
        changed=[dict(row)for row in rows];changed[0][field]=value;bad=ledger('negative-'+name+'.csv',changed)
        for kind in('generic','generated'):
            try:
                if kind=='generic':pc.emit_padded_assembly(selected,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=bad)
                else:pg.emit_padded_assembly(selected,MASTER,filename=OWNER,word_patches_path=bad)
            except ValueError as exc:assert 'stale'in str(exc)and p.FN in str(exc);controls.append(dict(control=name,padder=kind,rejected=True))
            else:raise AssertionError(('Ineffective guard control',name,kind))
    report=dict(function=p.FN,raw_words=181,retail_words=180,frame=200,raw_byte_exact=False,raw_same_index_words=47,new_guards=len(rows),insertions=0,omissions=1,nonempty_operation_bijection=True,only_extra_source_nop_removed=True,old_guard_bytes_preserved=len(old),unchanged_raw_and_padded_neighbors=56,all32_separate_caller_functions_raw_padded_and_metadata_fixed=True,pools_register_masks_diagnostics_fixed=True,both_complete_padders_equal_independent_original_substitution=True,complete_metadata_equal_independent_reference=True,effective_guard_controls=controls,relocations=sum(map(len,desired.values())),source_sha256=p.sha(p.O/'selected-source.c'),caller_source_sha256=p.sha(p.O/'selected-caller-source-v2.c'),padded_owner_sha256=p.sha(padded['selected','generated']),padded_caller_owner_sha256=p.sha(caller_padded[1]),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
