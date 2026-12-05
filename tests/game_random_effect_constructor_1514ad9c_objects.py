"""Complete 36-function owner padding and independent retail substitution."""
import csv,io,json,struct,sys
from tools.experiments import game_random_effect_constructor_1514ad9c_match as p
from tools.tests.game_random_effect_constructor_1514ad9c_programs import normalize,SWAPS
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_176A00';MASTER=p.B/'conker/asm/176A00.s'
def assemble(text,label):
    src,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    q=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text().replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
    original=assemble(text,'original-target-qualified');before,selected=p.O/'before-owner.o',p.O/'selected-owner.o';truth,desired=p.payload(original,p.FN);blob,refs=p.payload(selected,p.FN)
    raw=list(struct.unpack('>118I',blob));normal=normalize(raw);assert struct.pack('>118I',*normal)==truth and refs==desired
    assert p.same_functions(before,selected,{p.FN})==35 and p.normalized_pools(before)==p.normalized_pools(selected)and alloc_pools(before)==alloc_pools(selected)
    assert(p.O/'before-normalized-diagnostics.txt').read_bytes()==(p.O/'selected-normalized-diagnostics.txt').read_bytes()
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;existing=list(reader);assert not any(r['function']==p.FN for r in existing);rows=[]
    for i,(expected,replacement)in SWAPS.items():
        assert raw[i]==expected and i*4 not in refs and normal[i]==replacement;row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=p.FN,offset=hex(4*i),expected=f'0x{expected:08X}',replacement=f'0x{replacement:08X}',expected_relocations='-',replacement_relocations='-',note='Preserve retail ordering of independent random-effect resource halfword stores',omit='false');rows.append(row)
    def ledger(name,entries):
        s=io.StringIO(newline='');csv.DictWriter(s,fields,lineterminator='\n').writerows(entries);path=p.O/name;assert not path.exists();path.write_bytes(old+s.getvalue().encode());return path
    guards=ledger('selected-guards.csv',rows);(p.O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n');padded={}
    for phase,obj,rules in(('before',before,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,guards)):
        for kind in('generic','generated'):
            code=pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=rules)if kind=='generic'else pg.emit_padded_assembly(obj,MASTER,filename=OWNER,word_patches_path=rules);padded[phase,kind]=assemble(code,phase+'-'+kind)
    assert padded['before','generated'].read_bytes()==(p.O/'before-padded-owner.o').read_bytes()
    for kind in('generic','generated'):
        code=pc.emit_padded_assembly(before,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original})if kind=='generic'else pg.emit_padded_assembly(before,MASTER,filename=OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original})
        reference=assemble(code,'original-substitution-'+kind);assert reference.read_bytes()==padded['selected',kind].read_bytes()and p.payload(reference,p.FN)==(truth,desired)and p.same_functions(padded['before',kind],reference,{p.FN})==35
    controls=[]
    for name,field,value in(('word','expected','0xA7AD0050'),('binding','expected_relocations','R_MIPS_HI16:D_800A57CC')):
        badrows=[dict(r)for r in rows];badrows[0][field]=value;bad=ledger('negative-'+name+'.csv',badrows)
        for kind in('generic','generated'):
            try:
                if kind=='generic':pc.emit_padded_assembly(selected,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=bad)
                else:pg.emit_padded_assembly(selected,MASTER,filename=OWNER,word_patches_path=bad)
            except ValueError as exc:assert 'stale'in str(exc)and p.FN in str(exc);controls.append(dict(control=name,padder=kind,rejected=True))
            else:raise AssertionError(('Stale guard accepted',name,kind))
    row=dict(function=p.FN,raw_words=118,retail_words=118,frame=120,raw_byte_exact=False,raw_same_index_words=116,new_guards=2,only_independent_private_halfword_store_order=True,insertions=0,omissions=0,old_guard_bytes_preserved=len(old),unchanged_raw_and_padded_neighbors=35,ABI_only_provider_stub_raw_bytes_unchanged=True,provider_matching_credit=0,pools_masks_diagnostics_fixed=True,both_complete_padders_equal_independent_original_substitution=True,complete_metadata_equal_independent_reference=True,effective_guard_controls=controls,relocations=sum(map(len,desired.values())),source_sha256=p.sha(p.O/'selected-source.c'),padded_owner_sha256=p.sha(padded['selected','generated']),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
