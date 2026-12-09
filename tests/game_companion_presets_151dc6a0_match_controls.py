"""Independent semantic negatives for signedness, value, home and copy errors."""
from tools.tests.game_companion_presets_151dc6a0_match_guest import *
def main():
    dest=O/'semantic-controls-v16.json';assert not dest.exists();words=streams()[0]
    def index(word):hits=[i for i,w in enumerate(words) if w==word];assert len(hits)==1,(hex(word),hits);return hits[0]
    divs=[i for i,w in enumerate(words) if w>>26==0 and w&63==27];assert len(divs)==4
    variants={
        'first-modulo-signed':(divs[0],(words[divs[0]]&~63)|26),
        'last-alpha-modulo-signed':(divs[2],(words[divs[2]]&~63)|26),
        'point-kind-base':(index(0x25c4000c),0x25c4000d),
        'float-scale':(index(0x3c014416),0x3c014417),
        'position-second-word':(index(0x8d8f0004),0x8d8f0008),
        'band-halfword-destination':(index(0xa7a9003c),0xa7a9003e),
        'wrong-group-home-byte':(index(0x93aa0087),0x93aa0086)}
    fired={}
    for name,(i,replacement) in variants.items():
        assert words[i]!=replacement;bad=list(words);bad[i]=replacement
        for c in corpus():
            model=Machine(tuple(bad),c);expected=reference(model.initial,c)
            model.run() # A model/ISA error is not an accepted semantic control.
            try:model.verify(expected)
            except AssertionError:
                fired[name]=dict(instruction_index=i,expected=hex(words[i]),mutated=hex(replacement),case=c.__dict__);break
        else:raise AssertionError(('Ineffective semantic control',name))
    report=dict(passed=True,effective_original_instruction_semantic_controls=len(fired),controls=fired,
        all_mutated_programs_completed_normally_before_reference_rejection=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
