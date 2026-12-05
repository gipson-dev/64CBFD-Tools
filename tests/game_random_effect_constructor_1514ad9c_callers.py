"""Complete original and compiled C caller execution on the affected call path."""
from dataclasses import replace
import itertools,json,struct
from tools.tests import game_random_effect_constructor_1514ad9c_execution as e
from tools.experiments import game_random_effect_constructor_1514ad9c_match as p
from tools.experiments.game_actor_state_tick_integration import symbol_rows
START,ACTOR=0x1505528c,0x90000
COUNTS={0x15059c84:1,0x1505a770:1,0x15058898:2,0x1505b5f8:2,0x15060f28:2,0x10010344:5}
class BadPointer(Exception):pass
def word_at(elf,va):return struct.unpack_from('>I',elf,e.elf_slot_offset(elf,va,4))[0]
def fixture(c,kind):
    m=e.fixture(c);m.update({ACTOR+i:0 for i in range(0x380)})
    for off,v in((0x14,1.25),(0x18,-2.5),(0x1c,3.75),(0x28,-1.),(0x30,100.),(0x3c,.5)):
        e.put(m,ACTOR+off,e.bits(v))
    e.put(m,ACTOR+0x278,kind,2);e.put(m,ACTOR+0x184,0x1234000e);e.put(m,ACTOR+0x2e4,0)
    elf=(p.B/'conker/build/conker.us.elf').read_bytes()
    for va in(0x80099408,0x8009940c,0x80099410,0x80099414):e.put(m,va,word_at(elf,va))
    e.put(m,ACTOR+0x118,e.read(m,0x80099410));e.put(m,0x800be9e4,1);m[ACTOR+0x7f]=255 if c.seed&1 else 30
    return m
class Caller(e.Oracle):
    def __init__(self,body,leaf,c,memory):
        connected=dict(zip(range(e.ENTRY,e.ENTRY+4*len(leaf),4),leaf))
        super().__init__(body,c,memory,entry=START,arguments=(ACTOR,),connected=connected);self.leaf_want=None;self.leaf_calls_at=None;self.leaf_FP_at=None;self.bridge=None;self.cleanup=False
    def record_call(self,t):
        if t==e.ENTRY:
            a=tuple(map(e.U,self.arguments(3)))
            if a!=(ACTOR+0x14,255,0):raise BadPointer(a)
            self.calls.append((t,a));self.events.append(('CALL',t,a));self.target_home=self.r[29];self.bridge=a;self.leaf_calls_at=len(self.calls);self.leaf_FP_at=len(self.fp_events)
            c=replace(self.c,position=a[0],opacity=a[1],group=a[2],fcsr=self.fcsr&~3,rm=self.fcsr&3)
            self.leaf_want=e.reference(self.memory,c,home=self.target_home);return
        if t in self.counts:return super().record_call(t)
        assert t in COUNTS,hex(t);a=tuple(map(e.U,self.arguments(COUNTS[t])))
        if t==0x15060f28:
            assert self.leaf_want and a==(ACTOR,1);w=self.leaf_want
            assert self.calls[self.leaf_calls_at:]==w['calls']and self.packets==[w['packet']]and self.fp_events[self.leaf_FP_at:]==w['fp_events']and self.fcsr==w['fcsr']and e.public(self.memory,self.c)==w['public'],'Caller leaf integration'
            self.cleanup=True
        self.calls.append((t,a));self.events.append(('CALL',t,a))
    def hook(self,t):
        if t in self.counts:return super().hook(t)
        assert t in COUNTS
        if t==0x15060f28:e.put(self.memory,e.MARK+8,ACTOR);e.put(self.memory,e.MARK+12,1)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=0xdeadbeef
def main():
    e.prepare();original=list(struct.unpack('>488I',(p.O/'original-caller.bin').read_bytes()));before=(p.B/'conker/build/conker.us.elf').read_bytes()
    body=lambda elf:list(struct.unpack_from('>488I',elf,e.elf_slot_offset(elf,START,488*4)))
    blob,refs=p.payload(p.O/'selected-caller-padded.o','func_1505528C');bindings={name:row[1]for _,name,row,_ in symbol_rows(before)};compiled=p.bound_blob(blob,refs,bindings);assert len(compiled)==485;compiled+=list((0,)*3)
    if(p.O/'candidate-link.elf').exists():assert compiled==body((p.O/'candidate-link.elf').read_bytes())
    prior=body(before);programs=e.streams();count=0;original_seen=set();C_seen=set()
    for kind,seed,effects,outcome,phase in itertools.product((0,0xe,0x1f,0x35,0x4e),range(2),(0,1,2,3),(0,e.OUTPUT),(0,8)):
        c=e.Case(position=ACTOR+0x14,seed=seed,effects=effects,outcome=outcome,phase=phase);memory=fixture(c,kind);models=[]
        for caller_body in(original,compiled):
            family=[]
            for leaf in programs:
                m=Caller(caller_body,leaf,c,memory).run();assert m.bridge==(ACTOR+0x14,255,0)and m.cleanup
                assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
                assert e.read(m.memory,e.MARK+8)==ACTOR and e.read(m.memory,e.MARK+12)==1
                family.append(m)
            a,b,z=family;assert a.memory==b.memory==z.memory and a.r==b.r==z.r and a.f==b.f==z.f and a.fp_events==b.fp_events==z.fp_events
            (original_seen if caller_body is original else C_seen).update(v for v in a.visits if START<=v<START+1952);models.append(a)
        # Public agreement is meaningful on the affected paths, though the
        # caller remains byte-different and receives no matching credit.
        assert e.public(models[0].memory,c)==e.public(models[1].memory,c),('Parent public result',kind,seed,effects)
        count+=1
    c=e.Case(position=ACTOR+0x14)
    try:Caller(prior,programs[0],c,fixture(c,0)).run()
    except BadPointer as error:rejected=list(error.args[0])
    else:raise AssertionError('Prior numeric-coordinate caller accepted')
    row=dict(cases=count,executions=count*6,complete_original_caller_words=488,complete_repaired_C_slot_words=488,repaired_C_body_words=485,original_caller_words_reached=len(original_seen),repaired_C_words_reached=len(C_seen),all_three_leaf_streams_connected=True,coordinate_pointer_opacity_and_group_qualified=True,all_initialized_descriptor_bytes_calls_FP_and_cleanup_qualified=True,public_original_and_repaired_C_results_equal_on_affected_paths=True,prior_numeric_coordinate_call_rejected=rejected,unaffected_caller_paths_not_claimed=True,caller_still_nonmatching=True,additional_matching_credit=0,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
