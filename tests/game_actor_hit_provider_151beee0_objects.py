"""Complete owner padding with bijective source-operation guards and no exclusions."""
import csv,io,json,struct,sys
from tools.experiments import game_actor_hit_provider_151beee0_match as p
from tools.tests.game_actor_hit_provider_151beee0_programs import normalize
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_1E73B0';MASTER=p.B/'conker/asm/1E73B0.s'

def assemble(text,label):
    path,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not path.exists() and not obj.exists();path.write_text(text)
    q=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],cwd=p.R,capture_output=True,text=True)
    (p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj

def main():
    src='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text().replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
    original=assemble(src,'original-target-qualified');before,selected=p.O/'before-owner.o',p.O/'selected-owner.o';blob,refs=p.payload(selected,p.FN);truth,desired=p.payload(original,p.FN)
    raw=list(struct.unpack('>122I',blob));normal=normalize(raw);assert struct.pack('>122I',*normal)==truth
    recipe=json.loads((p.O/'projection-recipe.json').read_bytes());order=recipe['order'];projected={i*4:refs[j*4] for i,j in enumerate(order) if j*4 in refs};assert projected==desired
    assert p.same_functions(before,selected,{p.FN})==56 and p.normalized_pools(before)==p.normalized_pools(selected)
    a,b=alloc_pools(before),alloc_pools(selected);assert {k:v for k,v in a.items() if k!='.reginfo'}=={k:v for k,v in b.items() if k!='.reginfo'}
    assert (p.O/'before-normalized-diagnostics.txt').read_bytes()==(p.O/'selected-normalized-diagnostics.txt').read_bytes()
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;existing=list(reader);assert not any(row['function']==p.FN for row in existing)
    bindings=lambda r:';'.join(k+':'+n for k,n in r) or '-';rows=[]
    for i,word in enumerate(raw):
        x,y=refs.get(i*4,[]),projected.get(i*4,[])
        if word==normal[i] and x==y:continue
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=p.FN,offset=hex(i*4),expected=f'0x{word:08X}',replacement=f'0x{normal[i]:08X}',expected_relocations=bindings(x),replacement_relocations=bindings(y),note='Normalize bijective actor-hit independent private descriptor stores and equal pointer register',omit='false');rows.append(row)
    assert len(rows)==11
    def ledger(name,entries):
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fields,lineterminator='\n');writer.writerows(entries);path=p.O/name;path.write_bytes(old+stream.getvalue().encode());return path
    guards=ledger('selected-guards.csv',rows);(p.O/'new-guard-rows.json').write_bytes((json.dumps(rows,indent=2)+'\n').encode())
    padded={}
    for phase,obj,rules in (('before',before,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,guards)):
        for kind in ('generic','generated'):
            text=pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=rules) if kind=='generic' else pg.emit_padded_assembly(obj,MASTER,filename=OWNER,word_patches_path=rules)
            padded[phase,kind]=assemble(text,phase+'-'+kind)
    assert padded['before','generated'].read_bytes()==(p.O/'before-padded-owner.o').read_bytes()
    for kind in ('generic','generated'):
        text=pc.emit_padded_assembly(before,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original}) if kind=='generic' else pg.emit_padded_assembly(before,MASTER,filename=OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original})
        reference=assemble(text,'original-substitution-'+kind);assert reference.read_bytes()==padded['selected',kind].read_bytes();assert p.payload(reference,p.FN)==(truth,desired);assert p.same_functions(padded['before',kind],reference,{p.FN})==56
    controls=[]
    for name,field,value in (('word','expected','0x27BDFF51'),('binding','expected_relocations','R_MIPS_HI16:D_800CC260')):
        changed=[dict(row) for row in rows];changed[0][field]=value;bad=ledger('negative-'+name+'.csv',changed)
        for kind in ('generic','generated'):
            try:
                if kind=='generic':pc.emit_padded_assembly(selected,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=bad)
                else:pg.emit_padded_assembly(selected,MASTER,filename=OWNER,word_patches_path=bad)
            except ValueError as exc:assert 'stale' in str(exc) and p.FN in str(exc);controls.append(dict(control=name,padder=kind,rejected=True))
            else:raise AssertionError(('Ineffective guard control',name,kind))
    report=dict(function=p.FN,raw_words=122,retail_words=122,frame=200,raw_same_index_words=111,new_guards=len(rows),insertions=0,omissions=0,old_guard_bytes_preserved=len(old),unchanged_raw_and_padded_neighbors=56,pools_and_other_allocated_sections_fixed=True,raw_register_masks=[list(struct.unpack('>6I',s['.reginfo'][4])) for s in(a,b)],both_complete_padders_equal_independent_original_substitution=True,complete_metadata_equal_independent_reference=True,effective_guard_controls=controls,source_sha256=p.sha(p.O/'selected-source.c'),padded_owner_sha256=p.sha(padded['selected','generated']),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
