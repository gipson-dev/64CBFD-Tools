"""Complete typed C caller and both other original seven-argument call windows."""
from dataclasses import replace
import itertools,json,struct
from tools.tests import game_effect_constructor_151be850_execution as e
from tools.experiments import game_effect_constructor_151be850_match as p
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
OWNER=0x90000;PARENT=0x15013d38;CFN='func_15013D38'

class Oracle(e.Oracle):
    def __init__(self,body,leaf,c,entry,memory,arguments,end=None):
        super().__init__(body,c,memory,entry=entry,connected=dict(zip(range(e.ENTRY,e.ENTRY+4*len(leaf),4),leaf)),arguments=arguments)
        self.incoming=None;self.entered=None;self.leaf_home=None;self.leaf_fp_start=None
        if end is not None:self.code[end]=0;self.code=WindowCode(self.code,self);self.code.ends=(end,)
    def record_call(self,t):
        if t==e.ENTRY:
            a=tuple(self.arguments(7));self.incoming=a;self.entered=dict(self.memory);self.leaf_home=self.target_home=self.r[29];self.leaf_fp_start=len(self.fp_events)
            self.c=replace(self.c,position=a[0],angle=a[1],field64=a[2],flag=a[3],mode=a[4],fcsr=self.fcsr)
            self.calls.append((t,a));self.events.append(('CALL',t,a))
        else:super().record_call(t)

def qualify_leaf(m):
    assert m.incoming is not None;want=e.reference(m.entered,m.c,home=m.leaf_home)
    assert m.calls==[(e.ENTRY,m.incoming)]+want['calls']and m.packets==want['packets']and m.copies==want['copies']
    assert e.public(m.memory,m.c)==want['public']and m.fcsr==want['fcsr']and m.fp_events[m.leaf_fp_start:]==want['fp_events']
    return want

def main():
    e.prepare();programs=e.streams();original=struct.unpack('>44I',(p.O/'original-caller.bin').read_bytes())
    parents={}
    for owner in('before-caller-owner.o','selected-caller-owner.o','before-caller-padded.o','selected-caller-padded.o'):
        blob,refs=p.payload(p.O/owner,CFN);parents[owner]=p.bound_blob(blob,refs,{p.FN:p.ENTRY})
    assert parents['before-caller-owner.o']==parents['selected-caller-owner.o']and sum(x!=y for x,y in zip(original,parents['selected-caller-owner.o']))==5
    assert parents['before-caller-padded.o']==parents['selected-caller-padded.o']==list(original)
    parent_streams=(original,parents['selected-caller-owner.o'],parents['selected-caller-padded.o'])
    count=0;coverage=set();results=set()
    for n,(coordinate,stored,flag,state,outcome,effects)in enumerate(itertools.product((0,1,-1,-32768,32767),(0,1,255,0x123400ff,0xffffffff),(0,255),(0,4),(0,1),(0,23))):
        c=e.Case(seed=n%12,angle=e.FLOATS[n%12],state=state,outcome=outcome,effects=effects,fcsr=n%4,phase=8*(n&1),connected=bool(n&1));initial=e.fixture(c);h=e.STACK+c.phase
        initial.update({OWNER+i:(i*29+91)&255 for i in range(64)})
        for j,v in enumerate((coordinate,-coordinate if coordinate!=-32768 else 32767,coordinate//2)):e.put(initial,OWNER+2*j,v&65535,2)
        e.put(initial,OWNER+16,c.angle);e.put(initial,OWNER+24,stored);initial[OWNER+31]=flag
        machines=[]
        for parent,leaf in zip(parent_streams,programs):
            m=Oracle(parent,leaf,c,PARENT,initial,(OWNER,));m.run();want=qualify_leaf(m)
            expected=(h-12,c.angle,(stored if stored else 1)&255,flag,1,255,1);assert m.incoming==expected
            for j in range(3):
                half=e.read(initial,OWNER+2*j,2);signed=(half^32768)-32768;value=e.fp.operation(e.U(signed),0,32,c.fcsr&3)[0]
                assert e.read(m.entered,h-12+4*j)==value
            assert m.memory[OWNER+22]==initial[OWNER+22]|4 and m.r[2]==1
            results.add(want['result']);coverage|={v for v in m.visits if PARENT<=v<PARENT+176};machines.append(m)
        a,b,z=machines;assert a.memory==z.memory and a.r==z.r and a.f==z.f and a.trace==z.trace
        assert e.public(a.memory,c)==e.public(b.memory,c);count+=1
    assert len(coverage)==44 and results=={0,e.OUTPUT}
    rows=[];window_cases=0;rom=(p.R/'conker/conker.us.bin').read_bytes()
    for pc in(0x15025180,0x15028998):
        entry,end=pc-0x44,pc+8;off=entry-0x15000000+0x2d4b0;body=struct.unpack_from('>19I',rom,off);seen=set();position_offset=0x104 if pc==0x15025180 else 0x4d4
        for n,(state,scene,outcome,effects,connected)in enumerate(itertools.product((0,4),(0,7),(0,1),(0,23),(False,True))):
            c=e.Case(state=state,scene=scene,outcome=outcome,effects=effects,connected=connected,seed=n%12,phase=8*(n&1),fcsr=n%4,angle=e.FLOATS[n%12]);h=e.STACK+c.phase;initial=e.fixture(c)
            initial.update({h+i:(i*17+165)&255 for i in range(768,2048)});initial.update({OWNER+i:(i*29+91)&255 for i in range(64)})
            for j in range(3):e.put(initial,OWNER+4*j,e.FINITE[(n+j)%6])
            e.put(initial,OWNER+16,c.angle);e.put(initial,h+0x770,255);machines=[]
            for leaf in programs:
                m=Oracle(body,leaf,c,entry,initial,(0,),end);m.r[24]=OWNER;m.r[14]=0;m.lo=0
                try:m.run()
                except WindowBoundary:pass
                else:raise AssertionError('Expected original caller window boundary')
                want=qualify_leaf(m);expected=(h+position_offset,c.angle,1,0,2,255,1);assert m.incoming==expected and m.r[2]==want['result']
                seen|={v for v in m.visits if entry<=v<end};machines.append(m)
            a,b,z=machines;assert a.memory==z.memory and a.r==z.r and a.f==z.f and a.trace==z.trace and e.public(a.memory,c)==e.public(b.memory,c);window_cases+=1
        assert len(seen)==19;rows.append(dict(caller='func_1502460C'if pc==0x15025180 else'func_150265CC',executed_window=[hex(entry),hex(end)],actual_words=19,all_words_reached=True,whole_parent_execution_claimed=False,seven_lanes=[hex(position_offset),'float A1 bits',1,0,2,255,1]))
    row=dict(full_original_C_caller=CFN,full_parent_words=44,full_parent_cases=count,full_parent_executions=3*count,all44_parent_words_reached=True,all32_caller_owner_functions_and_complete_padded_object_unchanged=True,caller_existing_five_schedule_guards_preserved=True,caller_raw_before_after_identical_and_padded_literal_retail=True,separate_local_prototype_pointer_result_and_f32_angle_corrected=True,processed_record_bit_signed_coordinate_conversion_and_byte_narrowing_verified=True,leaf_result_ignored_and_parent_returns_one=True,windows=rows,window_cases=window_cases,window_executions=3*window_cases,all_three_incoming_edges_covered=True,complete_new_leaf_and_original_context_copy_helpers_connected=True,raw_ABI_and_public_state_equal_normalized_literal_state_equal=True,other_two_complete_parent_implementations_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
