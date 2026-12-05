"""The complete sixteen-word actor wrapper, connected to the full candidate child."""
from pathlib import Path
from dataclasses import replace
import itertools,json,struct,sys
from tools.experiments import game_particle_packet_151b7144_match as p
from tools.tests import game_particle_packet_151b7144_models as g
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
PARENT=0x1506aa08;TAIL=0x151b6320;ROM=(p.R/'conker/conker.us.bin').read_bytes();BODY=struct.unpack_from('>16I',ROM,PARENT-0x15000000+0x2d4b0);CHILD_RETURN=PARENT+4*next(i for i,w in enumerate(BODY)if w>>26==3 and((w&0x3ffffff)<<2)==(g.ENTRY&0xfffffff))+8
class Connected(g.Machine):
    def __init__(self,words,c,raw=False):
        self.parent_case=c;self.child_raw=raw;self.pending=False;self.children=[];self.tail_calls=[];code=dict(zip(range(g.ENTRY,g.ENTRY+484,4),words));super().__init__(BODY,c,entry=PARENT,connected=code,args=(c.point,g.U(c.extra)));self.raw=False
    def close_child(self):
        self.children.append(dict(case=self.c,initial=self.child_initial,final=dict(self.memory),calls=self.calls[self.child_call_start:],observations=self.observations[self.child_observation_start:],mapped_frames=self.mapped_frames[self.child_frame_start:],final_frame=self.frame(),fcsr=self.fcsr,result=self.r[2]));self.pending=False;self.c=self.parent_case;self.raw=False
    def execute(self,w):
        if self.pending and self.current_pc==CHILD_RETURN:self.close_child()
        super().execute(w)
    def record_call(self,t):
        if t==g.ENTRY:
            args=tuple(map(g.U,self.arguments(3)));self.events.append(('CHILD',t,args));assert not self.pending;self.c=replace(self.parent_case,point=args[0],mode=args[1],extra=args[2],phase=self.r[29]-g.STACK,fcsr=self.fcsr)
            if self.child_raw:
                a=g.home(self.c)-152+32;b=a+4;x,y=g.data(self.memory,a,4),g.data(self.memory,b,4)
                for j in range(4):self.memory[a+j]=y[j];self.memory[b+j]=x[j]
            self.raw=self.child_raw;self.child_initial=dict(self.memory);self.child_call_start=len(self.calls);self.child_observation_start=len(self.observations);self.child_frame_start=len(self.mapped_frames);self.provider_count=0;self.pending=True;return
        if t==TAIL:
            assert not self.pending;args=tuple(map(g.U,self.arguments(3)));self.tail_calls.append((t,args));self.events.append(('TAIL',t,args));return
        assert self.pending;super().record_call(t)
    def hook(self,t):
        if t!=TAIL:return super().hook(t)
        g.put(self.memory,g.MARK,g.read(self.memory,g.MARK)+1)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=0x87654321;self.fcsr=g.provider_csr(self.c,7);self.condition=bool(self.fcsr&0x800000)
def verify(q,c):
    assert not q.pending and len(q.children)==1;child=q.children[0];cc=child['case'];assert(cc.point,cc.mode,cc.extra)==(c.point,255,1)
    expected,calls,obs,csr,value=g.reference(child['initial'],cc);assert child['calls']==calls and child['observations']==obs and child['fcsr']==csr;assert g.public(child['final'],cc)==g.public(expected,cc)and g.data(child['final'],g.packet(cc),112)==g.data(expected,g.packet(cc),112)
    assert q.tail_calls==[(TAIL,(c.point,255,1))];g.put(expected,g.MARK,g.read(expected,g.MARK)+1);assert g.public(q.memory,c)==g.public(expected,c)
    assert q.r[29]==g.home(c)and q.r[16:24]==q.before[16:24]and q.r[28:]==q.before[28:]and q.f[20:]==q.before_f[20:];return child
def observable(q,c):
    ch=q.children[0];return(g.public(q.memory,c),q.tail_calls,ch['calls'],ch['observations'],ch['mapped_frames'],ch['final_frame'],q.r,q.f,q.fcsr,q.condition,q.hi,q.lo)
def main():
    elf=(p.B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,PARENT,64);assert elf[at:at+64]==struct.pack('>16I',*BODY);programs=g.streams();seen=set();count=0
    for value,parity,mutation,outcome in itertools.product((0,1,55,56,0x7fffffff,0x80000000,0xffffffff),range(4),(0,3),(0,1)):
        c=g.Case(rng=(parity&1,(parity>>1)&1,value,value),mutation=mutation,ghost_homes=bool(count&1),outcome=outcome,phase=(count&1)*8,seed=parity,fcsr=parity,extra=value);ms=[Connected(w,c,raw=j==1).run()for j,w in enumerate(programs)]
        for q in ms:verify(q,c)
        assert all(observable(q,c)==observable(ms[0],c)for q in ms[1:]);a,b=ms[0],ms[2];assert(a.memory,a.trace,a.events)==(b.memory,b.trace,b.events);seen|=a.visits&set(range(PARENT,PARENT+64,4));count+=1
    assert len(seen)==16
    row=dict(cases=count,executions=count*3,full_original_parent_words=16,all_parent_words_reached=True,original_parent_bytes_equal_current_frozen_ELF=True,child_void_return_ignored_and_same_actor_reloaded_for_next_callback=True,three_word_child_call_priority255_context1=True,guest_child_home_redirects_do_not_replace_parent_saved_actor=True,full_child112_bytes_and_mapped_frames_equal=True,normalized_literal_parent_and_child_states_equal=True,following_callback_typed_opaque=True,hardware_or_gameplay_acceptance_claimed=False,source_installed=False,matching_credit=0);(p.O/'caller-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
