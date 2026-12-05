"""Original emission-loop window: seven arguments, real slot 11 and ignored result."""
from pathlib import Path
import itertools,json,struct,sys
from tools.experiments import game_directional_particle_150e03f8_match as p
from tools.tests import game_directional_particle_150e03f8_models as g
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

WINDOW,END,RETURN,NOOP,TABLE=0x15134528,0x15134628,0x15134604,0x151348f0,0x80089a70

class Code(WindowCode):
    def __getitem__(self,pc):
        if pc==RETURN and self.owner.in_child:self.owner.finish_child()
        return super().__getitem__(pc)

class Machine(g.Machine):
    def __init__(self,words,body,c,initial,noop,raw):
        code=dict(zip(range(g.ENTRY,g.ENTRY+512,4),body));code.update(zip(range(NOOP,NOOP+24,4),noop));code[END]=0
        super().__init__(words,c,raw=raw,memory=initial,entry=WINDOW,connected=code)
        self.in_child=False;self.forwardings=[];self.child_count=0;self.outer_count=0;self.expected_child=None
        self.r[16]=g.OWNER;self.f[28]=g.bits(1.);self.f[30]=c.direction[0]
        self.f[14],self.f[16]=c.direction[1:];self.f[2]=g.read(self.memory,g.OWNER+0x50)
        self.before_parent=dict(self.memory);self.code=Code(self.code,self);self.code.ends=(END,)
    def record_call(self,t):
        if t in(g.ENTRY,NOOP):
            args=(self.f[12],self.f[14],self.r[6],self.r[7],self.get(self.r[29]+16,4),self.get(self.r[29]+20,4),self.get(self.r[29]+24,4))
            self.forwardings.append((t,args))
            if t==g.ENTRY:
                self.in_child=True;self.provider_count=self.ri=self.fi=0
                self.child_start=(len(self.calls),len(self.observations));self.child_regs=self.r[:];self.child_f=self.f[:]
                self.expected_child=g.reference(dict(self.memory),self.c,values=args,entry_csr=self.fcsr)
            return
        if self.in_child:return super().record_call(t)
        assert t==g.FRNG;self.calls.append((t,()));self.outer_count+=1
    def hook(self,t):
        if self.in_child:return super().hook(t)
        assert t==g.FRNG
        g.put(self.memory,g.MARK,g.read(self.memory,g.MARK)+1)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.f[0]=g.bits(.25)
        self.hi,self.lo=0xa5000010,0xa5000011
        self.fcsr=g.provider_csr(self.c,100+self.outer_count);self.condition=bool(self.fcsr&0x800000)
    def finish_child(self):
        expected,calls,observations,csr=self.expected_child;start,obs_start=self.child_start
        assert self.calls[start:]==calls and self.observations[obs_start:]==observations
        assert g.public(self.memory,self.c)==g.public(expected,self.c)and self.fcsr==csr
        assert self.r[29]==g.home(self.c)and self.r[16:24]==self.child_regs[16:24]and self.r[28:31]==self.child_regs[28:31]and self.f[20:]==self.child_f[20:]
        self.in_child=False;self.child_count+=1

def main():
    rom=(p.R/'conker/conker.us.bin').read_bytes();elf=(p.B/'conker/build/conker.us.elf').read_bytes()
    words=struct.unpack('>64I',rom[0x1619d8:0x161ad8]);noop=struct.unpack('>6I',rom[0x161da0:0x161db8]);table=(p.O/'original-table.bin').read_bytes()
    for entry,blob in((WINDOW,struct.pack('>64I',*words)),(NOOP,struct.pack('>6I',*noop))):
        at=elf_slot_offset(elf,entry,len(blob));assert elf[at:at+len(blob)]==blob
    visited=set();cases=children=0;ignored={};streams=g.streams()
    for pending,selector,seed,rm,phase,answer in itertools.product((0.,1.,2.,3.5),(0,11,'null'),(0,255),range(4),(0,8),(0,0xffffffff)):
        c=g.Case(seed=seed,fcsr=rm,phase=phase,mutation=seed%8,submit_return=answer)
        initial=g.fixture(c)
        for a,value in enumerate(table):initial[TABLE+a]=value
        initial[g.OWNER+0x3b]=0 if selector==0 else 11
        if selector=='null':g.put(initial,TABLE+44,0)
        g.put(initial,g.OWNER+0x30,g.bits(2.25));g.put(initial,g.OWNER+0x50,g.bits(pending))
        for j,value in enumerate(c.coords):g.put(initial,g.home(c)+0xa4+4*j,value)
        all_states=[]
        for j,body in enumerate(streams):
            memory=dict(initial)
            if j==1:
                base=g.home(c)-144
                for a,b in g.CELLS.items():
                    for k in range(4):memory[base+a+k]=initial[base+b+k]
            q=Machine(words,body,c,memory,noop,j==1)
            try:q.run()
            except WindowBoundary:pass
            else:raise AssertionError('Window boundary not reached')
            assert not q.in_child
            emissions=0;remaining=pending
            while remaining>1.:emissions+=1;remaining-=1.
            assert g.read(q.memory,g.OWNER+0x50)==g.bits(remaining)
            assert q.child_count==(emissions if selector==11 else 0)
            assert q.outer_count==emissions*(1 if selector=='null'else 4)
            wanted=[]
            for coordinate,direction in zip(c.coords,c.direction):
                v,_=g.fp.calc(2,direction,g.bits(.25),0);v,_=g.fp.calc(0,coordinate,v,0);v,_=g.fp.calc(0,v,g.bits(2.25),0);v,_=g.fp.calc(1,v,g.bits(1.125),0);wanted.append(v)
            assert q.forwardings==([]if selector=='null'else[(NOOP if selector==0 else g.ENTRY,(*wanted,*c.direction,g.OWNER))]*emissions)
            assert q.r[29]==g.home(c)and q.r[16]==g.OWNER and q.r[17]==TABLE and q.f[28]==g.bits(1.)and q.f[30]==c.direction[0]
            all_states.append((g.public(q.memory,c),q.r,q.f,q.fcsr,q.condition,q.calls,q.forwardings))
            visited.update(pc for pc in q.visits if WINDOW<=pc<END)
            if j==0:children+=q.child_count
        assert all_states[0]==all_states[1]==all_states[2]
        key=(pending,selector,seed,rm,phase)
        value=(all_states[0][0],all_states[0][-1])
        if key in ignored:assert ignored[key]==value,'Caller consumed the void callback return'
        else:ignored[key]=value
        cases+=1
    assert len(visited)==64
    row=dict(cases=cases,executions=3*cases,target_children_per_stream=children,original_parent_words=261,
             qualified_window_words=64,window_words_reached=64,window='0x15134528..0x15134628',
             actual_table_slot11_and_all_seven_forwarded_arguments=True,void_return_zero_and_minus_one_ignored=True,
             every_connected_child_against_independent_contract=True,repeated_emissions_and_noop_callback=True,
             synthetic_NULL_slot_separate_from_retail_data=True,parent_upstream_gates_and_transforms_outside_window=True,
             full_parent_path_or_hardware_gameplay_coverage_claim=False,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
