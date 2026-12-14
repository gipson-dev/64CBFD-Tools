from tools.tests.game_transformed_quad_150cd59c_match_guest import *
def main():
    dest=O/'controls-v16.json';assert not dest.exists()
    original=streams()[0];results=[]
    variants=(('fresh-home',15,1),('corner-sign',53,1),('matrix-offset',44,4),('helper-target',72,1),('loop-bound',123,1),('store-width',119,4),('return-slot',141,4))
    for label,i,mask in variants:
        bad=list(original);bad[i]^=mask;failed=False
        for c in(Case(),Case(fresh=0),Case(motion=0),Case(connected=15)):
            try:check(tuple(bad),c)
            except (AssertionError,KeyError,IndexError):failed=True;break
        assert failed,label;results.append(label)
    report=dict(passed=True,effective_controls=results,count=len(results),positive_reference_not_changed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
