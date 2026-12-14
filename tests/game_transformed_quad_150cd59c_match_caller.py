"""Actual callback slot17, signed view, returned pointer and null/free window.

Only the named 26-word original dispatcher window is newly executed here.
The complete original295 words and real39-entry table remain pinned, not C.
"""
from tools.tests.game_transformed_quad_150cd59c_match_guest import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
START=0x1513DC00;GOOD=0x1513DC68;BAD=0x1513DF88;FREE=0x100043B4;TABLE=0x80089E1C
class Caller(Machine):
    def record_call(self,t):
        if t in(ENTRY,FREE):
            a=tuple(map(U,self.arguments(2)));self.calls.append((t,a));self.events.append(('CALL',t,a));self.snapshots.append(snapshot(self.memory))
        else:super().record_call(t)
    def hook(self,t):
        if t!=FREE:return super().hook(t)
        a=self.calls[-1][1];assert a[1]==2;self.memory[a[0]]^=0x55
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.r[2]=0xbeef
def execute(words,c,cache=1,selector=17):
    rom=(O/'original-dispatcher-v13.bin').read_bytes();part=struct.unpack_from('>26I',rom,START-0x1513DB00)
    mem=fixture(c);mem[ACTOR+0x73]=selector
    table=(O/'original-callback-table-v13.bin').read_bytes();mem.update({TABLE+i:v for i,v in enumerate(table)})
    assert read(mem,TABLE+17*4)==ENTRY
    if not cache:put(mem,q.slot(c),0)
    h=STACK+c.phase;put(mem,h+0x90,0x91000);put(mem,h+0x9a,c.view,2)
    code=dict(zip(range(ENTRY,ENTRY+604,4),words));code[GOOD]=0;code[BAD]=0
    m=Caller(part,c,memory=mem,entry=START,arguments=(0,0,U(c.view)),connected=code)
    m.r[16]=m.before[16]=ACTOR;m.code=WindowCode(m.code,m);m.code.ends=(GOOD,BAD)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Missing caller boundary')
    rc=replace(c,view=half(c.view));ref=Reference(mem,rc).run();want=q.public(ref.m,c);calls=[(ENTRY,(ACTOR,U(half(c.view)))),*ref.calls]
    if ref.value:
        assert m.code.ends and m.r[2]==ref.value;assert read(m.memory,h+0x6c)==ref.value
    else:
        p=read(ref.m,q.slot(c))
        if p:calls.append((FREE,(p,2)));want[p]^=0x55;put(want,q.slot(c),0)
        assert m.r[2]==0x91000 and read(m.memory,h+0x6c)==0
    assert q.public(m.memory,c)==want and m.calls==calls,(c,'actual caller memory/calls')
    assert m.r[29]==h and m.r[16]==ACTOR
    return m
def main():
    dest=O/'caller-v19.json';assert not dest.exists();rows=[Case(view=v,fresh=f,success=s,rm=rm,motion=motion,connected=mode)for v,f,s,rm,motion,mode in itertools.product((0,3,0xffff,0x12340002),(0,1),(0,1),range(4),(bits(-1.),0),(0,15))];cover=set()
    for c in rows:
        for cache in(0,1):
            ms=[execute(w,c,cache)for w in streams()];assert observation(ms[0])==observation(ms[1])and ms[0].memory==ms[1].memory and ms[0].trace==ms[1].trace;assert state(ms[0])==state(ms[2]);cover|=set(ms[0].visits)&set(range(START,GOOD,4))
    assert cover==set(range(START,GOOD,4))
    controls=0
    for selector in(16,18):
        try:execute(streams()[0],Case(),selector=selector)
        except(AssertionError,KeyError):controls+=1
        else:raise AssertionError('Wrong descriptor was accepted')
    row=dict(passed=True,cases=len(rows)*2,executions=len(rows)*6,actual_window_words=26,all_window_words_visited=True,actual_table_entries=39,target_slot=17,original_parent_words_pinned=295,original_parent_new_full_qualification=False,signed_view_null_free_cache_clear_and_return_consumption=True,effective_wrong_slot_controls=controls,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
