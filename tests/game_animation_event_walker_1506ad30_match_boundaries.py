from tools.tests.game_animation_event_walker_1506ad30_match_guest import *
import tools.tests.game_animation_event_walker_1506ad30_match_guest as guest
import tools.tests.game_animation_event_walker_1506ad30_match_callback as cb
import ast
from unittest.mock import patch
def callback_controls():
    text=(TOOLROOT/'tests/game_animation_event_walker_1506ad30_match_callback.py').read_text();tree=ast.parse(text);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='main');code=ast.get_source_segment(text,node)
    code=code[:code.index('    details=[]')]+"    return gp,fp,callbacks\n"
    code=code.replace('def main():','def analyze(label):').replace("dest=O/'callback-abis-v17.json';assert not dest.exists()","dest=O/'callback-abis-v17.json'")
    code=code.replace("folder=O/'callback-abis-v17';assert not folder.exists();folder.mkdir()","folder=O/'callback-abis-v17'")
    mark="    def inputs(owner,target,gp,fp):"
    code=code.replace(mark,"    if label=='odd-FP':cuts[0x1506C460][1].add(13)\n"+mark)
    code=code.replace("if target is None and owner==0x15071D38:return {4},set()","if target is None and owner==0x15071D38:return ({4,5},{12})if label=='nested-GP-FP'else({4},set())")
    namespace=dict(cb.__dict__);exec(compile(code,'<read-only-callback-input-countercontrols>','exec'),namespace);records=[]
    for label in('baseline','odd-FP','nested-GP-FP'):
        gp,fp,callbacks=namespace['analyze'](label);bad=[p for p in callbacks if gp.get(p)or fp.get(p)]
        if label=='baseline':assert not bad
        elif label=='odd-FP':assert all(p in bad and 13 in fp[p]for p in(0x15073DA4,0x15073E2C,0x15073EA4))
        else:assert 0x15071D38 in bad and 5 in gp[0x15071D38]and 12 in fp[0x15071D38]
        records.append(dict(label=label,nonzero_callbacks=[dict(entry=hex(p),GP=sorted(gp[p]),FP=sorted(fp[p]))for p in bad]))
    return records
class LoopBoundary(Exception):pass
class LoopCode(dict):
    def __init__(self,inner):super().__init__(inner);self.inner=inner;self.count=0
    def __getitem__(self,p):
        if p==0x1506AD30+63*4:
            self.count+=1
            if self.count==4:raise LoopBoundary
        return self.inner[p]
def main():
    dest=O/'boundaries-v42.json';assert not dest.exists();controls=callback_controls();cases=[]
    for j,(event,frame)in enumerate(((0x44610000,0x447a0000),(0x44610001,0x447a0000),(0x447a0000,0x447a0000),(0x44610000,0x7f800000),(0x7f800000,0x7f800000))):
        c=Case(3050+j,0xABCD00FF,0,105,127,0,0);initial=fixture(c);put(initial,EA,event);expected=Memory(initial);put(expected,SYMBOLS['D_800D1878'],0);put(expected,SYMBOLS['D_800D1880'],1)
        models=[]
        with patch.object(guest,'fixture',return_value=initial),patch.object(guest,'limit',return_value=frame):
            for ws in streams():
                m=Machine(ws,c);m.code=LoopCode(m.code)
                try:m.run()
                except LoopBoundary:pass
                else:raise AssertionError('900 barrier unexpectedly returned')
                assert m.code.count==4 and not m.calls and m.memory.values==expected.values and m.f[20]==frame
                assert bytes(m.memory[p]for p in PUBLIC)==m.memory.values;models.append(m)
        assert models[0].memory.values==models[1].memory.values==models[2].memory.values
        cases.append(dict(event_bits=hex(event),frame_bits=hex(frame),observed_loop_entries=4,callbacks=0,public_state_equal=True))
    cfg=cb.CFG(struct.unpack('>145I',(O/'original-target.bin').read_bytes()),0x1506AD30);reachable={n[1]for n in cfg.edges if n[0]in('i','d')};assert set(range(145))-reachable=={111}
    result=dict(passed=True,callback_boundary_controls=controls,nonreturning_prefix_cases=cases,nonreturning_prefix_executions=15,
      all_144_CFG_reachable_original_words_executed_in_guest_v37=True,unreachable_retained_word=111,
      arbitrary_unbounded_termination_hardware_and_raw_fault_equivalence_not_claimed=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('callback_boundary_controls','nonreturning_prefix_cases')}),flush=True)
if __name__=='__main__':main()
