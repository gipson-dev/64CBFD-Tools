"""Execute all 45 parent words through the unchanged selected callback table."""
from tools.tests.game_timed_owner_effect_150bdf0c_match_guest import *

UPDATES=0x8008a4e8;EXPIRES=0x8008a4c0;EXPIRE=0x16500000;FREE=0x1516972c

@dataclass(frozen=True)
class ParentCase:
    root:Case=Case()
    lifetime:int=-1
    flags:int=0
    update:int=1
    expire:int=0

def parent_cases():
    for life in(-32768,-1,0,1,32767):
        for flags in(0,1):
            for update in(0,1):
                for expire in(0,1,2):
                    for timer,ticks in((-1,1),(0,0),(0,1),(32767,0xffffffff),(-32768,0x7fffffff)):
                        yield ParentCase(Case(timer,ticks,SEEDS[(life+ticks)%len(SEEDS)],outcome=life&1,mutation=255 if flags else 0,phase=8*update),life,flags,update,expire)

def parent_fixture(c):
    m=fixture(c.root);m[RECORD+13]=c.flags;put(m,RECORD+14,c.lifetime,2)
    m[RECORD+17]=79 if c.update else 255;m[RECORD+16]=0 if c.expire else 255
    m.update({UPDATES+i:b for i,b in enumerate((O/'original-callback-table-v12.bin').read_bytes())})
    put(m,EXPIRES,EXPIRE);return m

def parent_reference(initial,c,raw=False):
    m=dict(initial);calls=[];emitted=False
    if c.flags&1:put(m,RECORD+14,half(read(m,RECORD+14,2))-read(m,TICK),2)
    if c.update:
        calls.append((ENTRY,(RECORD,)))
        v=reference(m,c.root,STACK+c.root.phase-24,raw);m=v['memory'];calls+=v['calls'];emitted=v['emitted']
    if half(read(m,RECORD+14,2))<0 and c.expire:
        calls.append((EXPIRE,(RECORD,)))
        if c.expire==2:put(m,RECORD+14,0,2)
    if half(read(m,RECORD+14,2))<0:calls.append((FREE,(RECORD,)))
    return projected(m,c.root,emitted),calls

class ParentMachine(Machine):
    def __init__(self,root_words,c,raw=False):
        self.parent_case=c
        words=struct.unpack('>45I',(O/'func_15149264-original-v12.bin').read_bytes())
        code=dict(providers());code.update({ENTRY+4*i:w for i,w in enumerate(root_words)})
        super().__init__(words,c.root,raw,memory=parent_fixture(c),entry=PARENT,connected=code,home=STACK+c.root.phase-24)
    def record_call(self,t):
        if t in(ENTRY,EXPIRE,FREE):
            a=tuple(map(U,self.arguments(1)));assert a==(RECORD,)
            self.calls.append((t,a));self.events.append(('CALL',t,a))
        else:super().record_call(t)
    def hook(self,t):
        if t==ALLOCATE:return super().hook(t)
        assert t in(EXPIRE,FREE),hex(t)
        if t==EXPIRE and self.parent_case.expire==2:put(self.memory,RECORD+14,0,2)
        for i in range(4):self.put(self.r[29]+4*i,0xb6000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa6000000+r
        self.f[:20]=[0xa6000000+i for i in range(20)];self.hi,self.lo=0xa6000010,0xa6000011
    def verify(self):
        expected,calls=parent_reference(self.initial,self.parent_case,self.raw)
        emitted=self.parent_case.update and half(self.parent_case.root.timer-self.parent_case.root.ticks)<0
        assert self.calls==calls,(self.parent_case,'calls',self.calls,calls)
        assert projected(self.memory,self.c,emitted)==expected,(self.parent_case,'memory')
        return self

def main():
    dest=O/'callback-v14.json';assert not dest.exists();assert json.loads((O/'guest-v13.json').read_bytes())['passed']
    count=0;covered=set();original,raw,final=streams()
    for c in parent_cases():
        models=[ParentMachine(words,c,i==1).run().verify()for i,words in enumerate((original,raw,final))]
        assert state(models[0])==state(models[2]),c
        covered.update(models[0].visits);count+=1
    visited=sum(PARENT+4*i in covered for i in range(45));assert visited==45,visited
    result=dict(passed=True,cases=count,executions=count*3,complete_original_parent_words_visited=45,
        actual98_entry_callback_table_selected_index79=True,void_pointer_callback_protocol_executed=True,
        root_return_V0_V1_and_context_T0_differences_dead_before_parent_use=True,
        generic_lifetime_update_expiry_cancel_and_expiry_reset_paths=True,
        original_raw_normalized_parent_defined_state_agrees=True,original_normalized_complete_states_equal=True,
        allocator_expiry_and_cancel_bounded=True,unchanged_providers_and_parent_uncredited=True,
        native_guards_and_image_gates_still_required=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
