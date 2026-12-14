"""Natural sound dispatcher, both padders and independently assembled reference."""
from tools.experiments.game_sound_dispatch_1509eff0_match import *
import csv
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
RAW=O/'candidate-v9-owner.o';BEFORE=O/'baseline-v4-owner.o';OWNER='generated_CBDB0';C=R/'conker';GUARDS=B/'conker/retail_word_patches.us.csv'
RODATA='jtbl_8009F480_game';ENTRY=0x1509EFF0
def assemble(text,label):
    s=O/(label+'.s');p=O/(label+'.o');assert not s.exists()and not p.exists();s.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',p.relative_to(C).as_posix(),s.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    (O/(label+'-assembly.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return p
def emit(raw,overrides=None,table=None):return pg.emit_padded_assembly(raw,B/'conker/asm/CBDB0.s',function_objects=overrides,word_patches_path=GUARDS,filename=OWNER,rodata_symbol=table)
def identities(p):
    text,fs,rs=parse_object(p)
    return {n:dict(size=f['size'],body_SHA256=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),relocations={str(a-f['value']):[list(x)for x in rr]for a,rr in rs.items()if f['value']<=a<f['value']+f['size']})for n,f in fs.items()}
def main():
    dest=O/'qualification-v10.json';assert not dest.exists()
    record=json.loads((O/'candidate-v9.json').read_bytes());assert (record['words'],record['frame'],record['direct_words'])==(150,48,150)and not record['diagnostics']
    original=assemble((O/'original-target.s').read_text().replace('jtbl_8009F480','jtbl_8009F480_game').replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-v10')
    raw,refs=payload(RAW,FN);truth,trefs=payload(original,FN)
    canonical={a:[(k,RODATA if n=='.rodata'else n)for k,n in rows]for a,rows in refs.items()}
    assert raw==truth and canonical==trefs and tuple(bound_blob(raw,refs,SYMBOLS))==struct.unpack('>150I',(O/'original-target.bin').read_bytes())
    unchanged=same_functions(BEFORE,RAW,(FN,));assert unchanged==16
    oldpools=normalized_pools(BEFORE);newpools=normalized_pools(RAW)
    assert '.rodata'not in sections(BEFORE) and len(sections(RAW)['.rodata'][1])==32 and sections(RAW)['.rodata'][1][20:]==bytes(12)
    assert oldpools!=newpools
    baseline=assemble(emit(BEFORE),'before-v10-generated');reference=assemble(emit(BEFORE,{FN:original}),'reference-v10-generated');fitted=assemble(emit(RAW,table=RODATA),'selected-v10-generated')
    assert baseline.read_bytes()==(B/'conker/build/src/game/generated_CBDB0.c.o').read_bytes()
    assert reference.read_bytes()==fitted.read_bytes()
    padded_fixed=same_functions(baseline,fitted,(FN,));assert padded_fixed==16
    assert normalized_pools(baseline)==normalized_pools(fitted)
    assert payload(fitted,FN)==payload(original,FN)
    # The independent layout padder has no original jlabels; compare all
    # function payloads and bindings, then derive label exports from retail.
    layout=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS,rodata_symbol=RODATA),'selected-v10-layout')
    assert identities(layout)==identities(fitted)
    _,_,_,labels=pg.parse_retail_slice(B/'conker/asm/CBDB0.s');assert len(labels)==41
    table=sections(RAW)['.rodata'][1][:20]
    # Bind the five generated switch destinations independently to the five
    # original table words already present in the frozen complete ELF.
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,0x8009F480,20);expected=struct.unpack('>5I',elf[at:at+20])
    got=struct.unpack('>5I',table);_,fs,_=parse_object(RAW);base=fs[FN]['value']
    assert tuple(ENTRY+w-base for w in got)==expected,(got,expected)
    assert expected==(0x1509F08C,0x1509F054,0x1509F170,0x1509F1C4,0x1509F1F0)
    oldguards=[r for r in csv.DictReader(GUARDS.read_text().splitlines())if r['filename']==OWNER];assert not any(r['function']==FN for r in oldguards)
    (O/'selected-v10.c').write_bytes((O/'candidate-v9.c').read_bytes())
    report=dict(passed=True,raw_words=150,frame=48,direct_words=150,alignment_words=0,new_guard_rows=0,insertions=0,omissions=0,raw_words_and_canonical_bindings_equal=True,existing_table_binding=RODATA,generated20byte_switch_table_original_destinations_equal=True,original_table_data_unchanged=True,other_raw_functions_fixed=unchanged,other_padded_functions_fixed=padded_fixed,existing_guards=len(oldguards),original_labels=len(labels),whole_generated_owner_equals_independent_original_substitution=True,layout_function_payloads_and_bindings_equal=True,raw_pool_only_new_switch20bytes_and12zero_alignment=True,padded_pools_fixed=True,retail_profile_unchanged=True,requires_only_original_table_Make_binding=True,return_wrappers_raw_unchanged=True,source_installed=False,new_matching_credit=0,padded_SHA256=sha(fitted),source_SHA256=sha(O/'selected-v10.c'))
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
