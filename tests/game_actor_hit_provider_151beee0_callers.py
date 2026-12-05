"""Both original incoming call windows, nine lanes and concrete result use."""
from dataclasses import replace
import itertools,json,struct
from tools.tests import game_actor_hit_provider_151beee0_execution as e
from tools.experiments import game_actor_hit_provider_151beee0_match as p
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
OWNER=0x90000
WINDOWS=(('direct',0x151bead4,0x151beb0c),('scan',0x151bedc8,0x151bee48))

class Oracle(e.Oracle):
    def __init__(self,body,leaf,c,entry,end,memory):
        super().__init__(body,c,memory,entry=entry,connected=dict(zip(range(e.ENTRY,e.ENTRY+488,4),leaf)),arguments=(0,))
        self.code[end]=0;self.code=WindowCode(self.code,self);self.code.ends=(end,);self.provider_home=None;self.incoming=None;self.entered=None
    def record_call(self,t):
        if t==e.ENTRY:
            self.provider_home=self.target_home=self.r[29];self.incoming=(self.f[12],*self.arguments(9)[1:]);self.entered=dict(self.memory)
            a=self.incoming;self.c=replace(self.c,value=a[0],position=a[1],resource=a[2],priority=a[3],mode=a[4],flag=a[5],field60=a[6],slot=a[7],context=a[8])
            self.calls.append((t,a));self.events.append(('CALL',t,a))
        else:super().record_call(t)

def main():
    e.prepare();programs=e.streams();rom=(p.R/'conker/conker.us.bin').read_bytes();count=0;rows=[]
    for name,entry,end in WINDOWS:
        off=entry-0x15000000+0x2d4b0;body=struct.unpack_from('>'+str((end-entry)//4)+'I',rom,off);seen=set();returned=set()
        for n,(mode,outcome,flag,scene,connected)in enumerate(itertools.product((0,1,2,3,4,127,255),(0,1),(0,16,255),(0,7),(False,True))):
            c=e.Case(mode=mode,outcome=outcome,flag=flag,scene=scene,connected=connected,effects=3,seed=n%12,phase=8*(n&1));initial=e.fixture(c);h=e.STACK+c.phase
            initial.update({OWNER+i:(i*29+91)&255 for i in range(0x160)})
            initial[OWNER+0x48]=mode;initial[OWNER+0x11b]=c.priority&255;initial[OWNER+0x10]=flag;initial[OWNER+0xc]=c.slot&255;initial[OWNER+1]=c.context&255;e.put(initial,OWNER+0xfc,c.resource);e.put(initial,OWNER+0x60,c.field60);e.put(initial,OWNER+0x120,c.value);initial[h+0xd7]=flag
            machines=[]
            for leaf in programs:
                m=Oracle(body,leaf,c,entry,end,initial);m.r[16]=e.POSITION if name=='direct'else OWNER;m.r[17]=OWNER+0x120;m.r[20]=e.POSITION;m.r[4]=mode;m.r[8]=c.field60;m.f[12]=c.value
                try:m.run()
                except WindowBoundary:pass
                else:raise AssertionError('Expected original window boundary')
                assert m.provider_home==h and m.incoming is not None
                expected=(c.value,e.POSITION,3,255,mode,flag,c.field60,255,1)if name=='direct'else(c.value,e.POSITION,c.resource,c.priority&255,mode if mode in(1,2)else 0,flag&16,c.field60,c.slot&255,c.context&255)
                assert m.incoming==expected,(name,m.incoming,expected)
                want=e.reference(m.entered,m.c,home=h)
                assert m.calls==[(e.ENTRY,expected)]+want['calls']and m.packets==want['packets']and e.public(m.memory,c)==want['public']
                if name=='direct':assert m.r[16]==m.r[2]==want['result'];returned.add(m.r[2])
                else:assert m.r[16]==OWNER and m.r[2]==want['result']
                machines.append(m);seen|={v for v in m.visits if entry<=v<end}
            a,b,z=machines;assert a.memory==b.memory==z.memory and a.r==b.r==z.r and a.f==b.f==z.f and a.trace==z.trace
            count+=1
        assert len(seen)==len(body)
        rows.append(dict(caller='func_151BE850'if name=='direct'else'func_151BECB8',complete_parent_words=180 if name=='direct'else 119,executed_window=[hex(entry),hex(end)],actual_window_words=len(body),all_window_words_reached=len(seen),result_use='Returned pointer copied into saved S0 then V0'if name=='direct'else'Provider result ignored; parent preserves independent S5 hit result',whole_parent_execution_claimed=False))
    row=dict(cases=count,executions=3*count,incoming_edges=2,windows=rows,nine_argument_lanes_verified=True,complete_leaf_and_original_factory_matrix_wrappers_connected=True,parent_mode_transition_representatives=[0,1,2,3,4,127,255],opaque_other_parent_providers_not_executed=True,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
