"""Complete owner equality against independently assembled retail, through both padders."""
import csv,hashlib,io,json,subprocess
from tools.experiments import game_ten_effect_burst_1515b674_compile as r
from tools.experiments import game_ten_effect_burst_1515b674_packet as target_packet
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
OWNER='generated_188440';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,label):
    src=r.O/(label+'.s');obj=src.with_suffix('.o');src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=r.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj
def main():
    target_packet.prepare()
    raw=r.O/'selected-owner.o';before=r.O/'baseline-recipe-owner.o';guards=r.O/'replay-proposed-guards.csv';old=r.B/'conker/retail_word_patches.us.csv';asm=r.O/'original-owner.s'
    assert r.same_functions(before,raw,{r.FN})==11 and r.normalized_pools(before)=={'.rodata':None,'.data':None}
    from tools import check_ten_effect_burst_1515b674_pool as pool_checker
    pool_checker.verify(raw,r.O/'pool-manifest.json')
    proof=json.loads((r.O/'replay-guard-proof.json').read_bytes());assert proof['normalization_proved']and proof['guard_rows']==85
    reference=r.O/'replay-original-target.o'
    def emit(kind,manifest=guards,override=None):
        if kind=='generic':return restore_labels(pc.emit_padded_assembly(raw,r.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=manifest,function_objects=override),asm)
        return pg.emit_padded_assembly(raw,asm,filename=OWNER,word_patches_path=manifest,function_objects=override)
    outputs=[]
    for kind in('generic','generated'):
        obj=assemble(emit(kind),'replay-burst-selected-'+kind+'-owner')
        independent=assemble(emit(kind,old,{r.FN:reference}),'replay-burst-independent-original-'+kind+'-owner')
        assert obj.read_bytes()==independent.read_bytes()
        assert r.payload(obj,r.FN)==r.payload(reference,r.FN)
        assert r.same_functions(r.O/'before-owner.o',obj,{r.FN})==11
        assert r.normalized_pools(r.O/'before-owner.o')==r.normalized_pools(obj)
        outputs.append(obj)
    assert outputs[0].read_bytes()==outputs[1].read_bytes()
    prior=old.read_bytes();fields=next(csv.reader(io.StringIO(prior.decode())));rows=list(csv.DictReader(io.StringIO(guards.read_bytes()[len(prior):].decode()),fieldnames=fields))
    assert len(rows)==85 and sum(bool(x['insert_after'])for x in rows)==4 and sum(x['omit']=='true'for x in rows)==0
    controls=[]
    def manifest(name,changes):
        altered=[dict(row)for row in rows];changes(altered);stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=fields,lineterminator='\n').writerows(altered)
        path=r.O/(name+'.csv');path.write_bytes(prior+stream.getvalue().encode());return path
    stale=manifest('replay-burst-stale-expected',lambda rr:rr[0].update(expected=hex(int(rr[0]['expected'],0)^1)))
    for kind in('generic','generated'):
        try:emit(kind,stale)
        except ValueError:controls.append(kind+'-stale-expected')
        else:raise AssertionError(kind)
    missing=manifest('replay-burst-missing-reload',lambda rr:next(x for x in rr if x['insert_after']=='0x2470ffff').update(insert_after='',insert_after_relocations=''))
    for kind in('generic','generated'):
        bad=assemble(emit(kind,missing),'replay-burst-bad-reload-'+kind)
        assert bad.read_bytes()!=outputs[0].read_bytes();controls.append(kind+'-missing-reload-rejected-by-whole-owner-equality')
    q=dict(function=r.FN,raw_body_words=196,retail_slot_words=200,guarded_extent_words=200,alignment_words=0,raw_frame=248,retail_frame=248,
        guard_rows=85,insertions=4,omissions=0,both_complete_padders_equal=True,independent_original_substitution_whole_owner_every_byte_equal=True,
        original_slot_kept_all800_bytes=True,explicit_guarded_symbol_extent=800,raw_and_padded_neighbors=11,padded_literal_pools_unchanged=True,negative_controls=controls,
        source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(outputs[0]),proposed_guard_SHA256=sha(guards),source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-burst-pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
