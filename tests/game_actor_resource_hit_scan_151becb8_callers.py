"""Full original 84-word resource dispatcher with its live table-selected leaf."""
from dataclasses import dataclass
import itertools,json,struct
from tools.tests import game_actor_resource_hit_scan_151becb8_execution as e
from tools.experiments import game_actor_resource_hit_scan_151becb8_match as p
from tools.tests import game_resource_callback_151572d0_oracle as g
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

@dataclass(frozen=True)
class Parent:
    flags:int=0
    timer:int=1
    delta:int=0
    second:int=-1
    ret_second:int=1
    mutation:int=0

def fixture(c,parent):
    m=e.fixture(c)
    for base,n in ((g.LINK-16,64),(g.DELTA,4),(g.FIRST,16),(g.SECOND,8)):
        m.update({base+i:(i*13+90)&255 for i in range(n)})
    for i,target in enumerate(g.FIRST_FNS):e.put(m,g.FIRST+4*i,target)
    for i,target in enumerate(g.SECOND_FNS):e.put(m,g.SECOND+4*i,target)
    m[e.OWNER+0x10]=parent.flags;m[e.OWNER+0x11]=1;m[e.OWNER+0x12]=parent.second&255
    e.put(m,e.OWNER+0x16,parent.timer,2);m[e.OWNER+0x43]=130
    e.put(m,e.OWNER+0x64,100,2);e.put(m,e.OWNER+0x66,3,2);e.put(m,e.OWNER+0x68,g.LINK)
    e.put(m,g.DELTA,parent.delta)
    return m

def reference(initial,c,parent,frame):
    m=dict(initial);calls=[];observations=[];csr=c.fcsr;expired=False
    if m[e.OWNER+0x10]&1:
        timer=g.s16(e.read(m,e.OWNER+0x16,2)-e.read(m,g.DELTA));e.put(m,e.OWNER+0x16,timer,2);expired=timer<0
    def outer(target,arg):
        calls.append((target,(arg,)))
        # The connected leaf supplies its own effects; only opaque outer stubs
        # receive the older dispatcher's mutation contract.
        if target!=e.ENTRY:g.effect(m,target,parent)
    if not expired:
        outer(e.ENTRY,e.OWNER)
        want=e.reference(m,c,e.STACK+c.phase-frame);m.update(want['public']);calls.extend(want['calls']);observations.extend(want['observations']);csr=want['fcsr'];expired=not want['result']
        second=(m[e.OWNER+0x12]^128)-128
        if second!=-1:
            outer(g.SECOND_FNS[second],e.OWNER)
            if not parent.ret_second:expired=True
    if not expired:outer(g.UPDATE,e.read(m,e.OWNER+0x68))
    if not expired and m[e.OWNER+0x10]&0x20:
        remaining=g.s16(e.read(m,e.OWNER+0x16,2));limit=g.s16(e.read(m,e.OWNER+0x64,2))
        if remaining<limit:
            alpha=remaining*g.s16(e.read(m,e.OWNER+0x66,2))
            if alpha<m[e.OWNER+0x43]:m[e.OWNER+0x43]=alpha&255
    if expired:outer(g.RELEASE,e.OWNER)
    return dict(public=e.public(m,c),calls=calls,observations=observations,fcsr=csr,expired=expired)

class Oracle(e.Oracle):
    def __init__(self,parentwords,leaf,c,parent,memory):
        self.parent_case=parent
        code=dict(zip(range(e.ENTRY,e.ENTRY+476,4),leaf))
        super().__init__(parentwords,c,memory=memory,entry=g.ENTRY,connected=code,arguments=(e.OWNER,))
    def record_call(self,target):
        if target in (e.ENTRY,*g.SECOND_FNS,g.UPDATE,g.RELEASE):
            self.calls.append((target,(self.r[4],)));self.events.append(('CALL',target,(self.r[4],)))
        else:super().record_call(target)
    def hook(self,target):
        if target not in (*g.SECOND_FNS,g.UPDATE,g.RELEASE):return super().hook(target)
        g.effect(self.memory,target,self.parent_case)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.r[2]=self.parent_case.ret_second if target in g.SECOND_FNS else 0
        self.f[:20]=[0x3f000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011

def literal_state(m):return(m.r,m.f,m.fcsr,m.condition,m.hi,m.lo,m.calls,m.call_observations,m.fp)

def main():
    e.prepare();parentwords=e.helper('caller',84);frame=(-parentwords[0])&65535;assert frame in(32,40,48)
    before=(p.B/'conker/build/conker.us.elf').read_bytes()
    for table,targets in ((g.FIRST,g.FIRST_FNS),(g.SECOND,g.SECOND_FNS)):
        assert struct.unpack_from('>'+str(len(targets))+'I',before,elf_slot_offset(before,table,4*len(targets)))==targets
    count=0;visited=set();expired_results=set();leaf_results=set()
    # The first callback is always actual table slot 1; timer expiry covers its bypass.
    for active,pattern,rm,effects,flags,timerdelta,second,answer,mutation in itertools.product((0,1,2,3),(0,1),range(4),(0,15),(0,1,0x20,0x21),((1,0),(0,1)),(-1,0,1),(0,1),(0,1)):
        # Pair some independent parent axes rather than expanding redundant paths.
        if (flags+second+answer+mutation+rm+active+pattern)%4:continue
        c=e.Case(connected=True,active=active,pattern=pattern,fcsr=rm,effects=effects,mode=2,phase=8*(count&1),preserve_v1=True)
        parent=Parent(flags,*timerdelta,second,answer,mutation);initial=fixture(c,parent);want=reference(initial,c,parent,frame);machines=[]
        for leaf in e.streams():
            m=Oracle(parentwords,leaf,c,parent,initial).run();machines.append(m)
            assert e.public(m.memory,c)==want['public'] and m.calls==want['calls'] and m.call_observations==want['observations'] and m.fcsr==want['fcsr'],(c,parent,'caller state')
            assert all(m.r[i]==m.initial_gpr[i] for i in (*range(16,24),26,27,28,29,30,31)) and m.f[20:]==m.initial_fpr[20:]
            visited|=m.visits
        a,b,n=machines
        assert a.memory==b.memory==n.memory and e.ABI_state(a)==e.ABI_state(b)==e.ABI_state(n)
        assert literal_state(a)==literal_state(n) and a.trace==n.trace
        expired_results.add(want['expired'])
        if (e.ENTRY,(e.OWNER,)) in want['calls']:leaf_results.add(g.RELEASE in [t for t,args in want['calls']])
        count+=1
    assert expired_results=={False,True} and leaf_results=={False,True}
    report=dict(cases=count,executions=3*count,parent_words=84,parent_frame=frame,parent_words_reached=sum(g.ENTRY<=v<g.ENTRY+336 for v in visited),actual_first_callback_table_slot=1,table_type='s32 (*)(u8 *)',timer_bypass_hit_expiry_no_hit_update_secondary_callback_and_fade=True,three_leaf_streams_public_RAM_ordered_calls_FP_and_C_ABI_equal=True,original_normalized_full_literal_states_and_traces_equal=True,other_first_table_callbacks_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)

if __name__=='__main__':main()
