"""Execute the three original argument/continuation windows with complete children.

The large1293word parent remains a placeholder. Register inputs at each cut
are explicit preconditions; this is not complete parent or gameplay execution.
"""
from pathlib import Path
from tools.experiments import game_coordinate_bounds_update_15039ed0_packet as target_packet
from dataclasses import replace
import hashlib,json,struct,sys
root=target_packet.ROOT;out=target_packet.OUT
from tools.tests import game_coordinate_bounds_update_15039ed0_reference as g
from tools.tests.game_coordinate_bounds_update_15039ed0_proof import programs
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits
from tools.experiments.game_actor_classifier_candidates import sections
WINDOWS=[('first',0x15038ca4,0x15038cd8,None),('second',0x15039074,0x150390d4,0x150390c0),('third',0x150393d8,0x1503942c,None)]
ROM_OFFSET=0x2d4b0

def words(rom,first,last):return list(struct.unpack_from('>'+str((last-first)//4)+'I',rom,first-0x15000000+ROM_OFFSET))

class Caller(g.Oracle):
    def __init__(self,label,start,stop,c,bodies,window,tail,global_value,skip=False):
        super().__init__(g.WRAPPER,c,bodies)
        self.entry=start;self.root_entry=start;self.root_size=len(window)*4
        self.code.update(zip(range(start,start+4*len(window),4),window))
        if tail:self.code.update(tail)
        self.r[4]=c.mode;self.r[5]=g.STACK+c.phase+0x1f8;self.r[6]=g.STACK+c.phase+0x1f4
        self.r[7]=0 if label=='third'else g.STACK+c.phase+0x118
        self.r[11]=g.OBJECT;self.r[15]=g.STACK+c.phase+0x114;self.r[25]=g.STACK+c.phase+0x114
        self.before=self.r[:];home=g.STACK+c.phase
        for i in range(512,1028):self.memory[home+i]=(i*17+c.seed*13+165)&255
        for offset,value in[(0x1f8,c.x),(0x1f4,c.y),(0x120,c.fallback_x),(0x11c,c.fallback_y),
                              (0x274,c.index),(0x278,c.mode),(0x280,0xa5000000+c.seed),(0x288,int(skip)),
                              (0x298,0x76543210),(0x30,self.r[16]),(0x34,0xdead0000),(0x70,g.OBJECT)]:g.put(self.memory,home+offset,g.U(value))
        # Literal continuation global, independently pinned from retail data.
        g.put(self.memory,0x80098658,global_value)
        self.code=WindowCode(self.code,self);self.code.ends=(stop,);self.stop=stop;self.label=label;self.wrapper_args=[]
    def record_call(self,target):
        if target==g.WRAPPER:
            args=tuple(map(g.U,self.arguments(9)));self.wrapper_args.append(args);self.calls.append((target,args));self.events.append(('CALL',target,args))
        else:super().record_call(target)

def main():
    target_packet.prepare()
    original,raw,projected=programs();normalized={g.LOOKUP:original[g.LOOKUP]}
    for address in(g.PROVIDER,g.WRAPPER):
        blob,refs=payload(out/'pair-pad-probe/proposed-generated.o',g.FN[address]);symbols={n:int(n.rsplit('_',1)[1],16)for rr in refs.values()for _,n in rr}
        normalized[address]=bound_blob(blob,refs,symbols);assert normalized[address]==original[address]
    rom=(root/'conker/conker.us.bin').read_bytes();models_count=cases=0;seen=set();skips=0
    global_value=struct.unpack_from('>I',rom,0x2275e0+0x80098658-0x80082b20)[0]
    hits=[data[0x80098658-address:0x80098658-address+4]for address,data in sections(out/'baseline/conker/build/conker.us.elf').values()if address<=0x80098658<address+len(data)]
    assert hits==[struct.pack('>I',global_value)]
    parent=rom[0x15038620-0x15000000+ROM_OFFSET:0x15039a54-0x15000000+ROM_OFFSET]
    assert len(parent)==1293*4
    (out/'actual-caller-parent-original.bin').write_bytes(parent)
    all_cases=[]
    for i,(x,y)in enumerate([(-14.,24.),(-13.,-24.),(-10.,20.),(7.,-5.),(10.,20.),(13.,24.),(14.,25.)]):
        for mode in(0,1,2):
            for state in(0,1,2):
                for rm in range(4):all_cases.append(g.Case(x=bits(x),y=bits(y),mode=mode,object_state=state,index=i%7,phase=8*(i%2),seed=i,fcsr=rm))
    for label,start,stop,unused in WINDOWS:
        # First window continues through the actual pointer-forwarding branch
        # and stops just before the parent's JR, after its three restore words.
        if label=='first':
            stop=0x15039a4c;window=words(rom,start,0x15038d10)
            tail=dict(zip(range(0x15039a40,0x15039a4c,4),words(rom,0x15039a40,0x15039a4c)))
        elif label=='second':window=words(rom,start,0x150390c0);tail={}
        else:window=words(rom,start,0x1503942c);tail={}
        (out/('caller-'+label+'-window.bin')).write_bytes(b''.join(struct.pack('>I',w)for w in window))
        for c in all_cases:
            for skip in((False,True)if label=='third'else(False,)):
                models=[]
                for stream in(original,raw,projected,normalized):
                    m=Caller(label,start,stop,c,stream,window,tail,global_value,skip)
                    try:m.run()
                    except WindowBoundary:pass
                    else:raise AssertionError('Window did not reach its explicit boundary')
                    assert stop in m.code.ends
                    models.append(m);models_count+=1
                a=models[0]
                home=g.STACK+c.phase
                expected=[]if skip else[(c.mode,home+0x1f8,home+0x1f4,0 if label=='third'else home+0x118,
                                         0 if label=='third'else home+0x114,c.fallback_x,c.fallback_y,c.index,0xa5000000+c.seed)]
                for m in models:
                    assert m.wrapper_args==expected,('Actual nine-word argument layout',label,c,m.wrapper_args,expected)
                    assert (m.memory,m.calls,m.r[2],m.fcsr,m.fp_events,m.r[29],m.hi,m.lo)==(a.memory,a.calls,a.r[2],a.fcsr,a.fp_events,a.r[29],a.hi,a.lo),(label,c)
                    if not skip:assert m.r[2]==g.active_table(g.WRAPPER,c)
                b=models[-1];assert (a.r,a.f,a.memory,a.events,a.calls,a.fcsr,a.condition)==(b.r,b.f,b.memory,b.events,b.calls,b.fcsr,b.condition)
                seen|=a.visits;skips+=int(skip);cases+=1
    q=dict(cases=cases,streams=4,connected_executions=models_count,three_original_windows=True,
           actual_nine_word_caller_layout_checked=True,used_target_words=8,unused_ninth_word_retained=True,
           first_original_continuation_forwards_machine_pointer=True,third_original_skip_gate_cases=skips,
           original_normalized_literal_complete_window_states_equal=True,raw_full_memory_calls_return_FP_FCSR_and_restored_SP_equal=True,
           complete_parent_execution_claimed=False,current_parent_still_placeholder=True,parent_words_pinned=1293,
           parent_sha256=hashlib.sha256(parent).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
    (out/'pair-caller-windows.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
