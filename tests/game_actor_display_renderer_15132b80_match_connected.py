"""Both literal descriptor draw windows, saved-next publication and returned cursor."""
from tools.tests.game_actor_display_renderer_15132b80_match_model import *
from tools.tests import game_actor_display_renderer_15132b80_match_model as model
from tools.tests.game_actor_display_renderer_15132b80_match_interfaces import header
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests.test_game_projected_packet_draw import native_command
from unittest.mock import patch
import itertools
DESC=0x8008B4A8;DEPTH=0x800DD190;ITER=0x800DD198;BASES=0x800BE9C8;BUDGET=0x800BEBA4
WINDOWS=json.loads((O/'original-draw-windows-v22.json').read_bytes());old_effect=effect
def linked_effect(m,c,t,args,home):
    value=old_effect(m,c,t,args,home)
    if c.mode&8 and t==ENV:put(m,ACTOR+8,0x80070000)
    return value
class CallerCode(WindowCode):
    def __getitem__(self,pc):
        m=self.owner
        if pc==ENTRY:
            assert m.root_saved is not None and read(m.memory,ITER)==0
            m.entries.append((pc,m.r[4],m.r[5],m.r[6]))
        if m.root_saved is not None and pc==m.root_return:
            regs,fprs=m.root_saved;assert tuple(m.r[i]for i in(*range(16,24),28,29,30))==regs and tuple(m.f[20:])==fprs and m.r[31]==pc
            m.root_exits.append((m.r[2],pc));m.root_saved=None
        return super().__getitem__(pc)
class Connected(Machine):
    def record_call(self,t):
        if t==ENTRY:
            args=tuple(map(U,self.arguments(3)));assert args==(output(self.c),ACTOR,U(H(self.c.view))),args
            self.root_args.append(args);self.root_return=self.r[31];self.root_saved=(tuple(self.r[i]for i in(*range(16,24),28,29,30)),tuple(self.f[20:]));return
        super().record_call(t)
def fixture_parent(c,column,which,budget):
    m=fixture(c)
    for p,n in((DESC,101*52),(DEPTH-8,64),(BASES-8,24),(BUDGET-8,20)):
        for i in range(n):m[p+i]=(13*i+7*c.seed+0xA5)&255
    for i,v in enumerate((O/'original-descriptor-table-v22.bin').read_bytes()):m[DESC+i]=v
    descriptor=DESC+52*column;assert read(m,descriptor+8)==ENTRY and m[descriptor+0x30]==1
    if which==2:m[descriptor+0x30]=0
    put(m,ACTOR+8,0);m[DEPTH]=0
    for i in range(6):put(m,ITER+4*i,0xCC000000+i)
    for i in range(2):put(m,BASES+4*i,output(c))
    put(m,BUDGET,budget);m[PAGE]=c.page&255;return m
