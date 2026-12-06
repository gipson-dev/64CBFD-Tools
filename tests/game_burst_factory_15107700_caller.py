"""All three original argument/continuation windows connected to the complete factory.

The two unmatched enclosing parents are not claimed as fully executed.
"""
from pathlib import Path
from dataclasses import replace
import json,struct,sys
from tools.experiments import game_burst_factory_15107700_match as p;from tools.tests import game_burst_factory_15107700_models as g
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests.game_burst_factory_15107700_normalize import SOURCES
SPECS=(
 dict(name='func_150265CC',entry=0x150265cc,start=0x15028e9c,call=0x15028f1c,stop=0x15028f2c,ends=(0x15029ba4,),color=0x3e0),
 dict(name='func_150B54A8',entry=0x150b54a8,start=0x150b561c,call=0x150b5698,stop=0x150b56c0,ends=(0x150b55c8,0x150b56c0),color=0x94),
 dict(name='func_150DFEFC',entry=0x150dfefc,start=0x150e0134,call=0x150e01c4,stop=0x150e01e0,ends=(0x150e00e0,0x150e01e0),color=0x8c))
HEADER,CONTROL=0x260000,0x261000
class Code(WindowCode):
    def __getitem__(self,pc):
        if pc==self.owner.spec['call']+8 and self.owner.in_child:self.owner.finish_child()
        return super().__getitem__(pc)
def initial(c,spec,i):
    m=g.fixture(c);h=g.home(c)
    for j in range(512,2048):m[h+j]=(j*17+c.seed*13+165)&255
    for base in(HEADER,CONTROL):
        for j in range(-16,112):m[base+j]=(j*29+c.seed*11+90)&255
    m[HEADER+12]=c.priority&255;m[HEADER+1]=c.context&255
    g.put(m,h+0x764,g.ACTOR);g.put(m,h+0x770,c.priority);g.put(m,h+0x3dc,c.spread);g.put(m,h+0xe4,g.U(0x80000000+i*31337));g.put(m,h+168,g.ACTOR)
    g.put(m,CONTROL+8,g.fp.bits(4.0 if i&1 else 0.0))
    rgb=(186,210,255) if spec['name']=='func_150B54A8' else (174,210,255)
    for j,v in enumerate((*rgb,(c.seed%61)+150)):m[h+spec['color']+j]=v
    return m
class Machine(g.Machine):
    def __init__(self,window,body,c,spec,i,poison=None):
        self.spec=spec;self.in_child=False;self.poison=poison;self.expected_args=None
        connected={g.ENTRY+4*j:w for j,w in enumerate(body)}
        for end in spec['ends']:connected[end]=0
        super().__init__(window,c,memory=initial(c,spec,i),entry=spec['start'],arguments=(0,),connected=connected)
        self.base_case=c;h=g.home(c);r0=g.U(0x80000000+i*31337);r1=g.U(0x70000000+i*76543);r2=g.U(0xf0000000+i*12345)
        if spec['name']=='func_150265CC':self.r[16]=r1;self.r[2]=r2
        elif spec['name']=='func_150B54A8':
            self.r[16],self.r[18],self.r[19],self.r[20],self.r[21],self.r[22],self.r[17],self.r[30]=r1,r0,r2,HEADER,101,g.ACTOR,CONTROL,h+spec['color']
            self.f[0],self.f[20],self.f[22],self.f[24],self.f[26]=g.fp.bits(.1),0x3f800000,0x43010000,0x42960000,0x420c0000
        else:
            self.r[16],self.r[19],self.r[18],self.r[20],self.r[22],self.r[23],self.r[30],self.r[17]=r1,r0,r2,HEADER,129,21,h+spec['color'],1+(i&1)
            self.f[0],self.f[20],self.f[22],self.f[24]=g.fp.bits(.1),0x42200000,0x41a00000,0x41c80000
        if spec['name']=='func_150265CC':spread=c.spread;pitch=r1%129-63;duration=r2%21+10;width=0x42200000;maximum=2;priority=c.priority;context=1
        else:
            product,csr=g.fp.calc(2,g.fp.bits(.1),0x42960000 if spec['name']=='func_150B54A8'else 0x41a00000,g.initial_csr(c))
            spread,_=g.fp.calc(0,product,0x420c0000 if spec['name']=='func_150B54A8'else 0x41c80000,csr)
            pitch=r1%(101 if spec['name']=='func_150B54A8'else 129)-63;duration=(r2&15)+15 if spec['name']=='func_150B54A8'else r2%21+10;width=0x43010000 if spec['name']=='func_150B54A8'else 0x42200000;maximum=1 if spec['name']=='func_150B54A8'else 2;priority=c.priority&255;context=c.context&255
        self.expected_args=tuple(map(g.U,(g.ACTOR,g.S16(r0&255),g.S16(pitch),g.S16(duration),4,width,spread,0,maximum,h+spec['color'],priority,context)))
        self.before=self.r[:];self.before_f=self.f[:];self.code=Code(self.code,self);self.code.ends=spec['ends'];self.finished=False
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(0,2,60):
            a,b=self.f[fs],self.f[ft];self.fp_events.append((fn,a,b,self.fcsr&3));value,self.fcsr=g.fp.calc(fn,a,b,self.fcsr)
            if fn==60:self.condition=bool(value)
            else:self.f[fd]=value
        else:super().execute(w)
    def record_call(self,t):
        if t!=g.ENTRY:return super().record_call(t)
        assert not self.in_child and not self.finished
        a=tuple(map(g.U,self.arguments(12)));assert a==self.expected_args,(self.spec['name'],'forwarded args',a,self.expected_args)
        self.forwarded=a;self.in_child=True;self.child_memory=dict(self.memory);self.child_r=self.r[:];self.child_f=self.f[:];self.child_events=len(self.fp_events);self.child_calls=len(self.calls);self.child_observations=len(self.observations)
        self.c=replace(self.base_case,heading=a[1],pitch=a[2],duration=a[3],pieces=a[4],width=a[5],spread=a[6],minimum=a[7],maximum=a[8],alignment=a[9]-g.COLOR,priority=a[10],context=a[11],entry_csr=self.fcsr)
        self.calls.append((t,a));self.events.append(('CALL',t,a));self.provider_count=0
    def finish_child(self):
        expected,calls,obs,events,csr,value=g.reference(self.child_memory,self.c)
        assert self.calls[self.child_calls+1:]==calls and self.observations[self.child_observations:]==obs,(self.spec['name'],'child calls/packets')
        assert g.public(self.memory,self.c)==g.public(expected,self.c) and self.fp_events[self.child_events:]==events and self.fcsr==csr and self.r[2]==value,(self.spec['name'],'child state')
        assert self.r[29]==self.child_r[29] and self.r[16:24]==self.child_r[16:24] and self.r[28:]==self.child_r[28:] and self.f[20:]==self.child_f[20:],(self.spec['name'],'child ABI')
        self.child_value=value;self.in_child=False;self.finished=True
        if self.poison is not None:self.r[2]=self.poison
    def run_window(self):
        try:self.run()
        except WindowBoundary:pass
        else:raise AssertionError('No original continuation boundary')
        assert self.finished and not self.in_child
        return self
