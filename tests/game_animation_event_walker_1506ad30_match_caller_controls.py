from tools.tests.game_animation_event_walker_1506ad30_match_callers import *
def case(seed):return p.Case(seed=seed,slot=seed%26,view=seed%4,camera=bool(seed&1),phase=(seed&1)*8,mode=1)
def main():
    dest=O/'caller-controls-v60.json';assert not dest.exists();assert json.loads((O/'callers-v59.json').read_bytes())['passed']
    child=streams()[2];controls=[]
    changes=[('pair-parent-actor-register',0,136,0x02202025,1),('pair-parent-mode-word',0,139,0x24060000,1),
      ('timeline-mode-word',1,84,0x24060001,4),('timeline-delay-frame-home',1,88,0xE7AC0030,4),
      ('timeline-float-argument-register',1,82,0x44057000,4),('placement-mode-word',2,40,0x24060000,1)]
    for name,index,word,value,seed in changes:
        words=list(PWORDS[PARENTS[index][0]]);assert words[word]!=value;words[word]=value
        try:m=Parent(child,case(seed),index,tuple(words)).run();m.verify()
        except AssertionError as e:
            assert 'Caller GP actor/mode'in str(e)or'Caller float/delay home'in str(e),(name,str(e));controls.append(dict(name=name,rejected_at_child_entry=True,reason=str(e)[:200]))
        else:raise AssertionError(('Ineffective caller boundary control',name))
    # This valid caller instruction change passes the child's own reference
    # checks but loses a live FP0 value in the caller's subsequent arithmetic.
    c=case(4);good=Parent(child,c,1).run();good.verify();assert any(site==0x1507BF0C and value!=0 for site,value in good.live_results)
    words=list(PWORDS[PARENTS[1][0]]);assert words[96]==0x46000306;words[96]=0
    bad=Parent(child,c,1,tuple(words)).run();bad.verify();assert bad.memory.public_bytes!=good.memory.public_bytes
    controls.append(dict(name='discard-live-FP0',child_reference_still_passes=True,changed_caller_public_result=True))
    words=list(child);assert words[16]==0xAFA60058;words[16]=0xAFA60060
    try:m=Parent(tuple(words),case(1),0).run();m.verify()
    except AssertionError as e:assert 'Live caller frame'in str(e),str(e);controls.append(dict(name='child-writes-caller-live-home',rejected_at_child_return=True))
    else:raise AssertionError('Caller frame corruption was missed')
    result=dict(passed=True,effective_controls=len(controls),controls=controls,all_four_call_sites_covered_by_main_corpus=True,
      live_FP0_continuation_and_GP_delay_homes_and_private_parent_frame_checked=True,
      source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
