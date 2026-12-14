"""Independent bounded command interpreter and complete original/raw execution."""
from tools.experiments.game_display_list_interpreter_15040a78_match import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
import itertools
ENTRY=0x15040A78;ROOT=0x80010000;CHILD=0x80020000;SEGMENTS=0x800C6860;CALLBACKS=0x800844B0;JUMP=0x80098A94;CALL=0x15500000;MARK=0x80030000
u32=lambda x:x&0xFFFFFFFF
@dataclass(frozen=True)
class Case:
    commands:tuple=((ROOT,0,0),(ROOT+8,0xDA000000,0))
    start:int=ROOT
    first:int=ROOT
    last:int=ROOT+8
    mode:int=0
    phase:int=0
def fixture(c,table):
    m={STACK+i:(i*17+0xA5)&255 for i in range(-2048,512)}
    for base,size in((ROOT-32,512),(CHILD-32,0x2100),(SEGMENTS-16,96),(CALLBACKS,1024),(JUMP,32),(MARK,32)):m.update({base+i:0xA5 for i in range(size)})
    for p,w0,w1 in c.commands:put(m,p,w0);put(m,p+4,w1)
    for i in range(16):put(m,SEGMENTS+4*i,0x12340000+i)
    for i in range(256):put(m,CALLBACKS+4*i,CALL+4*i)
    for i,target in enumerate(table):put(m,JUMP+4*i,target)
    return m
def public(m):return{a:b for a,b in m.items()if not STACK-2048<=a<STACK+512}
def cross_public(m):return{a:b for a,b in public(m).items()if not JUMP<=a<JUMP+24}
def snapshot(m,p):return(read(m,p),read(m,p+4),*(read(m,SEGMENTS+4*i)for i in range(16)))
def effect(m,c,p,opcode,n):
    put(m,MARK,read(m,MARK)^u32((opcode<<24)|n))
    if c.mode&1:
        if opcode==0xDB:put(m,p,0xDA060004);put(m,p+4,0x20000)
        if opcode==1:put(m,p,0xDA000000|(7<<12))
    if c.mode&2 and opcode==0xDE:put(m,SEGMENTS+4,0x00020000)
def reference(initial,c):
    m=dict(initial);calls=[];snapshots=[];pc=c.start;stack=[];active=False;iterations=0
    for i in range(16):put(m,SEGMENTS+4*i,0xFFFFFFFF)
    put(m,SEGMENTS,0)
    if u32(c.last)<u32(pc):return m,calls,snapshots,iterations,0
    deepest=0
    while True:
        iterations+=1;assert iterations<3000,('reference traversal budget',c,hex(pc))
        if pc==c.first:active=True
        opcode=read(m,pc)>>24
        if active:
            t=read(m,CALLBACKS+4*opcode);calls.append((t,(pc,)));snapshots.append(snapshot(m,pc));effect(m,c,pc,opcode,len(calls))
        if pc==c.last:active=False
        if opcode==0xDF:
            assert stack,('Root END and stack underflow are outside native/C contract',c)
            pc=stack.pop()
        elif opcode==0xDE:
            assert len(stack)<20;stack.append(u32(pc+8));deepest=max(deepest,len(stack));address=read(m,pc+4);pc=u32(pc+8);segment=address>>24&15;base=read(m,SEGMENTS+4*segment)
            if base==0xFFFFFFFF:stack.pop()
            else:pc=u32(((address&0xFFFFFF)+base)|0x80000000)
        elif opcode==0xDB:
            word=read(m,pc);value=read(m,pc+4)
            if word>>16&255==6:
                offset=word&65535;assert offset<64;put(m,SEGMENTS+(offset>>2)*4,value)
            pc=u32(pc+8)
        else:pc=u32(pc+8)
        if not(u32(pc)<=u32(c.last)or stack):break
    return m,calls,snapshots,iterations,deepest
