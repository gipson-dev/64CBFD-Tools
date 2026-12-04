"""Effective last-stack-argument and original used-return consumer corruptions."""
import json
from tools.experiments import game_sequence_event_search_15023bb0_match as p
from tools.tests import game_sequence_event_search_15023bb0_callers as c
from tools.tests import game_sequence_event_search_15023bb0_guest as q
def main():
    original=c.body;program=q.streams()[0];controls=[]
    for label,which,at,new,case in [('eleventh_stack_slot',0,0x1501db94,0xafb3002c,c.Case(slot=1,kind=1,active=1,root=1,limit=12)),('signed_return_consumer',1,0x15023310,0x0242082a,c.Case(caller=1,slot=1,kind=3,active=1,root=1,fallback_type=0,limit=12))]:
        before=c.Machine(case,program).run();words,entry=original(which);index=(at-entry)//4
        assert words[index]==(0xafb30028 if which==0 else 0x0052082a)
        def changed(caller):
            data,base=original(caller)
            if caller==which:data[index]=new
            return data,base
        c.body=changed
        try:
            try:after=c.Machine(case,program).run()
            except AssertionError:effective=True
            else:effective=c.observable(before)!=c.observable(after)
            assert effective,label;controls.append(dict(label=label,address=hex(at),effective=True))
        finally:c.body=original
    report=dict(function=p.FN,effective_original_caller_controls=controls,original_caller_capsules_unchanged=True,only_in_process_instruction_edits=True,source_installed=False,matching_credit=0)
    (p.O/'caller-controls.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)

if __name__=='__main__':main()
