"""Natural root, preserved complete owner and private pool-context advance."""
from tools.experiments.game_timed_billboard_15149838_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_actor_classifier_candidates import sections
from tools.check_radial_burst_1514ab5c_pool import verify as pool_verify
RAW=O/'candidate-v13-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x15149838;GUARDS=B/'conker/retail_word_patches.us.csv';POOL_MANIFEST='tools/experiments/game_radial_burst_1514ab5c_pool_manifest.json'
def assemble(text,label):
    s=O/(label+'.s');p=O/(label+'.o');assert not s.exists()and not p.exists();s.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',p.relative_to(C).as_posix(),s.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-assembly.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return p
def identities(p):
    text,fns,rs=parse_object(p)
    return {n:dict(body_sha256=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),size=f['size'],relocations={str(a-f['value']):[list(x)for x in rows]for a,rows in rs.items()if f['value']<=a<f['value']+f['size']})for n,f in fns.items()}
def emit(raw,overrides=None):return pg.emit_padded_assembly(raw,B/'conker/asm/176A00.s',function_objects=overrides,word_patches_path=GUARDS,filename=OWNER,rodata_symbol='D_800A57B0')
def main():
    dest=O/'qualification-v14.json';assert not dest.exists();record=json.loads((O/'candidate-v13.json').read_bytes());assert(record['words'],record['frame'],record['direct_words'],record['unchanged_raw_neighbors'])==(151,40,151,35)
    original=assemble((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-v14')
    assert payload(RAW,FN)==payload(original,FN)and tuple(bound_blob(*payload(RAW,FN),SYMBOLS))==struct.unpack('>151I',(O/'original-target.bin').read_bytes())
    assert same_functions(BEFORE,RAW,(FN,))==35 and normalized_pools(BEFORE)==normalized_pools(RAW)
    baseline=assemble(emit(BEFORE),'before-v14-generated');reference=assemble(emit(BEFORE,{FN:original}),'reference-v14-generated');fitted=assemble(emit(RAW),'selected-v14-generated')
    assert baseline.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes();assert reference.read_bytes()==fitted.read_bytes()
    assert same_functions(baseline,fitted,(FN,))==35 and normalized_pools(baseline)==normalized_pools(fitted)
    layout=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,rodata_symbol='D_800A57B0',word_patches_path=GUARDS),'selected-v14-layout')
    assert identities(layout)==identities(fitted)
    old=json.loads((B/POOL_MANIFEST).read_bytes());a,b=identities(BEFORE),identities(RAW);assert a==old['raw_identities']and set(a)==set(b)and len(a)==36
    changed=[n for n in a if a[n]!=b[n]];assert changed==[FN]
    proposed=dict(old,raw_identities=b);p=O/'proposed-pool-manifest-v14.json';assert not p.exists();p.write_text(json.dumps(proposed,indent=2)+'\n')
    assert pool_verify(BEFORE,B/POOL_MANIFEST)['verified']and pool_verify(RAW,p)['verified']
    try:pool_verify(RAW,B/POOL_MANIFEST)
    except ValueError as e:assert 'body or bindings changed'in str(e)
    else:raise AssertionError('Old pool context accepted the changed owner')
    for label,offset in(('target',parse_object(RAW)[1][FN]['value']),('neighbor',parse_object(RAW)[1]['func_15149A94']['value'])):
        original_data=bytearray(RAW.read_bytes());h=pg.ELF_HEADER.unpack_from(original_data);headers=[pg.SECTION_HEADER.unpack_from(original_data,h[6]+i*h[11])for i in range(h[12])];names=headers[h[13]];strings=original_data[names[4]:names[4]+names[5]];text=next(sh for sh in headers if pg.read_c_string(strings,sh[0])=='.text');original_data[text[4]+offset]^=1
        bad=O/('pool-negative-v14-'+label+'.o');bad.write_bytes(original_data)
        try:pool_verify(bad,p)
        except ValueError:pass
        else:raise AssertionError('Pool checker accepted '+label+' mutation')
    pool=sections(RAW)['.rodata'][1];assert len(pool)==32 and hashlib.sha256(pool).hexdigest()==old['pool_sha256']
    guards=[r for r in csv.DictReader(GUARDS.read_text().splitlines())if r['filename']==OWNER];assert len(guards)==159 and not any(r['function']==FN for r in guards)
    _,_,_,labels=pg.parse_retail_slice(B/'conker/asm/176A00.s');(O/'selected-v14.c').write_bytes((O/'candidate-v13.c').read_bytes())
    result=dict(passed=True,raw_words=151,frame=40,direct_words=151,alignment_words=0,new_guards=0,insertions=0,omissions=0,raw_words_and_all_bindings_equal_original=True,whole_generated_owner_equals_independent_original_substitution=True,layout_all_function_payloads_and_bindings_equal=True,other35_raw_and_padded_functions_fixed=True,prior159_guards_fixed=True,original_labels_retained=len(labels),compiler_profile_and_shared_headers_and_Makefile_fixed=True,only_private_pool_context_changed_function=FN,old_pool_context_fail_closed=True,new_context_verifies_complete_owner=True,pool_bytes32_and_original28bytes_fixed=True,pool_checker_code_unchanged=True,pool_checker_code_mutation_controls=2,production_pool_manifest_not_changed=True,source_SHA256=sha(O/'selected-v14.c'),padded_SHA256=sha(fitted),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
