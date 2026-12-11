"""Execute the complete actual dispatcher with the new callback connected."""
from tools.tests.game_attachment_ring_update_1519d240_match_guest import *
PARENT=0x15147740;DESTROY=0x1516972c;OTHER=0x15300000;MARK=0x70000
TABLES=((0x8008a200,15),(0x8008a23c,18),(0x8008a284,8))
@dataclass(frozen=True)
class ParentCase(Case):
    header_flags:int=0
    lifetime:int=3
    first:int=3
    second:int=0
    action:int=-1
    other_result:int=1
def parent_fixture(c):
    m=fixture(c);put(m,EFFECT+28,c.lifetime,2);put(m,EFFECT+30,c.header_flags,2)
    for at,value in((36,c.action),(47,c.first),(48,c.second)):m[EFFECT+at]=value&255
    for base,n in TABLES:
        for i in range(n):put(m,base+4*i,OTHER)
    put(m,0x8008a200+12,ENTRY);put(m,MARK,0)
    return m
def parent_reference(initial,c):
    m=dict(initial);calls=[];expired=False
    if read(m,EFFECT+30,2)&1:
        put(m,EFFECT+28,read(m,EFFECT+28,2)-read(m,TICKS),2)
        expired=signed16(read(m,EFFECT+28,2))<0
    def destroy():
        calls.append((DESTROY,(EFFECT,)));put(m,MARK,read(m,MARK)+1)
    first=m[EFFECT+47]
    if first>=15:destroy();return m,calls
    if first and not expired:
        if first==3:
            calls.append((ENTRY,(EFFECT,)));m,answer,_=reference(m,c)
        else:calls.append((OTHER,(EFFECT,)));answer=c.other_result
        if not answer:expired=True
    second=m[EFFECT+48]
    if second>=18:destroy();return m,calls
    if second and not expired:
        calls.append((OTHER,(EFFECT,)))
        if not c.other_result:expired=True
    if read(m,EFFECT+30,2)&16:
        action=signed8(m[EFFECT+36])
        if action< -1 or action>=8:destroy();return m,calls
        if action!=-1 and not expired:
            calls.append((OTHER,(EFFECT,)))
            if not c.other_result:expired=True
    if expired:destroy()
    return m,calls
class ParentMachine(Machine):
    def __init__(self,root,c):
        parent=struct.unpack('>100I',(O/'inventory-v12/func_15147740.bin').read_bytes())
        linked=dict(zip(range(ENTRY,ENTRY+532,4),root));super().__init__(parent,c,parent_fixture(c),PARENT,linked)
    def record_call(self,target):
        assert target in(ENTRY,OTHER,DESTROY),hex(target)
        args=tuple(self.arguments(1));self.calls.append((target,args));self.events.append(('CALL',target,args))
    def hook(self,target):
        assert target in(OTHER,DESTROY)
        if target==DESTROY:put(self.memory,MARK,read(self.memory,MARK)+1)
        value=self.case.other_result if target==OTHER else 0xdeadbeef
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
def parent_cases():
    for count,flags,first,second,header_flags,lifetime,other in itertools.product((0,1,2),(2,3),(0,1,3,15),(0,1,18),(0,1,16),(-1,3),(0,1)):
        yield ParentCase(capacity=3,front=0,tail=count,count=count,flags=flags,first=first,second=second,header_flags=header_flags,lifetime=lifetime,other_result=other)
    for action,other,phase in itertools.product((-2,-1,0,7,8),(0,1),(0,8)):
        yield ParentCase(capacity=3,front=0,tail=2,count=2,header_flags=16,action=action,other_result=other,phase=phase)

def static_reachable(words,start):
    code=dict(zip(range(start,start+len(words)*4,4),words));todo=[start];queued=set();reached=set()
    while todo:
        pc=todo.pop()
        if pc in queued or pc not in code:continue
        queued.add(pc);reached.add(pc);word=code[pc];op=word>>26;rs=word>>21&31;rt=word>>16&31
        if op in(1,4,5,6,7,20,21,22,23):
            target=pc+4+signed16(word)*4;always=(op in(4,20)and rs==rt)or(op in(6,22)and rs==0)or(op==1 and rs==0 and rt&1)
            never=(op in(5,21)and rs==rt)or(op in(7,23)and rs==0)or(op==1 and rs==0 and not rt&1)
            if not never:todo.append(target);reached.add(pc+4)
            if not always:todo.append(pc+8)
            if op not in(20,21,22,23)and not(op==1 and rt&2):reached.add(pc+4)
        elif op==2:
            reached.add(pc+4);todo.append(((pc+4)&0xf0000000)|((word&0x3ffffff)<<2))
        elif op==3 or(op==0 and word&63==9):
            reached.add(pc+4);todo.append(pc+8) # Ordinary callback/helper return ABI.
        elif op==0 and word&63==8:
            reached.add(pc+4) # Return through RA.
        else:todo.append(pc+4)
    return reached&code.keys()

def main():
    dest=O/'caller-v19.json';assert not dest.exists()and json.loads((O/'guest-v15.json').read_bytes())['passed']
    original=struct.unpack('>133I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v9-owner.o',FN),SYMBOLS));padded=tuple(bound_blob(*payload(O/'selected-v11-generic.o',FN),SYMBOLS));count=0;visited=set();root_calls=0;destroy_calls=0
    for c in parent_cases():
        expected,calls=parent_reference(parent_fixture(c),c);ms=[ParentMachine(ws,c).run()for ws in(original,raw,padded)]
        for m in ms:
            actual={p:b for p,b in m.memory.items()if not STACK-256<=p<STACK+256};gold={p:b for p,b in expected.items()if not STACK-256<=p<STACK+256}
            assert actual==gold and m.calls==calls,(c,'Actual dispatcher result differs')
        assert full(ms[0])==full(ms[2])and projection(ms[0])==projection(ms[1]),c
        visited.update(ms[0].visits);root_calls+=sum(t==ENTRY for t,_ in calls);destroy_calls+=sum(t==DESTROY for t,_ in calls);count+=1
    parent=struct.unpack('>100I',(O/'inventory-v12/func_15147740.bin').read_bytes());reachable=static_reachable(parent,PARENT)
    assert set(range(PARENT,PARENT+400,4))-reachable=={0x15147870}
    assert set(range(ENTRY,ENTRY+532,4))-static_reachable(original,ENTRY)=={0x1519d278}
    reached=visited&set(range(PARENT,PARENT+400,4));assert reached==reachable and len(reached)==99
    result=dict(passed=True,actual_dispatcher_words=100,dispatcher_words_visited=len(reached),all_statically_reachable_dispatcher_words_visited=True,unreachable_original_dispatcher_word="0x15147870",cases=count,executions=count*3,actual_new_callback_invocations=root_calls,destructor_observations=destroy_calls,original_and_padded_full_states_identical=True,raw_ABI_memory_and_complete_access_projection_identical=True,return_zero_expiry_and_all_three_registry_paths_qualified=True,other_callbacks_and_destructor_typed_observer_boundaries=True,no_actual_destructor_C_execution_claim=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
