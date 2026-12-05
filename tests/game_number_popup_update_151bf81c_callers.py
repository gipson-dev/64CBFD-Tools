"""Full original 45-word dispatcher, actual void table slot and lifetime reload."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.tests import game_number_popup_update_151bf81c_execution as e
from tools.experiments import game_number_popup_update_151bf81c_match as p
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
ENTRY=0x15149264;TABLE=0x8008a4e8;DESTROY=0x8008a4c0;TICKS=0x800be9e4;RELEASE=0x1516972c
signed16=lambda x:((x&65535)^32768)-32768
@dataclass(frozen=True)
class Parent:
    flags:int=0;lifetime:int=300;ticks:int=0;callback:int=96;destructor:int=-1;rearm:int=0
def fixture(c,parent):
    m=e.fixture(c)
    for base,n in((TABLE,98*4),(DESTROY,10*4),(TICKS,4)):m.update({base+i:(i*13+91)&255 for i in range(n)})
    before=(p.B/'conker/build/conker.us.elf').read_bytes()
    for at,n in((TABLE,98*4),(DESTROY,10*4)):
        offset=elf_slot_offset(before,at,n)
        for j,v in enumerate(before[offset:offset+n]):m[at+j]=v
    assert e.read(m,TABLE+96*4)==e.ENTRY
    e.put(m,TICKS,e.U(parent.ticks));e.put(m,e.OWNER+14,parent.lifetime,2);m[e.OWNER+13]=parent.flags;m[e.OWNER+17]=parent.callback&255;m[e.OWNER+16]=parent.destructor&255
    return m
def reference(initial,c,parent):
    m=dict(initial);calls=[];obs=[];csr=c.fcsr
    if m[e.OWNER+13]&1:e.put(m,e.OWNER+14,signed16(e.read(m,e.OWNER+14,2)-e.read(m,TICKS)),2)
    if m[e.OWNER+17]!=255:
        assert m[e.OWNER+17]==96;calls.append((e.ENTRY,(e.OWNER,)));obs.append(csr)
        want=e.reference(m,c,home=e.STACK+c.phase-24,call_offset=1);m.update(want['public']);calls.extend(want['calls']);obs.extend(want['observations']);csr=want['fcsr']
    if signed16(e.read(m,e.OWNER+14,2))<0 and m[e.OWNER+16]!=255:
        t=e.read(m,DESTROY+4*m[e.OWNER+16]);calls.append((t,(e.OWNER,)));obs.append(csr);e.put(m,e.MARK,e.read(m,e.MARK)^t)
        if parent.rearm:e.put(m,e.OWNER+14,32767,2)
    if signed16(e.read(m,e.OWNER+14,2))<0:
        calls.append((RELEASE,(e.OWNER,)));obs.append(csr);e.put(m,e.MARK,e.read(m,e.MARK)^RELEASE)
    return dict(public=e.public(m,c),calls=calls,observations=obs,fcsr=csr)
class Oracle(e.Oracle):
    def __init__(self,body,leaf,c,parent,memory):
        self.parent=parent;self.destructors={e.read(memory,DESTROY+4*i)for i in range(10)}
        super().__init__(body,c,memory,entry=ENTRY,connected=dict(zip(range(e.ENTRY,e.ENTRY+784,4),leaf)),arguments=(e.OWNER,))
    def record_call(self,t):
        if t==e.ENTRY or t==RELEASE or t in self.destructors:
            a=(self.r[4],);self.calls.append((t,a));self.call_observations.append(self.fcsr);self.events.append(('CALL',t,a))
        else:super().record_call(t)
    def hook(self,t):
        if t!=RELEASE and t not in self.destructors:return super().hook(t)
        e.put(self.memory,e.MARK,e.read(self.memory,e.MARK)^t)
        if t in self.destructors and self.parent.rearm:e.put(self.memory,e.OWNER+14,32767,2)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.r[2]=0xdeadbeef;self.f[:20]=[0x3f000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
def literal(m):return(m.r,m.f,m.fcsr,m.condition,m.hi,m.lo,m.memory,m.calls,m.call_observations,m.fp,m.trace)
def main():
    e.prepare();body=e.helper('caller',45);programs=e.streams();count=0;seen=set();freed=set();rearmed=False
    for lifetime,ticks,flags,callback,destructor,rearm in itertools.product((300,0,-1,0x8000,0x7fff),(0,1,0x80000000,0xffffffff),(0,1),(-1,96),(-1,0,9),(0,1)):
        parent=Parent(flags,lifetime,ticks,callback,destructor,rearm)
        c=e.Case(height=(e.bits(-1.),e.bits(0.),e.bits(30.),e.bits(110.))[count%4],started=(count//2)&1,busy=(count//3)&1,mask=count%8,view=count&255,effects=(0,15)[(count//5)&1],pattern=count%len(e.FLOATS),fcsr=count%4,phase=8*(count&1),connected=bool((count//7)&1),prior=(0,1,255)[count%3])
        initial=fixture(c,parent);want=reference(initial,c,parent);machines=[]
        for leaf in programs:
            m=Oracle(body,leaf,c,parent,initial).run();machines.append(m)
            assert e.public(m.memory,c)==want['public']and m.calls==want['calls']and m.call_observations==want['observations']and m.fcsr==want['fcsr'],(parent,c,'caller')
            assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:];seen|={v for v in m.visits if ENTRY<=v<ENTRY+180}
        assert literal(machines[0])==literal(machines[1])==literal(machines[2]);freed.add(any(t==RELEASE for t,a in want['calls']));rearmed|=bool(rearm and any(t in machines[0].destructors for t,a in want['calls'])and not any(t==RELEASE for t,a in want['calls']));count+=1
    assert freed=={False,True}and rearmed and len(seen)==45
    table_source=p.B/'conker/include/variables.h';assert 'extern void (*D_8008A4E8[])(struct260*);'in table_source.read_text()
    report=dict(cases=count,executions=3*count,parent_words=45,parent_frame=24,parent_words_reached=len(seen),actual_void_callback_table_slot=96,callback_table_entry='0x8008A668',table_signature='void (*)(struct260 *)',signed_lifetime_tick_wrap_callback_bypass_expiration_destructor_rearm_and_release=True,complete_leaf_connected_and_three_literal_states_equal=True,opaque_destructors_and_release_not_reconstructed=True,constructor_reuses_unchanged_N229_qualification=True,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
