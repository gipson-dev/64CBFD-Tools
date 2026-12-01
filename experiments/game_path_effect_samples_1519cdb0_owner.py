"""Requalify the strict pool signature and compare both complete owner padders."""
import csv,hashlib,importlib.util,io,json,struct,subprocess,sys
from pathlib import Path
from tools.experiments import game_path_effect_samples_1519cdb0_compile as r
from tools.experiments import game_path_effect_samples_1519cdb0_packet as target_packet
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
OWNER='generated_1C2C60';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,label):
    label='replay-'+label
    src=r.O/(label+'.s');obj=src.with_suffix('.o');src.write_text(text)
    p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=r.R,capture_output=True,text=True)
    assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr
    return obj
def main():
    target_packet.prepare()
    selection=json.loads((r.O/'selection.json').read_bytes())
    assert selection['words']==110 and selection['direct_words']==107
    proof=json.loads((r.O/'replay-scheduling-proof.json').read_bytes())
    assert proof['changed_scheduling_words']==3 and len(proof['effective_controls'])==4
    before=r.O/'baseline-recipe-owner.o';raw=r.O/'selected-owner.o'
    assert r.same_functions(before,raw,{r.FN})==68
    assert r.normalized_pools(before)==r.normalized_pools(raw)
    manifest_name='game_actor_ring_proximity_151987cc_manifest.json'
    oldpath=r.B/'tools/experiments'/manifest_name
    old=json.loads(oldpath.read_bytes());new=dict(old)
    text,functions,relocations=pg.parse_object(raw)
    new['raw_text_sha256']=hashlib.sha256(text).hexdigest()
    new['raw_owner_functions']={name:dict(value=s['value'],size=s['size'],
        sha256=hashlib.sha256(text[s['value']:s['value']+s['size']]).hexdigest())
        for name,s in functions.items()}
    new['raw_text_relocations']={str(at):[list(row) for row in rows] for at,rows in relocations.items()}
    assert set(new['raw_owner_functions'])==set(old['raw_owner_functions'])
    for name,row in old['raw_owner_functions'].items():
        if name!=r.FN:assert row==new['raw_owner_functions'][name],name
    assert old['raw_owner_functions'][r.FN]['size']==24
    assert new['raw_owner_functions'][r.FN]['size']==440
    base=functions[r.FN]['value'];oldrefs=old['raw_text_relocations']
    assert {k:v for k,v in new['raw_text_relocations'].items() if int(k)<base}==oldrefs
    assert {int(k)-base: v for k,v in new['raw_text_relocations'].items() if int(k)>=base}=={
        112:[['R_MIPS_HI16','D_800CC2D0']],132:[['R_MIPS_LO16','D_800CC2D0']],344:[['R_MIPS_26','func_1505D1C4']]}
    proposed=r.O/'replay-proposed-pool-manifest.json'
    proposed.write_text(json.dumps(new,indent=2)+'\n')
    helper_before=(r.B/'tools/check_actor_ring_proximity_151987cc_pool.py').read_text()
    old_literal='MANIFEST = "'+manifest_name+'"'
    replacement='MANIFEST = '+repr(str(proposed))
    assert helper_before.count(old_literal)==1
    helper=r.O/'replay-qualified_pool_helper.py';helper.write_text(helper_before.replace(old_literal,replacement))
    assert helper.read_text().replace(replacement,old_literal)==helper_before
    spec=importlib.util.spec_from_file_location('qualified_pool',helper)
    pool=importlib.util.module_from_spec(spec);spec.loader.exec_module(pool)
    poolproof=pool.verify(raw);assert poolproof['complete_owner_pinned']
    bound=assemble(pool.bind_assembly(raw),'selected-bound-owner')
    assert r.same_functions(raw,bound,{r.FN,'func_151987CC'})==67
    # Rebinding changes only the existing ring-proximity literal's two references;
    # target words and its three external bindings are unchanged.
    assert r.payload(raw,r.FN)==r.payload(bound,r.FN)
    before_bound=r.O/'before-bound-owner.o'
    assert r.same_functions(before_bound,bound,{r.FN})==68
    assert r.normalized_pools(before_bound)==r.normalized_pools(bound)
    layout=r.B/'conker/retail_layout.us.txt';assembly=r.O/'original-owner.s'
    oldguards=r.B/'conker/retail_word_patches.us.csv';guards=r.O/'replay-proposed-guards.csv'
    def emit(kind,manifest=guards,override=None):
        if kind=='generic':
            return restore_labels(pc.emit_padded_assembly(bound,layout,OWNER,word_patches_path=manifest,function_objects=override),assembly)
        return pg.emit_padded_assembly(bound,assembly,filename=OWNER,word_patches_path=manifest,function_objects=override)
    outputs=[];expected=r.payload(r.O/'replay-original-target.o',r.FN)
    for kind in ('generic','generated'):
        obj=assemble(emit(kind),'selected-'+kind+'-owner')
        original=assemble(emit(kind,oldguards,{r.FN:r.O/'replay-original-target.o'}),'independent-original-'+kind+'-owner')
        assert obj.read_bytes()==original.read_bytes(),kind
        assert r.payload(obj,r.FN)==expected
        assert r.same_functions(r.O/'before-owner.o',obj,{r.FN})==68
        assert r.normalized_pools(r.O/'before-owner.o')==r.normalized_pools(obj)
        outputs.append(obj)
    assert outputs[0].read_bytes()==outputs[1].read_bytes()
    prior=oldguards.read_bytes();fields=next(csv.reader(io.StringIO(prior.decode())))
    rows=list(csv.DictReader(io.StringIO(guards.read_bytes()[len(prior):].decode()),fieldnames=fields))
    assert len(rows)==3 and all(not x['insert_after'] and x['omit']=='false' for x in rows)
    rows[0]['expected']=hex(int(rows[0]['expected'],0)^1)
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=fields,lineterminator='\n').writerows(rows)
    negative=r.O/'replay-stale-expected-guards.csv';negative.write_bytes(prior+stream.getvalue().encode())
    controls=[]
    for kind in ('generic','generated'):
        try:emit(kind,negative)
        except ValueError:controls.append(kind+'-stale-expected-word')
        else:raise AssertionError(('Stale guard accepted',kind))
    q=dict(function=r.FN,raw_body_words=110,retail_body_words=110,retail_slot_words=112,alignment_words=2,frame=120,
        direct_words=107,guard_rows=3,insertions=0,omissions=0,both_complete_padders_equal=True,
        independent_original_substitution_whole_owner_every_byte_equal=True,raw_and_padded_neighbors=68,
        literal_pools_unchanged=True,pool_binding_helper_algorithm_unchanged=True,pool_manifest_changes_confined_to_target=True,
        unchanged_verified_ring_proximity=poolproof,negative_controls=controls,
        source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(outputs[0]),
        proposed_guard_SHA256=sha(guards),proposed_pool_manifest_SHA256=sha(proposed),source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