def observable(m):return m.memory,m.calls,m.observations,m.fp_events,m.fcsr,m.condition,m.r[16:24],m.r[28:30],m.r[30],m.f[20:]
def main():
    programs=g.streams();rows=[];executions=0;coverage=[set(),set(),set()];child_seen=[set(),set(),set()]
    for spec in SPECS:
        data=(p.O/('original-parent-'+spec['name']+'.bin')).read_bytes();start=spec['start']-spec['entry'];window=struct.unpack('>%dI'%((spec['stop']-spec['start'])//4),data[start:start+spec['stop']-spec['start']]);seen=set();outcomes=set()
        for i in range(96):
            c=g.Case(model=(i//2)%2,hit=(i//3)%2,allocated=(i//5)%2==0,priority=g.U(0xabcdef00+i),context=g.U(0xcafe0000+i),seed=i,phase=(i&1)*8,mutation=(i//7)%16,rm=(i//11)%4)
            machines=[Machine(window,w,c,spec,i).run_window() for w in programs]
            a,b,n=machines;assert observable(a)==observable(b)==observable(n),(spec['name'],i,'whole connected window');assert(a.r,a.f,a.hi,a.lo,a.trace)==(n.r,n.f,n.hi,n.lo,n.trace)
            for side,m in enumerate(machines):coverage[side]|=m.visits;child_seen[side]|={pc for pc in m.visits if g.ENTRY<=pc<g.ENTRY+484}
            for poison in(0,0xffffffff):
                q=Machine(window,programs[0],c,spec,i,poison).run_window();assert observable(q)==observable(a),(spec['name'],i,'ignored result poison')
            executions+=5;seen|={pc for pc in a.visits if spec['start']<=pc<spec['stop']};outcomes.add(a.child_value)
        rows.append(dict(parent=spec['name'],start=hex(spec['start']),call=hex(spec['call']),return_PC=hex(spec['call']+8),window_words=len(window),window_words_reached=len(seen),cases=96,executions=480,returned_values=sorted(outcomes),full_enclosing_parent_execution_claimed=False))
    dead={17,23,24,25,29,30,92}
    assert child_seen[0]==child_seen[2]==set(range(g.ENTRY,g.ENTRY+484,4))-{g.ENTRY+4*j for j in dead},sorted((pc-g.ENTRY)//4 for pc in set(range(g.ENTRY,g.ENTRY+484,4))-child_seen[0])
    assert child_seen[1]==set(range(g.ENTRY,g.ENTRY+484,4))-{g.ENTRY+4*SOURCES[j] for j in dead}
    row=dict(cases=288,executions=executions,all_three_ROM_JAL_sites_connected=True,all_twelve_forwarded_words_checked_against_independent_formulas=True,original_child_words_reached=114,unused_duration_minus_one_paths_separately_qualified_by_standalone_guest_tests=True,all_child_packets_public_mutations_return_and_saved_state=True,ordered_parent_and_child_FP_result_status=True,actual_postcall_continuations_and_ignored_result_poison=[0,4294967295],normalized_literal_register_memory_FP_accesses_equal=True,raw_window_observables_equal=True,parent_windows=rows,full_unmatched_3451_or_199_word_parent_coverage_claimed=False,source_installed=False,matching_credit=0)
    (p.O/'caller-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
