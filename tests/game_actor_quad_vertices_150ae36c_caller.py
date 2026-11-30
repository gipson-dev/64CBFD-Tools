from tools.experiments import game_actor_quad_vertices_150ae36c_packet as target_packet
"""Execute the actual signed-view indirect call and pointer/null consumer window."""
import itertools,json,struct
from tools.tests import game_actor_quad_vertices_150ae36c_guest as g
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
O=g.O;WINDOW=0x1513dc04;ZERO=0x1513dc38;NONZERO=0x1513dc68;TABLE=0x80089e1c
class StopCode(WindowCode):
    def __getitem__(self,pc):
        if pc in self.ends:self.owner.stopped=pc
        return super().__getitem__(pc)
class Caller(g.Machine):
    def __init__(self,w,c,window=None):
        window=list(struct.unpack('>13I',(O/'original-caller.bin').read_bytes()))if window is None else window
        code=dict(zip(range(g.ENTRY,g.ENTRY+576,4),w));super().__init__(window,c,entry=WINDOW,connected=code);self.r[16]=g.ACTOR;self.r[6]=g.u32(c.view);self.memory[g.ACTOR+0x73]=21;self.entered=0;self.stopped=None
        for i,b in enumerate((O/'original-table.bin').read_bytes()):self.memory[TABLE+i]=b
        g.put(self.memory,self.home+0x9a,c.view,2);self.initial=dict(self.memory);self.code=StopCode(self.code,self);self.code.ends=(ZERO,NONZERO)
    def record_call(self,t):
        if t==g.ENTRY:assert tuple(self.arguments(2))==(g.ACTOR,g.u32(g.half(self.c.view)));self.entered+=1;return
        super().record_call(t)
    def finish(self):
        try:self.run();raise AssertionError('Missing window stop')
        except WindowBoundary:pass
        model=g.Semantics(self.initial,self.c).run();assert g.observed(self)==g.expected(model)
        assert self.entered==1 and self.stopped==(NONZERO if model.value else ZERO)and g.read(self.memory,self.home+0x6c)==model.value
        assert self.r[29]==self.home and self.r[31]==WINDOW+40;return self
def main():
    target_packet.prepare()
    streams=g.streams();count=0
    for view,success,fresh,mutation,redirect,phase in itertools.product((0,3,0xffff,0x12340002),(0,1),(0,1),(0,7),(0,1),(0,8)):
        c=g.Case(view=view,success=success,fresh=fresh,mutation=mutation,redirect=redirect,phase=phase);machines=[Caller(w,c).finish()for w in streams];assert all(g.q.state(m)==g.q.state(machines[0])for m in machines);count+=1
    controls=[];window=list(struct.unpack('>13I',(O/'original-caller.bin').read_bytes()))
    for name,index,word,c in[('unsigned-view',6,0x00055c02,g.Case(view=0xffff)),('inverted-pointer-consumer',11,window[11]^(1<<26),g.Case())]:
        bad=window[:];assert bad[index]!=word;bad[index]=word;failed=False
        try:Caller(streams[0],c,bad).finish()
        except AssertionError as error:assert 'opcode'not in str(error).lower();failed=True
        assert failed,name;controls.append(name)
    report=dict(cases=count,executions=count*4,actual_window_words=13,actual_registry_entries=39,registry_index=21,signed_view_and_actor_delay_argument=True,actual_null_and_nonnull_return_consumers=True,all_four_literal_streams_private_state_equal=True,effective_controls=controls,full_parent_not_claimed=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-caller.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
