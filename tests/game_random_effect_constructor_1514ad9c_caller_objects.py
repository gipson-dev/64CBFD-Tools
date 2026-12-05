"""Audit the complete caller object with the existing guards and fixed neighbors."""
import json
from tools.experiments import game_random_effect_constructor_1514ad9c_match as p
from tools.tests import game_random_effect_constructor_1514ad9c_objects as o
FN='func_1505528C';OWNER='game_77AD0'
def main():
    before,after=p.O/'before-caller-owner.o',p.O/'selected-caller-owner.o';layout=p.B/'conker/retail_layout.us.txt';guards=p.B/'conker/retail_word_patches.us.csv';results={}
    for phase,obj in(('before',before),('selected',after)):
        code=o.pc.emit_padded_assembly(obj,layout,OWNER,word_patches_path=guards);results[phase]=o.assemble(code,phase+'-caller-padded')
    assert results['before'].read_bytes()==(p.B/'conker/build/src/game_77AD0.c.o').read_bytes()
    count=p.same_functions(results['before'],results['selected'],{FN});assert count==57
    assert p.normalized_pools(before)==p.normalized_pools(after)and o.alloc_pools(before)==o.alloc_pools(after)
    before_raw,after_raw=p.payload(before,FN),p.payload(after,FN);assert len(before_raw[0])//4==487 and len(after_raw[0])//4==485
    report=dict(function=FN,source_pointer_repaired=True,retail_words=488,before_C_words=487,after_C_words=485,unchanged_raw_and_padded_neighbors=57,pools_and_existing_guards_fixed=True,caller_raw_byte_exact=False,additional_matching_credit=0,padded_before_sha256=p.sha(results['before']),padded_after_sha256=p.sha(results['selected']),source_installed=False,matching_credit=0)
    (p.O/'caller-object-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
