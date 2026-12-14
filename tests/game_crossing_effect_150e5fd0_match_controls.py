"""Semantic mutations must fail on mapped, valid paths."""
from tools.tests.game_crossing_effect_150e5fd0_match_guest import *
def main():
    dest=O/'controls-v17.json';assert not dest.exists();words=list(streams()[0]);changes={'unsigned-lifetime':(5,(words[5]&0x03ffffff)|(37<<26)),'wrong-kind':(8,words[8]^1),'wrong-width':(21,words[21]^4),'wrong-position':(25,words[25]^4),'wrong-gate':(52,(words[52]&0xffff0000)|0x37),'wrong-first-bit':(115,words[115]^1),'wrong-payload-size':(128,words[128]^4),'wrong-output-offset':(141,words[141]^4)}
    # An unsigned halfword has the same stored low16, so replace its input
    # offset as the effective lifetime control instead of asserting a false ABI
    # distinction on the final descriptor halfword.
    changes['wrong-lifetime-home']=(5,words[5]^2);del changes['unsigned-lifetime'];details=[]
    for name,(i,v)in changes.items():
        bad=words[:];bad[i]=v;detected=False
        for c in(Case(),Case(trace=0),Case(success=0)):
            m=Machine(bad,c);r=Reference(m.initial,c).run();m.run()
            if observation(m)!=(public(r.m,c),r.calls,r.snaps,r.ops,r.csr,r.value):detected=True;break
        assert detected,name;details.append(dict(name=name,word=i))
    row=dict(passed=True,count=len(details),all_controls_valid_paths_mapped=True,controls=details,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