class Machine(FactoryOracle):
    def __init__(self,words,c,table):
        self.c=c;FactoryOracle.__init__(self,words,fixture(c,table),c,entry=ENTRY,arguments=(c.start,c.first,c.last));self.initial=dict(self.memory);self.snapshots=[];self.before_f=self.f[:]
    def record_call(self,t):
        assert CALL<=t<CALL+1024 and(t-CALL)%4==0,hex(t)
        a=tuple(self.arguments(1));self.calls.append((t,a));self.events.append(('CALL',t,a));self.snapshots.append(snapshot(self.memory,a[0]))
    def hook(self,t):
        p=self.calls[-1][1][0];opcode=(t-CALL)//4;effect(self.memory,self.c,p,opcode,len(self.calls))
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011
def programs(label='candidate-v10-field-widths'):
    raw=O/(label+'-owner.o');words=tuple(bound_blob(*payload(raw,FN),dict(SYMBOLS,**{'.rodata':JUMP})))
    pools=normalized_pools(raw);data,bindings=pools['.rodata'];assert len(data)==32 and len(bindings)==6 and all(owner==FN for _,owner,_ in bindings)
    assert [at for at,_,_ in bindings]==list(range(0,24,4));table=tuple(ENTRY+off for _,_,off in bindings)
    truth=struct.unpack('>148I',(O/'original-target.bin').read_bytes());original_table=struct.unpack('>6I',(O/'original-switch-table-v8.bin').read_bytes())
    return(words,table),(truth,original_table)
def check(program,c):
    m=Machine(*program[:1],c,program[1]).run();expected,calls,observations,steps,deepest=reference(m.initial,c)
    assert m.calls==calls,(c,'calls',m.calls,calls)
    assert m.snapshots==observations,(c,'snapshots',m.snapshots,observations)
    assert public(m.memory)==public(expected),(c,'memory',[(hex(a),v,expected.get(a))for a,v in public(m.memory).items()if expected.get(a)!=v][:8])
    assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
    return m,deepest
def cases():
    for opcode,mode,phase in itertools.product(range(256),(0,1),(0,8)):
        if opcode==0xDF:
            commands=((ROOT,0xDE000000,0x20000),(ROOT+8,0xDA000000,0),(CHILD,0xDF000000,0))
        else:
            w0=opcode<<24|(6<<16 if opcode==0xDB else 0)|(7<<12 if opcode==1 else 0)
            commands=((ROOT,w0,0x01000000 if opcode==0xDE else 0),(ROOT+8,0xDA000000,0))
        yield Case(commands=commands,mode=mode,phase=phase)
    for count in(0,1,2,3,4,5,7,8,15,16,31,255):
        yield Case(commands=((ROOT,0x01000000|(count<<12),0),(ROOT+8,0,0)))
    for slot,offset,mode in itertools.product(range(16),(0,1,2,3),(0,1)):
        yield Case(commands=((ROOT,0xDB060000+4*slot+offset,0x12345678),(ROOT+8,0,0)),mode=mode)
    for depth in range(1,21):
        commands=[(ROOT,0xDE000000,0x20000),(ROOT+8,0,0)]
        for i in range(depth):
            p=CHILD+0x100*i
            if i+1<depth:commands.extend(((p,0xDE000000,0x20100+0x100*i),(p+8,0xDF000000,0)))
            else:commands.append((p,0xDF000000,0))
        yield Case(commands=tuple(commands))
    for first,last in((ROOT+8,ROOT+8),(ROOT+24,ROOT+8),(ROOT-8,ROOT+8),(ROOT,ROOT-8)):
        yield Case(first=first,last=last)
def main():
    dest=O/'model-v11.json';assert not dest.exists();raw,truth=programs();count=0;visits=set();maxdepth=0
    for c in cases():
        a,da=check(raw,c);b,db=check(truth,c);assert(cross_public(a.memory),a.calls,a.snapshots)==(cross_public(b.memory),b.calls,b.snapshots),(c,'raw/original output');maxdepth=max(maxdepth,da,db);visits.update(b.visits);count+=1
    missed=[i for i in range(148)if ENTRY+4*i not in visits]
    row=dict(passed=True,cases=count,runs=count*2,independent_reference=True,raw_original_public_memory_calls_and_snapshots_equal=True,distinct24_byte_private_switch_inputs_each_checked_unchanged_against_own_reference=True,callee_saved_state_restored=True,maximum_nested_depth=maxdepth,all20_return_slots_exercised=True,reachable_words=148-len(missed),unexecuted_indices=missed,root_END_underflow_and_depth_overflow_excluded_from_defined_C_domain=True,handler_table_private_distinct_entries_test_index_selection=True,actual_original_callback_table_pinned_separately=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
