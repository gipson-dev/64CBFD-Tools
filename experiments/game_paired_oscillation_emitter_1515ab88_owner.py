"""Independent original-ASM substitution and both complete guarded padders."""
import csv,hashlib,io,json,subprocess
from tools.experiments import game_paired_oscillation_emitter_1515ab88_compile as r
from tools.experiments import game_paired_oscillation_emitter_1515ab88_packet as target_packet
from tools import pad_generated_object as pg
from tools import pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_paired_oscillation_emitter_1515ab88_block import POOL as LITERALS
OWNER='generated_185560';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,label):
    label='replay-'+label
    src=r.O/(label+'.s');obj=src.with_suffix('.o');src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=r.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj
def main():
    target_packet.prepare()
    raw=r.O/'selected-owner.o';before=r.O/'baseline-recipe-owner.o';guards=r.O/'replay-proposed-guards.csv';old=r.B/'conker/retail_word_patches.us.csv';assembly=r.O/'original-owner.s'
    assert r.same_functions(before,raw,{r.FN})==36
    assert r.normalized_pools(before)['.data']==r.normalized_pools(raw)['.data']
    assert sections(raw)['.rodata'][1]==LITERALS
    proof=json.loads((r.O/'replay-guard-proof.json').read_bytes());assert proof['normalization_proved']and proof['guard_rows']==13
    def emit(kind,manifest=guards,override=None):
        if kind=='generic':return restore_labels(pc.emit_padded_assembly(raw,r.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=manifest,function_objects=override),assembly)
        return pg.emit_padded_assembly(raw,assembly,filename=OWNER,word_patches_path=manifest,function_objects=override)
    outputs=[]
    for kind in('generic','generated'):
        obj=assemble(emit(kind),'selected-'+kind+'-owner')
        independent=assemble(emit(kind,old,{r.FN:r.O/'replay-original-target.o'}),'independent-original-'+kind+'-owner')
        assert obj.read_bytes()==independent.read_bytes()
        assert r.payload(obj,r.FN)==r.payload(r.O/'replay-original-target.o',r.FN)
        assert r.same_functions(r.O/'before-owner.o',obj,{r.FN})==36
        assert r.normalized_pools(r.O/'before-owner.o')==r.normalized_pools(obj)
        outputs.append(obj)
    assert outputs[0].read_bytes()==outputs[1].read_bytes()
    prior=old.read_bytes();fields=next(csv.reader(io.StringIO(prior.decode())));rows=list(csv.DictReader(io.StringIO(guards.read_bytes()[len(prior):].decode()),fieldnames=fields))
    assert len(rows)==13 and sum(bool(x['insert_after'])for x in rows)==0 and all(not x['omit']or x['omit']=='false'for x in rows)
    rows[0]['expected']=hex(int(rows[0]['expected'],0)^1);stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=fields,lineterminator='\n').writerows(rows)
    stale=r.O/'replay-stale-expected-guards.csv';stale.write_bytes(prior+stream.getvalue().encode());controls=[]
    for kind in('generic','generated'):
        try:emit(kind,stale)
        except ValueError:controls.append(kind+'-stale-expected')
        else:raise AssertionError(kind)
    q=dict(function=r.FN,raw_body_words=257,retail_body_words=257,retail_slot_words=258,alignment_words=1,raw_frame=272,retail_frame=272,
        guard_rows=13,insertions=0,inserted_words_are_NOPs=True,omissions=0,verified_raw_literal_bytes=48,
        both_complete_padders_equal=True,independent_original_substitution_whole_owner_every_byte_equal=True,
        raw_and_padded_neighbors=36,padded_literal_pools_unchanged=True,negative_controls=controls,
        source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(outputs[0]),proposed_guard_SHA256=sha(guards),source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
