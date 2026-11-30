from tools.experiments import game_power_1504a400_packet as target_packet
"""Original two-float sound-gain call and stack result consumer window."""
import json,struct
from tools.tests import game_power_1504a400_guest as g
from tools.tests.test_game_character_effect_pair import WindowBoundary
O=g.O;WINDOW=0x151f4490;STOP=WINDOW+52
class StopCode(g.Code):
    def __getitem__(self,pc):
        if pc==STOP:raise WindowBoundary
        return super().__getitem__(pc)
class Caller(g.Machine):
    def __init__(self,words,value,phase=0,window=None):
        window=list(struct.unpack('>17I',(O/'original-caller-0.bin').read_bytes()))[:13]if window is None else window
        exponent=g.rounded(g.rounded(g.rounded(float(value))-210.)*.25);c=g.Case(g.bits(2.),g.bits(exponent),phase)
        connected=dict(zip(range(g.ENTRY,g.ENTRY+468,4),words));super().__init__(window,c,code=connected,entry=WINDOW)
        self.r[10]=value&0xffffffff;self.entered=[];self.code=StopCode(dict(self.code),self)
    def record_call(self,t):
        if t==g.ENTRY:self.entered.append((self.f[12],self.f[14]));return
        super().record_call(t)
    def finish(self):
        try:self.run();raise AssertionError('Missing caller boundary')
        except WindowBoundary:pass
        expected,calls=g.reference(self.c)
        assert self.entered==[(self.c.base,self.c.exponent)]and self.calls==calls
        assert g.e.struct.unpack('>I',bytes(self.memory[self.r[29]+0x60+i]for i in range(4)))[0]==expected
        assert self.r[29]==g.STACK+self.c.phase and self.r[31]==WINDOW+48
        return self
def main():
    target_packet.prepare()
    programs=g.streams();count=0
    for value in(-3,0,1,2,206,207,208,209,210,211,212,213,214,218,226,250):
        for phase in(0,8):
            machines=[Caller(w,value,phase).finish()for w in programs];assert all(g.state(m)==g.state(machines[0])for m in machines);count+=1
    original=list(struct.unpack('>17I',(O/'original-caller-0.bin').read_bytes()))[:13];controls=[]
    for label,index,new in [('wrong-base',0,0x3c014080),('wrong-quarter-scale',6,0x3c013f00),('wrong-output-slot',12,0xe7a00064)]:
        bad=original[:];assert bad[index]!=new;bad[index]=new;failed=False
        try:Caller(programs[0],213,window=bad).finish()
        except AssertionError as error:assert 'opcode'not in str(error).lower();failed=True
        assert failed,label;controls.append(label)
    q=dict(cases=count,executions=count*4,window_words=13,caller_window='0x151F4490..0x151F44C0',direct_call_ROM='0x221968',two_float_arguments=True,float_return_stored_at_SP_0x60=True,full_literal_private_states_equal=True,effective_controls=controls,full_parent_not_claimed=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-caller.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
