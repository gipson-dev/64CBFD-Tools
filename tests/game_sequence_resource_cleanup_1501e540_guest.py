"""Literal cleanup streams with bounded one-word services, not a heap emulator."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_sequence_resource_cleanup_1501e540_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY,FREE=0x1501E540,0x10004074
SYMS={name:row[1] for _,name,row,_ in symbol_rows((p.B/'conker/build/conker.us.elf').read_bytes()) if name}
ROOT,ROOT_B,HEADER,HEADER_B,DESC,DESC_B,GATES,GATES_B=0x50000,0x50100,0x51000,0x51100,0x60000,0x61000,0x70000,0x70100
GLOBALS,GLOBAL_SIZE=0x800C3500,0x880
NAMES=('D_800C3668','D_800C3A50','D_800C3958','D_800C35C8','D_800C35D0','D_800C35D8','D_800C35E0')
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
class Mismatch(AssertionError):pass
class Unmapped(AssertionError):pass
@dataclass(frozen=True)
class Case:
    slot:int=0;count:int=3;pattern:int=1;mode:int=0;phase:int=0;seed:int=0;root:int=1;nulls:int=0
def slot_at(name,c):return U(SYMS[name]+c.slot*4)
def row_at(c,slot=None):return U(SYMS['D_800C3960']+(c.slot if slot is None else slot)*120)
def public(m):return {a:v for a,v in m.items() if not STACK-2048<=a<STACK+2304}
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-2048,2304)}
    for base,size in ((GLOBALS,GLOBAL_SIZE),(ROOT,0x200),(HEADER,0x200),(DESC,0x2000),(GATES,0x200)):
        m.update({base+i:(i*29+c.seed*11+0x5a)&255 for i in range(size)})
    put(m,ROOT,HEADER);put(m,ROOT_B,HEADER_B);put(m,HEADER,c.count,2);put(m,HEADER_B,2,2)
    for i in range(32):
        gate=(0,1,i&1,0xffff,int(i==0),int(i==c.count-1))[c.pattern]
        put(m,GATES+i*2,gate,2);put(m,GATES_B+i*2,int(i%3==0),2)
        for base in (DESC,DESC_B):
            put(m,base+i*64+4,0 if c.nulls and i%2==0 else base+0x20000+i*0x100)
            put(m,base+i*64+0x38,0 if c.nulls and i%2 else base+0x30000+i*0x100)
    for slot in (0,1):
        values=(ROOT if c.root else 0,DESC,0x82000,GATES,0x83000,0x84000,0x85000)
        for name,value in zip(NAMES,values):put(m,SYMS[name]+slot*4,value)
        for i in range(30):put(m,SYMS['D_800C3960']+slot*120+i*4,0 if c.nulls and i%2 else 0x90000+slot*0x10000+i*0x100)
    put(m,SYMS['D_800C3D50'],0 if c.nulls else 0xc0000)
    return m
def cases():
    for n,(slot,count,pattern,nulls,root) in enumerate(itertools.product((0,1),(0,1,2,3,30),range(6),(0,1),(0,1))):
        yield Case(slot,count,pattern,0,8*(n&1),n%7,root,nulls)
    for slot,count,pattern,mode in itertools.product((0,1),(0,1,3),range(6),range(1,12)):
        yield Case(slot,count,pattern,mode,8*(mode&1),mode%7)
    for slot in (0,1):yield Case(slot,65535,1,1)
def effect(m,c,arg,ordinal,home):
    if ordinal==1:
        if c.mode==1:put(m,HEADER,0,2)
        elif c.mode==2:put(m,slot_at('D_800C3A50',c),DESC_B)
        elif c.mode==3:put(m,slot_at('D_800C35C8',c),GATES_B)
        elif c.mode==4:put(m,HEADER,3,2)
        elif c.mode==5:put(m,slot_at('D_800C3668',c),ROOT_B)
        elif c.mode==6:put(m,SYMS['D_800C3D50'],0xc0100)
        elif c.mode==7:put(m,home,1-c.slot)
        elif c.mode==8:
            for name,value in zip(NAMES[4:],(0x83100,0x84100,0x85100)):put(m,slot_at(name,c),value)
        elif c.mode==9:put(m,HEADER,1,2);put(m,GATES+2,0,2)
    if c.mode==10 and arg==0x90000+c.slot*0x10000:put(m,HEADER,0,2)
    if c.mode==11 and arg==0x90000+c.slot*0x10000:put(m,row_at(c)+4,0x9f000)
def observation(m,c):
    return tuple(read(m,slot_at(n,c)) for n in NAMES)+(read(m,SYMS['D_800C3D50']),)+tuple(read(m,row_at(c)+i*4) for i in range(4))+(read(m,HEADER,2),)
def reference(initial,c,home=None):
    m=dict(initial);calls=[];seen=[];home=STACK+c.phase if home is None else home
    def call(arg):
        calls.append((FREE,(arg,)));seen.append(observation(m,c));effect(m,c,arg,len(calls),home)
    root=slot_at('D_800C3668',c)
    if read(m,root):
        header=read(m,read(m,root));count=read(m,header,2);i=0
        while i<count:
            assert i<32
            if read(m,read(m,slot_at('D_800C35C8',c))+i*2,2):
                call(read(m,read(m,slot_at('D_800C3A50',c))+i*64+4))
                call(read(m,read(m,slot_at('D_800C3A50',c))+i*64+0x38))
                count=read(m,header,2)
            i+=1
        call(read(m,slot_at('D_800C3A50',c)));put(m,slot_at('D_800C3A50',c),0)
        call(read(m,slot_at('D_800C3958',c)));put(m,slot_at('D_800C3958',c),0)
        # Only the inline row reuses the incoming argument home after services.
        row=row_at(c,S(read(m,home)) if c.mode==7 else c.slot);i=0
        while i<read(m,header,2):
            assert i<30
            call(read(m,row+i*4));put(m,row+i*4,0);i+=1
        for name in NAMES[3:]:call(read(m,slot_at(name,c)))
        for name in NAMES[3:]:put(m,slot_at(name,c),0)
        call(read(m,SYMS['D_800C3D50']));put(m,SYMS['D_800C3D50'],0)
        call(read(m,root));put(m,root,0)
    return m,calls,seen
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None,free=FREE):
        self.c=c;self.free=free;self.observations=[]
        super().__init__(words,fixture(c) if memory is None else memory,c,entry=entry,s=SYMS,connected=connected,arguments=(U(c.slot),) if arguments is None else arguments)
        self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:]
    def get(self,a,n):
        if hasattr(self,'memory') and any(a+i not in self.memory for i in range(n)):raise Unmapped(('read',hex(a),n))
        return super().get(a,n)
    def put(self,a,v,n):
        if hasattr(self,'memory') and any(a+i not in self.memory for i in range(n)):raise Unmapped(('write',hex(a),n))
        return super().put(a,v,n)
    def record_call(self,target):
        assert target==self.free,('Unexpected cleanup service',hex(target))
        args=tuple(map(U,self.arguments(1)));self.calls.append((FREE,args));self.events.append(('CALL',FREE,args));self.observations.append(observation(self.memory,self.c))
    def hook(self,target):
        effect(self.memory,self.c,self.calls[-1][1][0],len(self.calls),self.target_home)
        for i in range(4):self.put(self.r[29]+i*4,0xa5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa6000000+reg
        self.f[:20]=[0xa7000000+i for i in range(20)];self.hi,self.lo=0x87654321,0x12345678
def streams():
    return [bound_blob(*p.payload(p.O/name,p.FN),SYMS) for name in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def state(m):return (m.memory,m.r,m.f,m.trace,m.calls,m.observations,m.hi,m.lo,m.current_pc,m.delay_of,getattr(m,'dispatched_word',None),m.all_accesses)
def verify(words,c,entry=ENTRY,free=FREE):
    m=Machine(words,c,entry=entry,free=free).run();expected,calls,seen=reference(m.initial,c)
    if m.calls!=calls:raise Mismatch(('free call order',c,m.calls,calls))
    if public(m.memory)!=public(expected):raise Mismatch(('public memory',c,[hex(a) for a in public(expected) if m.memory.get(a)!=expected[a]][:16]))
    if m.observations!=seen:raise Mismatch(('pointer publication at free',c,m.observations,seen))
    assert m.r[16:24]==m.initial_regs[16:24] and m.r[28:]==m.initial_regs[28:] and m.f[20:]==m.initial_fprs[20:]
    return m
def main():
    programs=streams();assert all(words==programs[0] for words in programs)
    assert struct.pack('>127I',*programs[0])==(p.O/'original-target.bin').read_bytes()
    corpus=list(cases());seen=set();calls=0
    for i,c in enumerate(corpus):
        runs=[verify(words,c) for words in programs];assert all(state(m)==state(runs[0]) for m in runs[1:]);seen.update(runs[0].visits);calls+=len(runs[0].calls)
        if (i+1)%256==0:print(json.dumps(dict(guest_cases_completed=i+1)),flush=True)
    prefixes=0
    for c in (Case(count=0),Case(count=3,pattern=2,mode=2),Case(count=1,mode=4),Case(count=3,mode=7)):
        complete=verify(programs[0],c)
        for cut in range(complete.all_accesses+1):
            runs=[]
            for words in programs:
                m=Machine(words,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                runs.append(m)
            assert all(state(m)==state(runs[0]) for m in runs[1:]);prefixes+=1
    controls=[]
    specs=[('null_root_gate',19,lambda w:w^(1<<26),Case(root=0)),('gate_nonzero',34,lambda w:w^(1<<26),Case(pattern=2)),('scratch_field',45,lambda w:(w&~65535)|4,Case()),('row_stride',73,lambda w:w^(1<<6),Case(slot=1)),('late_table_clear',104,lambda w:0,Case()),('root_clear',115,lambda w:0,Case())]
    for label,index,change,c in specs:
        words=programs[0][:];words[index]=change(words[index]);assert words!=programs[0]
        try:verify(words,c)
        except AssertionError:controls.append(dict(label=label,index=index))
        else:raise AssertionError(('Ineffective semantic control',label))
    indexes={(at-ENTRY)//4 for at in seen if ENTRY<=at<ENTRY+508};assert indexes==set(range(127)),sorted(set(range(127))-indexes)
    report=dict(function=p.FN,cases=len(corpus),executions=4*len(corpus),literal_streams=4,all127_words_visited=True,all_literal_states_and_access_order_equal=True,free_call_occurrences=calls,one_word_service_signature=True,callee_clobber_and_home_writes=True,all_public_bytes_and_pointer_publication_snapshots_match=True,zero_root_and_zero_count_and30row_bounds_checked=True,live_count_descriptor_gate_shared_root_and_future_row_mutations=True,incoming_home_redirection_guest_only=True,initial_65535_count_terminated_by_service=True,literal_fault_prefix_quadruples=prefixes,semantic_controls=controls,real_heap_deallocation_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'guest-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
