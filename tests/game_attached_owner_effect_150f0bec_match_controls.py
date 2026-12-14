from tools.tests.game_attached_owner_effect_150f0bec_match_guest import *
def main():
    dest=O/'controls-v17.json';assert not dest.exists();raw=streams()[0];cases_to_check=(Case(),Case(integers=(1,0),mutation=15),Case(success=0),Case(connected=7))
    variants=(('first-saved-word',78,4),('position-offset',40,4),('first-RNG-bit',72,1),('second-RNG-bit',81,1),('payload-tag-offset',113,1),('scale-order',119,0x800),('copy-size',145,1));results=[]
    for label,i,mask in variants:
        bad=list(raw);bad[i]^=mask;failed=False
        for c in cases_to_check:
            try:check(tuple(bad),c)
            except(AssertionError,KeyError,IndexError):failed=True;break
        assert failed,label;results.append(label)
    row=dict(passed=True,effective_controls=results,count=len(results),positive_model_not_weakened=True,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
