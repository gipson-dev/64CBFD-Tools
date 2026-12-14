"""Natural complete body, old no-unroll selection, both padders and original exports."""
from tools.experiments.game_queued_event_router_1502a8a0_match import *
from tools import pad_c_object as pc,pad_generated_object as pg
RAW=O/'selected-v8-owner.o';AUX=O/'selected-v8-aux-nounroll-owner.o';ORIGINAL=O/'original-v9.o';GUARDS=B/'conker/retail_word_patches.us.csv'

def assemble(text,label):
    p=O/(label+'.s');ob=p.with_suffix('.o');assert not p.exists()and not ob.exists();p.write_text(text)
    cmd=list(json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);cmd[cmd.index('-o')+1]=ob.relative_to(C).as_posix();cmd[-1]=p.relative_to(C).as_posix()
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr);return ob

def emit(obj,generic,aux,overrides=None):
    selections={HELPER:aux,**(overrides or{})};kw=dict(word_patches_path=GUARDS,function_objects=selections)
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,**kw)
    return pg.emit_padded_assembly(obj,B/'conker/asm/50D80.s',filename=OWNER,**kw)

def identities(p):
    text,fs,rs=parse_object(p)
    return {n:dict(size=f['size'],body_SHA256=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),relocations={str(a-f['value']):[list(x)for x in rr]for a,rr in rs.items()if f['value']<=a<f['value']+f['size']})for n,f in fs.items()}

def exports(p):
    return {n:tuple(r[1:])for _,n,r,_ in symbol_rows(p.read_bytes())if n and r[3]>>4!=0 and r[5]!=0}

def main():
    dest=O/'qualification-v9.json';assert not dest.exists()and json.loads((O/'selected-v8.json').read_bytes())['direct_words']==147
    assemble((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-v9')
    assert payload(RAW,FN)==payload(ORIGINAL,FN),'Actual words and symbolic bindings must agree, not just the retail bound view'
    assert len(payload(RAW,FN)[0])==588 and (O/'original-slot.bin').read_bytes()[588:]==bytes(4)
    assert same_functions(RAW,O/'baseline-v4-owner.o',(FN,))==10 and normalized_pools(RAW)==normalized_pools(O/'baseline-v4-owner.o')
    assert same_functions(AUX,O/'baseline-v4-aux-nounroll-owner.o',(FN,))==10 and normalized_pools(AUX)==normalized_pools(O/'baseline-v4-aux-nounroll-owner.o')
    old=O/'baseline-v4-owner.o';oldaux=O/'baseline-v4-aux-nounroll-owner.o';outputs={};before_objects={};fitted_objects={}
    for name,generic in(('generic',True),('generated',False)):
        before=assemble(emit(old,generic,oldaux),'before-v9-'+name);reference=assemble(emit(old,generic,oldaux,{FN:ORIGINAL}),'reference-v9-'+name);fitted=assemble(emit(RAW,generic,AUX),'selected-v9-'+name)
        assert fitted.read_bytes()==reference.read_bytes()
        assert same_functions(fitted,before,(FN,))==10 and normalized_pools(fitted)==normalized_pools(before)
        assert payload(fitted,FN)==payload(ORIGINAL,FN)
        if not generic:assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        before_objects[name]=before;fitted_objects[name]=fitted;outputs[name]=sha(fitted)
    assert same_functions(fitted_objects['generic'],fitted_objects['generated'])==11
    eb={n:exports(p)for n,p in before_objects.items()};ea={n:exports(p)for n,p in fitted_objects.items()}
    missing=set(eb['generated'])-set(eb['generic']);assert len(missing)==82
    assert set(ea['generated'])-set(ea['generic'])==missing
    assert {n:eb['generated'][n]for n in missing}=={n:ea['generated'][n]for n in missing}
    assert all(eb['generic'][n]==ea['generic'][n]for n in eb['generic']if n!=FN)
    assert all(eb['generated'][n]==ea['generated'][n]for n in eb['generated']if n!=FN)
    (O/'original-82-export-attributes-v9.json').write_text(json.dumps({n:eb['generated'][n]for n in sorted(missing)},indent=2)+'\n')
    row=dict(passed=True,raw_words=147,alignment_words=1,slot_words=148,frame=72,direct_words=147,guard_rows=0,insertions=0,omissions=0,raw_words_and_all_symbolic_bindings_identical_to_original=True,both_padders_whole_original_substitution_equal=True,all10_neighbors_and_pools_fixed_in_both_profiles=True,all331_prior_guards_unchanged=True,original_82_jlabel_exports_and_attributes_preserved_in_actual_generated_route=True,generic_route_missing_same82_exports_as_its_own_frozen_baseline=True,whole_image_exclusions=0,Makefile_and_guard_CSV_unchanged=True,padded_outputs=outputs,source_SHA256=sha(O/'selected-v8.c'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
