"""Reject concrete signedness, stores, bounds, modes and strides in valid guest runs."""
from tools.tests.game_player_reset_150006e0_match_guest import *
def main():
    dest=O/'controls-v19.json';assert not dest.exists();words=list(streams()[0]);lookup=lambda word:words.index(word)
    changes={'signed-header':(12,(words[12]&0x03ffffff)|(33<<26)),'nonzero-clear':(lookup(0xa040ffff),0xa041ffff),'wrong-mode':(lookup(0x2418000b),0x2418000a),'skip-zero-count':(lookup(0x04a0000b),0x18a0000b),'wrong-handle-slot':(lookup(0xae42fffc),0xae42fff8),'wrong-position-stride':(lookup(0x2442000c),0x24420010),'wrong-final-flag':(lookup(0xa0209b18),0xa0209b19)}
    details=[]
    for label,(at,replacement) in changes.items():
        bad=words[:];bad[at]=replacement;detected=False
        for c in (Case(count=0),Case(count=3,mutation=8),Case(count=-1)):
            m=Machine(bad,c);r=Reference(m.initial,c).run();m.run()
            if observation(m)!=(public(r.m,c),r.calls,r.snaps,r.ops,r.csr):detected=True;break
        assert detected,label;details.append(dict(label=label,word=at,rejected=True))
    row=dict(passed=True,effective_semantic_controls=len(details),valid_instruction_paths_and_mapped_memory=True,controls=details,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
