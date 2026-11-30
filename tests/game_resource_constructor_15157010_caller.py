from tools.experiments import game_resource_constructor_15157010_packet as target_packet
"""Five authentic eight-word setup/return windows and the complete 32-word wrapper."""
from dataclasses import replace
import json,struct
from tools.tests import game_resource_constructor_15157010_guest as g
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
O=g.O

class Caller(g.Machine):
    def __init__(self,words,c,rom,whole=False,control=None):
        self.whole=whole
        if whole:
            start=0x184D48;count=32;entry=0x15157898
            arguments=(g.descriptor(c),g.EXTRA,c.selector,c.scale,c.records,c.value,c.extra,c.mode,c.owner)
        else:
            start=rom-24;count=8;entry=0x15000000+start-0x2D4B0;arguments=g.args(c)
            if rom==0x128438:c=replace(c,desc=g.STACK+c.phase+0xC4)
            if rom==0x204200:c=replace(c,desc=g.STACK+c.phase+0x50)
        window=list(struct.unpack_from('>'+str(count)+'I',(g.R/'conker/conker.us.bin').read_bytes(),start))
        if control is not None:window[control[0]]=control[1]
        super().__init__(window,c,entry=entry,arguments=arguments,connected=dict(zip(range(g.ENTRY,g.ENTRY+436,4),words)))
        self.entered=[];self.expected=None;self.target_saved=None
        self.wanted=list(g.args(c))
        if whole:self.wanted[5]=g.u32(c.extra+0x38);self.wanted[6]=c.mode&255
        if not whole:
            home=g.STACK+c.phase
            self.r[20]=c.mode;self.r[21]=c.owner;self.r[22]=c.mode;self.r[23]=c.owner
            self.r[8]=c.extra;self.r[9]=c.owner;self.r[10]=c.extra;self.r[11]=c.mode;self.r[12]=c.value;self.r[13]=c.owner
            self.r[14]=c.value;self.r[15]=g.u32(c.extra-0x38);self.r[24]=0;self.r[25]=c.mode&255
            self.r[16]=g.EXTRA;self.r[1]=0x11223344;self.f[0]=0x3F800000
            if rom==0x184D88:
                self.r[8]=c.owner;g.put(self.memory,home+0x38,c.selector);g.put(self.memory,home+0x40,c.records)
                self.wanted[6]=c.mode&255
            if rom in (0x128438,0x204200):
                self.wanted[1:5]=[0,0x3F800000,0,0]
            if rom==0x1ECA88:self.wanted[4]=0
            if rom==0x204200:self.r[8]=c.mode
            # The literal prefix's undefined input GPRs are bounded fixture inputs,
            # not a claim that the entire enclosing large caller was executed.
            stop=entry+32
            class Boundary(WindowCode):ends=(stop,)
            self.code=Boundary(self.code,self)
            self.code[stop]=0 # JR validates ownership before the boundary fetch.
        self.wanted=tuple(map(g.u32,self.wanted))
        self.initial=dict(self.memory)
    def record_call(self,t):
        if t==g.ENTRY:
            self.home=self.r[29];a=tuple(self.arguments(8));self.entered.append(a)
            assert a==self.wanted,('original caller arguments',a,self.wanted)
            self.expected=g.reference(dict(self.memory),self.c,self.home,a)
            self.target_saved=[self.r[i]for i in (*range(16,24),28,29,30)];return
        super().record_call(t)
    def finish(self):
        if self.whole:self.run()
        else:
            try:self.run();raise AssertionError('missing original return boundary')
            except WindowBoundary:pass
        assert len(self.entered)==1
        want,calls,obs,result=self.expected
        if self.whole and result:
            calls=calls+[(g.COPY,(result+0x120,g.EXTRA,0x38))]
            for i in range(0x38):want[result+0x120+i]=want[g.EXTRA+i]
        assert self.calls==calls and g.public(self.memory,self.c)==want and self.r[2]==result
        assert self.observations[:len(obs)]==obs
        if not self.whole:assert [self.r[i]for i in (*range(16,24),28,29,30)]==self.target_saved
        return self

def main():
    target_packet.prepare()
    programs=g.streams();census=json.loads((O/'caller-census.json').read_bytes())
    assert len(census)==5 and all(row['kind']=='JAL'for row in census)
    executions=0
    for row in census:
        for c in (g.Case(),g.Case(success=0),g.Case(records=0,mutation=1,phase=8)):
            xs=[Caller(w,c,int(row['ROM'],16)).finish()for w in programs]
            assert all(g.q.state(x)==g.q.state(xs[0])for x in xs[1:]);executions+=4
    for c in (g.Case(),g.Case(success=0),g.Case(records=0),g.Case(mutation=1,private=1,phase=8),g.Case(mutation=3,failure=1)):
        xs=[Caller(w,c,0,whole=True).finish()for w in programs]
        assert all(g.q.state(x)==g.q.state(xs[0])for x in xs[1:]);executions+=4
    controls=[]
    # The window prefixes have independently required values/locations.
    original=Caller(programs[0],g.Case(),0x128438).finish()
    for label,index,word in [('wrong-owner-input',0,0xAFB6001C),('wrong-scale-word',5,0x3C064000)]:
        try:Caller(programs[0],g.Case(),0x128438,control=(index,word)).finish();raise RuntimeError('ineffective '+label)
        except AssertionError as e:assert 'original caller arguments' in str(e)
        controls.append(label)
    report=dict(executions=executions,authentic_direct_call_sites=5,literal_entry_pointers=0,
        original_setup_return_windows_words=8,complete_original_wrapper_words=32,
        all_eight_argument_words_connected=True,return_registers_checked_at_five_sites=True,
        wrapper_nonnull_copy_and_return_connected=True,
        full_boundary_states_equal=True,effective_controls=controls,
        large_enclosing_callers_and_opaque_providers_not_qualified=True,
        source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-caller.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report

if __name__=='__main__':main()
