"""Complete original 19-word object-selector wrapper connected to every child word."""
from pathlib import Path
from dataclasses import replace
import itertools,json,struct,sys
from tools.experiments import game_callback_particle_151b7328_match as p
from tools.tests import game_callback_particle_151b7328_models as g
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
PARENT=0x1506ac0c;RETURN=0x1506ac48;ROM=(p.R/'conker/conker.us.bin').read_bytes();BODY=struct.unpack_from('>19I',ROM,0x980bc)
class Connected(g.Machine):
    def __init__(self,words,c,raw=False):
        self.parent_case=c;self.child_raw=raw;self.pending=False;self.children=[];code=dict(zip(range(g.ENTRY,g.ENTRY+848,4),words));super().__init__(BODY,c,entry=PARENT,connected=code,args=(g.OBJECT,g.U(c.context)));self.raw=False
    def execute(self,w):
        if self.pending and self.current_pc==RETURN:
            self.children.append(dict(case=self.c,initial=self.child_initial,final=dict(self.memory),calls=list(self.calls),observations=list(self.observations),mapped_frames=list(self.mapped_frames),frame=self.frame(),fcsr=self.fcsr,result=self.r[2]));self.pending=False;self.c=self.parent_case;self.raw=False
        super().execute(w)
    def record_call(self,t):
        if t==g.ENTRY:
            args=tuple(map(g.U,self.arguments(5)));assert args==(g.home(self.parent_case)-8,0,8,255,1);self.c=replace(self.parent_case,payload=args[0],index=0,size=8,priority=255,context=1,phase=self.r[29]-g.STACK,fcsr=self.fcsr)
            assert g.read(self.memory,args[0])==g.OBJECT and self.memory[args[0]+4]==self.memory[g.OBJECT+0x3b]
            if self.child_raw:
                a=g.home(self.c)-184;b=a+4;x,y=g.data(self.memory,a,4),g.data(self.memory,b,4)
                for j in range(4):self.memory[a+j]=y[j];self.memory[b+j]=x[j]
            self.raw=self.child_raw;self.child_initial=dict(self.memory);self.provider_count=0;self.pending=True;return
        assert self.pending;super().record_call(t)
def verify(q,c):
    assert not q.pending and len(q.children)==1;child=q.children[0];cc=child['case'];expected,calls,obs,csr,value=g.reference(child['initial'],cc)
    assert child['calls']==calls and child['observations']==obs and child['fcsr']==csr and child['result']==value
    assert g.public(child['final'],cc)==g.public(expected,cc)
    if c.alloc and c.callback:assert g.data(child['final'],g.packet(cc),112)==g.data(expected,g.packet(cc),112)
    assert q.r[2]==value and q.r[29]==g.home(c)and q.r[16:24]==q.before[16:24]and q.r[28:]==q.before[28:]and q.f[20:]==q.before_f[20:]
def main():
    elf=(p.B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,PARENT,76);assert elf[at:at+76]==struct.pack('>19I',*BODY);programs=g.streams();seen=set();count=0
    for alloc,callback,parity,mutation,particle in itertools.product((0,1),(0,1),range(4),(0,3),(0,1)):
        c=g.Case(alloc=alloc,callback=callback,particle=particle,rng=(parity,parity&1,parity>>1),mutation=mutation,ghost=bool(count&1),phase=(count&1)*8,seed=parity,fcsr=parity);ms=[Connected(w,c,raw=j==1).run()for j,w in enumerate(programs)]
        for q in ms:verify(q,c)
        a,b,n=ms
        assert(a.children[0]['calls'],a.children[0]['observations'],a.children[0]['mapped_frames'],a.children[0]['frame'],a.r[2],a.fcsr)==(b.children[0]['calls'],b.children[0]['observations'],b.children[0]['mapped_frames'],b.children[0]['frame'],b.r[2],b.fcsr)
        assert(a.memory,a.r,a.f,a.fcsr,a.trace,a.events)==(n.memory,n.r,n.f,n.fcsr,n.trace,n.events);seen|=a.visits&set(range(PARENT,PARENT+76,4));count+=1
    assert len(seen)==19
    row=dict(cases=count,executions=count*3,full_original_parent_words=19,all_parent_words_reached=True,original_parent_bytes_equal_current_frozen_ELF=True,object_pointer_selector_byte_and_three_retained_bytes_copied=True,five_word_child_call_callback0_size8_priority255_context1=True,full_child112_bytes_and_mapped_frames_equal=True,normalized_literal_parent_and_child_states_equal=True,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
