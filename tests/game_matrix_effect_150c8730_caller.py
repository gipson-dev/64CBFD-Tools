from tools.experiments import game_matrix_effect_150c8730_packet as target_packet
"""Actual callback-table load, two pointer ABI and boolean consumer window."""
import json,struct
from tools.tests import game_matrix_effect_150c8730_guest as g
from tools.tests.test_game_character_effect_pair import WindowBoundary,WindowCode
WINDOW=0x15030578;STOP=0x150305A4;TABLE=0x800841C0;O=g.O
class StopCode(WindowCode):
    ends=(STOP,)
    def __getitem__(self,pc):
        if pc==STOP:raise WindowBoundary
        return super().__getitem__(pc)
class Caller(g.Machine):
    def __init__(self,words,c,index=10,window=None):
        mem=g.fixture(c);mem[g.CONTEXT+7]=index;mem[g.CONTEXT+8]=0
        for i in range(44):mem[TABLE+i]=0
        g.put(mem,TABLE+40,g.ENTRY)
        window=list(struct.unpack_from('>11I',g.rom(),0x5DA28))if window is None else window
        super().__init__(window,c,memory=mem,entry=WINDOW,connected=dict(zip(range(g.ENTRY,g.ENTRY+416,4),words)))
        self.r[17]=g.CONTEXT;self.r[19]=g.ACTOR;self.r[18]=0;self.entered=[];self.code=StopCode(self.code,self)
    def record_call(self,t):
        if t==g.ENTRY:self.entered.append(tuple(self.arguments(2)));return
        super().record_call(t)
    def finish(self,index):
        try:self.run();raise AssertionError('missing caller boundary')
        except WindowBoundary:pass
        if index:
            assert self.entered==[(g.CONTEXT,g.ACTOR)]
            got=g.observable(self);want=g.reference(self.initial,self.c)
            assert got==want,dict(case=str(self.c),parts=[a==b for a,b in zip(got,want)],calls=self.calls,want_calls=want[1],FP=self.fp_operations,want_FP=want[2],result=self.r[2],want_result=want[4])
            assert self.r[18]==self.r[2]and self.r[29]==g.STACK+self.c.phase and self.r[31]==0x150305A0
        else:assert self.entered==[]and self.calls==[]and self.r[18]==0
        return self
def main():
    target_packet.prepare()
    programs=g.streams();count=0
    for c in(g.Case(),g.Case(attached=0),g.Case(height=g.bits(10.)),g.Case(kind=35,mutation=1),g.Case(kind=35,alias=3,phase=8),g.Case(gu=1)):
        for index in(0,10):
            xs=[Caller(w,c,index).finish(index)for w in programs];assert g.q.state(xs[0])==g.q.state(xs[2])==g.q.state(xs[3]);count+=1
    original=list(struct.unpack_from('>11I',g.rom(),0x5DA28));controls=[]
    for label,i,w in [('wrong-callback-byte',0,0x92220008),('wrong-boolean-consumer',10,0x0040A025)]:
        bad=original[:];assert bad[i]!=w;bad[i]=w
        try:Caller(programs[0],g.Case(),10,bad).finish(10);raise RuntimeError('ineffective control')
        except AssertionError as e:assert 'opcode'not in str(e).lower()and'unmapped'not in str(e).lower()
        controls.append(label)
    receipt=dict(cases=count,executions=count*4,window_words=11,window='0x15030578..0x150305A0',callback_table='D_800841C0',callback_index=10,table_ROM='0x228CA8',J_JAL_census=0,function_pointer_census=1,two_typed_pointer_arguments=True,boolean_return_consumed_in_S2=True,normalized_full_states_equal=True,effective_controls=controls,full_parent_not_claimed=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-caller.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True);return receipt
if __name__=='__main__':main()
