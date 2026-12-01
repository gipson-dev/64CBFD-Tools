"""Both complete padders equal an independent original-ASM substitution."""
import csv,hashlib,io,json,subprocess
from tools.experiments import game_tapered_triangle_renderer_151564f8_compile as r
from tools.experiments import game_tapered_triangle_renderer_151564f8_packet as target_packet
from tools import pad_generated_object as pg
from tools import pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
OWNER='generated_183640'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,label):
    label='replay-'+label
    source=r.O/(label+'.s');obj=source.with_suffix('.o');source.write_text(text)
    p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=r.R,capture_output=True,text=True)
    assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr
    return obj
def main():
    target_packet.prepare()
    raw=r.O/'selected-owner.o';before=r.O/'baseline-recipe-owner.o'
    assert r.same_functions(before,raw,{r.FN})==25
    assert r.normalized_pools(before)==r.normalized_pools(raw)
    proof=json.loads((r.O/'replay-guard-proof.json').read_bytes());assert proof['changed_words']==108 and proof['ordered_public_reads_writes_calls_branch_predicates_and_return_equal'] and proof['ordered_FP_operations_and_operands_equal']
    layout=r.B/'conker/retail_layout.us.txt';assembly=r.O/'original-owner.s';old=r.B/'conker/retail_word_patches.us.csv';guards=r.O/'replay-proposed-guards.csv'
    def emit(kind,manifest=guards,override=None):
        if kind=='generic':return restore_labels(pc.emit_padded_assembly(raw,layout,OWNER,word_patches_path=manifest,function_objects=override),assembly)
        return pg.emit_padded_assembly(raw,assembly,filename=OWNER,word_patches_path=manifest,function_objects=override)
    outputs=[]
    for kind in('generic','generated'):
        obj=assemble(emit(kind),'selected-'+kind+'-owner')
        independent=assemble(emit(kind,old,{r.FN:r.O/'replay-original-target.o'}),'independent-original-'+kind+'-owner')
        assert obj.read_bytes()==independent.read_bytes()
        assert r.payload(obj,r.FN)==r.payload(r.O/'replay-original-target.o',r.FN)
        assert r.same_functions(r.O/'before-owner.o',obj,{r.FN})==25
        assert r.normalized_pools(r.O/'before-owner.o')==r.normalized_pools(obj)
        outputs.append(obj)
    assert outputs[0].read_bytes()==outputs[1].read_bytes()
    prior=old.read_bytes();fields=next(csv.reader(io.StringIO(prior.decode())))
    rows=list(csv.DictReader(io.StringIO(guards.read_bytes()[len(prior):].decode()),fieldnames=fields))
    assert len(rows)==108 and all(not x['insert_after']and x['omit']=='false'for x in rows)
    rows[0]['expected']=hex(int(rows[0]['expected'],0)^1)
    s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(rows)
    stale=r.O/'replay-stale-expected-guards.csv';stale.write_bytes(prior+s.getvalue().encode());controls=[]
    for kind in('generic','generated'):
        try:emit(kind,stale)
        except ValueError:controls.append(kind+'-stale-expected-word')
        else:raise AssertionError(kind)
    q=dict(function=r.FN,raw_body_words=256,retail_body_words=256,retail_slot_words=256,alignment_words=0,
        raw_frame=152,retail_frame=152,direct_words=148,guard_rows=108,insertions=0,omissions=0,
        both_complete_padders_equal=True,independent_original_substitution_whole_owner_every_byte_equal=True,
        raw_and_padded_neighbors=25,literal_pools_unchanged=True,negative_controls=controls,
        source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(outputs[0]),
        proposed_guard_SHA256=sha(guards),source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
