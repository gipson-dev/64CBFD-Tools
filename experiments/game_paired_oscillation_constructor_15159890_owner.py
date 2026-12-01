"""Both complete owner padders and independent original substitution agree."""
import hashlib,json,subprocess
from tools.experiments import game_paired_oscillation_constructor_15159890_compile as r
from tools.experiments import game_paired_oscillation_constructor_15159890_packet as target_packet
from tools import pad_generated_object as pg
from tools import pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
OWNER='generated_185560'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,label):
    label='replay-'+label
    source=r.O/(label+'.s');obj=source.with_suffix('.o');source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=r.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj
def main():
    target_packet.prepare()
    raw=r.O/'selected-owner.o';assembly=r.O/'original-owner.s';guards=r.O/'replay-proposed-guards.csv'
    assert r.same_functions(r.O/'baseline-recipe-owner.o',raw,{r.FN})==36
    assert r.normalized_pools(r.O/'baseline-recipe-owner.o')==r.normalized_pools(raw)
    assert json.loads((r.O/'replay-guard-proof.json').read_bytes())['raw_instruction_and_relocation_identity_all_inputs']
    assert guards.read_bytes()==(r.B/'conker/retail_word_patches.us.csv').read_bytes()
    def emit(kind,override=None):
        if kind=='generic':return restore_labels(pc.emit_padded_assembly(raw,r.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=override),assembly)
        return pg.emit_padded_assembly(raw,assembly,filename=OWNER,word_patches_path=guards,function_objects=override)
    outputs=[]
    for kind in ('generic','generated'):
        obj=assemble(emit(kind),'selected-'+kind+'-owner')
        independent=assemble(emit(kind,{r.FN:r.O/'replay-original-target.o'}),'independent-original-'+kind+'-owner')
        assert obj.read_bytes()==independent.read_bytes()
        assert r.payload(obj,r.FN)==r.payload(r.O/'replay-original-target.o',r.FN)
        assert r.same_functions(r.O/'before-owner.o',obj,{r.FN})==36
        assert r.normalized_pools(r.O/'before-owner.o')==r.normalized_pools(obj)
        outputs.append(obj)
    assert outputs[0].read_bytes()==outputs[1].read_bytes()
    q=dict(function=r.FN,raw_body_words=200,retail_body_words=200,retail_slot_words=200,alignment_words=0,raw_frame=184,retail_frame=184,
        direct_words=200,guard_rows=0,insertions=0,omissions=0,both_complete_padders_equal=True,
        independent_original_substitution_whole_owner_every_byte_equal=True,raw_and_padded_neighbors=36,literal_pools_unchanged=True,
        source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(outputs[0]),
        proposed_guard_SHA256=sha(guards),source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
