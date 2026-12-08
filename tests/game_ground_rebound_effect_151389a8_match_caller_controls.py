"""Effective ABI, integer-result and live-parent-frame controls for both callers."""
from tools.tests.game_ground_rebound_effect_151389a8_match_callers import *
def main():
    dest=O/'caller-controls-v28.json';assert not dest.exists() and json.loads((O/'callers-v27.json').read_bytes())['passed']
    original=streams()[0];positive=0
    for mode in(0,3,6):
        c=Case(11,0,0,0,mode,0,0)
        for index in(0,1):
            for words in streams():
                m=Parent(words,c,index,True).run();m.verify();assert m.root_entries==1;positive+=1
    controls=[]
    def rejected(label,child,c,index,parent=None):
        try:
            m=Parent(child,c,index,True,parent).run();m.verify()
        except AssertionError as e:controls.append(dict(label=label,parent=PARENTS[index][0],rejected=True,reason=str(e)[:240]))
        else:raise AssertionError(('Ineffective caller control',label,index))
    for index in(0,1):
        for label,at,new,mode in(('drop-active-result',128,0x24020000,0),('drop-early-result',55,0x24020000,3),
            ('corrupt-live-frame',5,0xAFA600B4,0),('wrong-saved-S0',1,0xAFB00034,0),('clobber-saved-FP20',58,0x4480A000,0)):
            words=list(original);assert words[at]!=new;words[at]=new;rejected(label,words,Case(11,0,0,0,mode,0,0),index)
        name=PARENTS[index][0];pw=list(PWORDS[name]);height=133 if index==0 else 58;surface=130 if index==0 else 59;oldx=129 if index==0 else 64
        for label,at,imm in(('wrong-ground-height',height,0x114),('wrong-surface-address',surface,0x118),('wrong-old-position',oldx,0x378 if index==0 else 0x44)):
            changed=list(pw);changed[at]=(changed[at]&0xffff0000)|imm;assert changed!=pw
            rejected(label,original,Case(11,0,0,0,0,0,0),index,changed)
    result=dict(passed=True,forced_positive_executions=positive,effective_controls=len(controls),controls=controls,
        both_original_callers_reject_wrong_target_results_argument_words_and_live_frame_damage=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='controls'}),flush=True)
if __name__=='__main__':main()