def run_window(body,c,column,which,budget,mutation=None):
    w=WINDOWS[str(which)];begin=int(w['start'],16);end=int(w['end'],16);words=list(w['words'])
    if mutation is not None:words[mutation[0]]=mutation[1]
    connected={ENTRY+4*i:v for i,v in enumerate(body)}
    m=Connected(tuple(words),c,fixture_parent(c,column,which,budget),entry=begin,connected=connected)
    for reg,value in((16,ACTOR),(17,ITER),(19,output(c)),(20,DESC+52*column),(21,DEPTH),(22,U(c.view)),(23,ITER),(30,0)):m.r[reg]=value
    m.before=m.r[:];m.before_f=m.f[:];m.root_saved=None;m.root_return=None;m.root_args=[];m.root_exits=[];m.entries=[];m.code=CallerCode(m.code,m);m.code.ends={end}
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Missed literal caller-window boundary')
    assert len(m.root_args)==len(m.root_exits)==len(m.entries)==1 and m.root_saved is None
    expected=dict(m.initial);put(expected,ITER,0);expected,calls,observations,result=reference(expected,c)
    assert public(m.memory)==public(expected)and m.calls==calls and m.observations==observations,(c,column,which,'caller/root memory and calls')
    assert m.r[29]==m.before[29]and m.r[16]==0 and m.r[17]==ITER and m.memory[DEPTH]==0
    overflow=int((U(result-output(c))//8)>budget)
    assert m.root_exits[0]==(result,0x15167800 if which==1 else 0x151678B8)
    assert m.r[19]==(output(c)if which==1 and overflow else result)and m.r[30]==(overflow if which==1 else 0)
    return m
def main():
    dest=O/'connected-v23.json';assert not dest.exists()and json.loads((O/'caller-preparation-v22.json').read_bytes())['passed'];count=0;visited={1:set(),2:set()};sites=set()
    with patch.object(model,'effect',linked_effect):
        for column,which,seed,mode,view,flags,selector,budget in itertools.product((25,72),(1,2),(0,255),(0,15),(-32768,-1,0,32767),(0,0x250800,0x251000),(-1,0,2),(0,1000)):
            c=Case(seed=seed,flags=flags,alpha=seed,selector=selector,view=view,page=seed&1,mode=mode,phase=(seed&1)*8);mm=[run_window(w,c,column,which,budget)for w in programs()]
            assert state(mm[1])==state(mm[2]);assert mm[0].memory==mm[1].memory and mm[0].trace==mm[1].trace
            for m in mm:visited[which].update(pc for pc in m.visits if int(WINDOWS[str(which)]['start'],16)<=pc<int(WINDOWS[str(which)]['end'],16));sites.add(m.root_return)
            count+=1
        controls=0
        for which,address,word in((1,0x151677F4,0x02602825),(2,0x151678AC,0x02602825),(1,0x151677FC,0xAE300000),(2,0x151678B4,0xAE300000)):
            c=Case(seed=255,flags=0x251000,selector=0,mode=15);index=(address-int(WINDOWS[str(which)]['start'],16))//4
            try:run_window(programs()[1],c,25,which,1000,(index,word))
            except(AssertionError,KeyError):controls+=1
            else:raise AssertionError('Ineffective actual caller control')
    source=header()+'\n'+(O/'actual-caller-render-view-v22.h').read_text()+'\n';text=(O/'selected-v17.c').read_text();a,b=function_span(text,FN);source+=text[a:b]+'\n'
    source+='typedef char actual_draw_type[__builtin_types_compatible_p(__typeof__(((ListRenderDescriptor*)0)->draw),__typeof__(&func_15132B80))?1:-1];\n'
    good=bad=0
    for opt in('-O0','-O2'):
        for label,pointer_type in(('positive','void*'),('wrong_actor_pointer','u8*')):
            p=O/('caller-SDK-v23-'+opt[1:]+'-'+label+'.c');p.write_text(source+'Gfx *(*actual_binding)(Gfx*,'+pointer_type+',s16)=func_15132B80;\n')
            q=subprocess.run(native_command(opt)+['-c',str(p),'-o',str(p.with_suffix('.o'))],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            if label=='positive':assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;good+=1
            else:assert q.returncode and q.stderr;bad+=1
    row=dict(passed=True,caller_cases=count,caller_runs=count*3,original_parent_words_pinned=348,window_words={n:len(v['words'])for n,v in WINDOWS.items()},visited_window_words={str(n):len(v)for n,v in visited.items()},both_real_draw_JALR_sites=True,actual_registered_columns=[25,72],actual_registrations_mode1=True,second_window_explicit_mode0_fixture=True,root_entry_exit_saved_GPR_FPR_SP_RA_checked=True,original_padded_full_state_equal=True,raw_complete_memory_and_trace_equal=True,saved_next_published_before_mutable_root_and_returned_cursor_or_budget_rollback_checked=True,caller_controls=controls,actual_descriptor_root_type_quiet_compiles=good,wrong_actor_pointer_type_rejections=bad,whole_parent_full_path_and_outer_callers_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
