"""The sole original 43-word argument/continuation window, not its whole parent."""
from pathlib import Path
from dataclasses import replace
import json,struct,sys
from tools.experiments import game_matrix_trail_factory_15107c1c_match as p;from tools.tests import game_matrix_trail_factory_15107c1c_models as g
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
START,CALL,STOP,PARENT=0x150f6748,0x150f67d8,0x150f67f4,0x150f64dc
HEADER=0x270000
class Code(WindowCode):
    def __getitem__(self,pc):
        if pc==CALL+8 and self.owner.in_child:self.owner.finish_child()
        return super().__getitem__(pc)

def initial(c,i):
    m=g.fixture(c);h=g.home(c)
    for j in range(512,1024):m[h+j]=(j*17+c.seed*13+165)&255
    for j in range(-16,112):m[HEADER+j]=(j*29+c.seed*11+90)&255
    m[HEADER+12]=c.priority&255;m[HEADER+1]=c.context&255;g.put(m,h+0xc0,g.ACTOR)
    for j,v in enumerate((160,160,255,155+i%101)):m[h+0x98+j]=v
    elf=(p.B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,c.input_address,12)
    for j,v in enumerate(elf[at:at+12]):m[c.input_address+j]=v
    return m

class Machine(g.Machine):
    def __init__(self,window,body,c,i,poison=None):
        self.in_child=False;self.poison=poison;self.finished=False;connected={g.ENTRY+4*j:w for j,w in enumerate(body)}
        for end in(0x150f66f4,STOP):connected[end]=0
        super().__init__(window,c,memory=initial(c,i),entry=START,arguments=(0,),connected=connected)
        self.base_case=c;h=g.home(c);r0=g.U(0x80000000+i*31337);r1=g.U(0x70000000+i*76543);r2=g.U(0xf0000000+i*12345)
        self.r[16],self.r[17],self.r[18],self.r[19],self.r[20],self.r[22],self.r[23],self.r[30]=r0,r1,r2,1+(i&1),HEADER,43,18,h+0x98
        self.f[0],self.f[20],self.f[22],self.f[24]=g.fp.bits((i%37-18)/32),0x41d80000,0x41800000,0x41a00000
        product,csr=g.fp.calc(2,self.f[0],0x41800000,g.initial_csr(c));spread,_=g.fp.calc(0,product,0x41a00000,csr)
        self.expected_args=tuple(map(g.U,(g.ACTOR,0,c.input_address,r1&255,r2%43-50,r0%18+5,4,0x41d80000,spread,0,2,h+0x98,c.priority&255,c.context&255)))
        self.before=self.r[:];self.before_f=self.f[:];self.code=Code(self.code,self);self.code.ends=(0x150f66f4,STOP)
    def record_call(self,t):
        if t!=g.ENTRY:return super().record_call(t)
        assert not self.in_child and not self.finished;a=tuple(map(g.U,self.arguments(14)));assert a==self.expected_args,('forwarded arguments',a,self.expected_args)
        self.forwarded=a;self.in_child=True;self.child_memory=dict(self.memory);self.child_r=self.r[:];self.child_f=self.f[:];self.child_events=len(self.fp_events);self.child_calls=len(self.calls);self.child_observations=len(self.observations)
        self.c=replace(self.base_case,attachment=a[1],input_address=a[2],heading=a[3],pitch=a[4],duration=a[5],pieces=a[6],width=a[7],spread=a[8],minimum=a[9],maximum=a[10],alignment=a[11]-g.COLOR,priority=a[12],context=a[13],entry_csr=self.fcsr)
        self.calls.append((t,a));self.events.append(('CALL',t,a));self.provider_count=0
    def finish_child(self):
        expected,calls,obs,events,csr,value=g.reference(self.child_memory,self.c)
        assert self.calls[self.child_calls+1:]==calls and self.observations[self.child_observations:]==obs
        assert g.public(self.memory,self.c)==g.public(expected,self.c) and self.fp_events[self.child_events:]==events and self.fcsr==csr and self.r[2]==value
        assert self.r[29]==self.child_r[29] and self.r[16:24]==self.child_r[16:24] and self.r[28:]==self.child_r[28:] and self.f[20:]==self.child_f[20:]
        self.child_value=value;self.in_child=False;self.finished=True
        if self.poison is not None:self.r[2]=self.poison
    def run_window(self):
        try:self.run()
        except WindowBoundary:pass
        else:raise AssertionError('Missing original continuation boundary')
        assert self.finished and not self.in_child;return self

def observable(q):return q.memory,q.calls,q.observations,q.fp_events,q.fcsr,q.condition,q.r[16:24],q.r[28:30],q.r[30],q.f[20:]

def main():
    programs=g.streams();data=(p.O/'original-parent-func_150F64DC.bin').read_bytes();window=struct.unpack('>43I',data[START-PARENT:STOP-PARENT]);seen=set();child=set();outcomes=set()
    for i in range(96):
        c=g.Case(model=(i//2)%2,hit=(i//3)%2,allocated=(i//5)%2==0,input_address=p.SYMBOLS['D_800A1B30'],priority=g.U(0xabcdef00+i),context=g.U(0xcafe0000+i),seed=i,phase=(i&1)*8,mutation=(i//3)%32,rm=(i//11)%4)
        machines=[Machine(window,w,c,i).run_window() for w in programs];a,b,n=machines;assert observable(a)==observable(b)==observable(n) and(a.r,a.f,a.hi,a.lo,a.trace)==(n.r,n.f,n.hi,n.lo,n.trace)
        for poison in(0,0xffffffff):assert observable(Machine(window,programs[0],c,i,poison).run_window())==observable(a)
        seen|={pc for pc in a.visits if START<=pc<STOP};child|={pc for pc in a.visits if g.ENTRY<=pc<g.ENTRY+556};outcomes.add(a.child_value)
    row=dict(cases=96,executions=480,whole_ROM_direct_call_sites=1,all_fourteen_forwarded_words_checked=True,original_child_words_reached=len(child),window_words=43,window_words_reached=len(seen),window=[hex(START),hex(STOP)],actual_postcall_continuations_and_ignored_result_poison=[0,4294967295],all_child_packets_public_mutations_return_and_saved_state=True,ordered_parent_and_child_FP_result_status=True,raw_literal_all_observables_equal=True,returned_values=sorted(outcomes),full_221_word_unmatched_parent_execution_claimed=False,source_installed=False,matching_credit=0)
    (p.O/'caller-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
