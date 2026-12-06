"""Complete original record dispatcher, update slot80 and expiry/destructor/free paths."""
from pathlib import Path
from dataclasses import dataclass,replace
import itertools,json,struct,sys
from tools.experiments import game_linked_timer_150dfefc_match as p;from tools.tests import game_linked_timer_150dfefc_models as g
from tools.tests.test_game_character_effect_pair import WindowCode
CALLER,RETURN,TABLE,KILLTABLE=0x15149264,0x151492b8,0x8008a4e8,0x8008a4c0
DESTROY,FREE=p.SYMBOLS['func_150AE790'],p.SYMBOLS['func_1516972C']
@dataclass(frozen=True)
class Case(g.Case):
    flags:int=0;lifetime:int=100;update:int=80;destroy:int=-1;resurrect:bool=False
def fixture(c):
    m=g.fixture(c)
    for j,b in enumerate((p.O/'original-table.bin').read_bytes()):m[TABLE+j]=b
    for j in range(40):m[KILLTABLE+j]=(j*7+90)&255
    g.put(m,KILLTABLE,DESTROY);m[g.OWNER+13]=c.flags;g.put(m,g.OWNER+14,c.lifetime,2);m[g.OWNER+16]=c.destroy&255;m[g.OWNER+17]=c.update&255
    g.put(m,g.MARK+4,0);g.put(m,g.MARK+8,0);return m
def effect(m,c,t):
    at=g.MARK+(4 if t==DESTROY else 8);g.put(m,at,g.read(m,at)+1)
    if t==DESTROY and c.resurrect:g.put(m,g.OWNER+14,100,2)
def reference(initial,c):
    m=dict(initial);calls=[];obs=[];csr=g.initial_csr(c)
    if m[g.OWNER+13]&1:g.put(m,g.OWNER+14,g.S16(g.read(m,g.OWNER+14,2))-g.read(m,g.DELTA),2)
    if m[g.OWNER+17]!=255:
        assert m[g.OWNER+17]==80;calls.append((g.ENTRY,(g.OWNER,)));obs.append((g.public(m,c),csr));m,_,_,_,csr=g.reference(m,replace(c,entry_csr=csr),h=g.home(c)-24)
    if g.S16(g.read(m,g.OWNER+14,2))<0 and m[g.OWNER+16]!=255:
        assert m[g.OWNER+16]==0;calls.append((DESTROY,(g.OWNER,)));obs.append((g.public(m,c),csr));effect(m,c,DESTROY);csr=g.provider_csr(c,100+len(calls))
    if g.S16(g.read(m,g.OWNER+14,2))<0:
        calls.append((FREE,(g.OWNER,)));obs.append((g.public(m,c),csr));effect(m,c,FREE);csr=g.provider_csr(c,100+len(calls))
    return m,calls,obs,csr
class Code(WindowCode):
    def __getitem__(self,pc):
        if pc==RETURN and self.owner.in_child:self.owner.finish_child()
        return super().__getitem__(pc)
class Machine(g.Machine):
    def __init__(self,parent,body,c,initial,poison,raw):
        connected=dict(zip(range(g.ENTRY,g.ENTRY+len(body)*4,4),body));super().__init__(parent,c,raw=raw,memory=initial,entry=CALLER,args=(g.OWNER,),connected=connected)
        self.base_c=c;self.poison=poison;self.in_child=False;self.parent_calls=[];self.parent_obs=[];self.children=0;self.code=Code(self.code,self);self.code.ends=()
    def record_call(self,t):
        if self.in_child:return super().record_call(t)
        args=(self.r[4],);assert args==(g.OWNER,)
        self.parent_calls.append((t,args));self.parent_obs.append((g.public(self.memory,self.c),self.fcsr))
        if t==g.ENTRY:
            self.in_child=True;self.child_regs=self.r[:];self.child_f=self.f[:];self.starts=(len(self.calls),len(self.observations),len(self.fp_events));self.provider_count=self.ri=self.fi=0
            self.c=replace(self.base_c,entry_csr=self.fcsr);self.child_reference=g.reference(dict(self.memory),self.c,h=self.r[29])
        else:assert t in (DESTROY,FREE),hex(t)
    def hook(self,t):
        if self.in_child:return super().hook(t)
        assert t in (DESTROY,FREE);effect(self.memory,self.c,t)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in (1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.fcsr=g.provider_csr(self.c,100+len(self.parent_calls));self.condition=bool(self.fcsr&0x800000)
    def finish_child(self):
        expected,calls,obs,events,csr=self.child_reference;a,b,c=self.starts
        assert self.calls[a:]==calls and self.observations[b:]==obs and self.fp_events[c:]==events
        assert g.public(self.memory,self.c)==g.public(expected,self.c) and self.fcsr==csr
        assert self.r[29]==self.child_regs[29] and self.r[16:24]==self.child_regs[16:24] and self.r[28:31]==self.child_regs[28:31] and self.f[20:]==self.child_f[20:]
        self.r[2]=self.poison;self.in_child=False;self.c=self.base_c;self.children+=1
def main():
    parent=struct.unpack('>45I',(p.O/'original-caller.bin').read_bytes());bodies=g.streams();seen=set();count=children=0
    for j,(flags,life,update,destroy,active,resurrect,poison) in enumerate(itertools.product((0,1),(-1,1,100),(-1,80),(-1,0),(0,1),(False,True),(0,0xffffffff))):
        c=Case(flags=flags,lifetime=life,update=update,destroy=destroy,active=active,resurrect=resurrect,seed=j%256,phase=(j&1)*8,mutation=(j//3)%16,rm=j%4,timers=(-1,-1,-1),delta=(1,255,0xffffffff,0x80000000)[j%4]);initial=fixture(c);expected,calls,obs,csr=reference(initial,c);states=[]
        for i,body in enumerate(bodies):
            q=Machine(parent,body,c,initial,poison,i==1).run();assert not q.in_child
            assert (q.parent_calls,q.parent_obs)==(calls,obs)
            assert g.public(q.memory,c)==g.public(expected,c) and q.fcsr==csr
            assert q.r[29]==g.home(c) and q.r[16:24]==q.before[16:24] and q.r[28:]==q.before[28:] and q.f[20:]==q.before_f[20:]
            seen|=q.visits&set(range(CALLER,CALLER+180,4));states.append(q)
        a,b,n=states;assert (a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.trace)==(n.memory,n.r,n.f,n.hi,n.lo,n.fcsr,n.trace);count+=1;children+=a.children
    assert len(seen)==45
    row=dict(cases=count,executions=count*3,child_invocations=children*3,complete_original_caller_words=45,all_original_caller_words_reached=True,actual_table='D_8008A4E8[80]',actual_JALR='0x151492b0',return_PC='0x151492b8',one_record_pointer_forwarded_and_void_result=True,ignored_result_poison_values=[0,0xffffffff],flags_lifetime_narrowing_skip_update_destructor_resurrection_and_free=True,all_child_private_packets_public_mutations_FP_status_and_saved_registers_verified=True,raw_normalized_original_parent_state_equal=True,source_installed=False,matching_credit=0)
    (p.O/'caller-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
