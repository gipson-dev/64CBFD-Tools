"""Reject valid-path defects in water flags, query selectors and bit masks."""
from tools.tests.game_actor_water_script_flags_15103430_match_guest import *
def main():
    dest=O/'controls-v17.json';assert not dest.exists();words=list(streams()[0]);changes={'water-field':(7,words[7]^1),'water-mask':(13,words[13]^1),'tag-width':(5,(words[5]&0x03ffffff)|(32<<26)),'query-selector':(27,words[27]^1),'query-key':(29,words[29]^1),'water-preservation':(19,words[19]^1),'script-bit':(33,words[33]^1)};details=[]
    for label,(at,replacement)in changes.items():
        bad=words[:];bad[at]=replacement;detected=False
        for c in(Case(category=0x34,returns=(1,)*6,flags=0),Case(category=0,water=0),Case(category=0x30,tag=255)):
            m=Machine(bad,c);r=Reference(m.initial,c).run();m.run()
            if observation(m)!=(public(r.m,c),r.calls,r.snaps):detected=True;break
        assert detected,label;details.append(dict(label=label,word=at))
    row=dict(passed=True,count=len(details),all_controls_valid_paths_and_mapped_memory=True,controls=details,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
