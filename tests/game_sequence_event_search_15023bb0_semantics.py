"""Independent event/time state model against complete original and private C streams."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_sequence_event_search_15023bb0_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x15023bb0;DATA=0x50000;COUNTS=0x70000;OUTPUT=0x90000
SYMS={n:r[1] for _,n,r,_ in symbol_rows((p.B/'conker/build/conker.us.elf').read_bytes()) if n}
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
H=lambda n:((n&65535)^32768)-32768
SB=lambda n:((n&255)^128)-128
class Mismatch(AssertionError):pass
class Unmapped(AssertionError):pass
@dataclass(frozen=True)
class Case:
    slot:int=0;index:int=0;limit:int=8;pattern:int=0;previous:int=0;tag:int=5;check:int=0;value:int=30;check4:int=0;value4:int=0;check5:int=0;value5:int=0;root:int=1;alias:int=0;phase:int=0;seed:int=0
def root_at(c):return U(SYMS['D_800C3688']+c.slot*120+c.index*4)
def count_at(c):return U(COUNTS+c.index*2)
def output_at(c):
    return (OUTPUT,SYMS['D_800C3640']+4*c.slot,root_at(c),SYMS['D_800C35D8']+4*c.slot,DATA+32,STACK+c.phase+0x28,STACK+c.phase+0x0c)[c.alias]
def previous(c):return (0,DATA+24,DATA+32,DATA+40,DATA+64,0xffffffff,0x80000000)[c.previous]
def arguments(c):return tuple(map(U,(previous(c),c.tag,c.index,output_at(c),c.check,c.value,c.check4,c.value4,c.check5,c.value5,c.slot)))
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-512,512)}
    for base,size in ((0x800c3500,0x500),(DATA,0x300),(COUNTS,64),(OUTPUT,16)):
        m.update({base+i:(i*29+c.seed*11+0x5a)&255 for i in range(size)})
    for slot in (0,1):put(m,SYMS['D_800C35D8']+slot*4,COUNTS);put(m,SYMS['D_800C3640']+slot*4,U(-100-slot*12345))
    put(m,root_at(c),DATA if c.root else 0);put(m,count_at(c),c.limit,2)
    for i in range(65):
        tag,delta,value,f4,f5=5,1,30,0,0
        if c.pattern==1:tag,delta,value=5,0,32767-i
        elif c.pattern==2:tag,delta,value=(0 if i%3==1 else 5),0,(i*23-150)
        elif c.pattern==3:tag,delta,value,f4,f5=(-128,-1,0,1,3,5,127)[i%7],(0,255,1)[i%3],(-32768,32767,-1,0,30)[i%5],(-128,-1,0,127)[i%4],(127,0,-1,-128)[i%4]
        elif c.pattern==4:tag,delta,value=(0 if i==5 else 5),0,-32768 if i==5 else 30
        elif c.pattern==5:tag,delta,value=1,255 if i==c.limit else 0,30
        elif c.pattern==6:tag,delta,value,f4,f5=5,255,32767,-128,127
        elif c.pattern==7:tag,delta,value=0,0,i*11-45
        elif c.pattern==8:tag,delta,value=(0 if i==5 else 5),0,1234 if i==5 else 30
        elif c.pattern==9:tag,delta,value,f4,f5=(5,3,5,1)[i%4],(1,0,0,255)[i%4],(30,-32768,32767,-1)[i%4],i-8,8-i
        at=DATA+i*8;m[at]=tag&255;m[at+1]=delta;put(m,at+2,value&65535,2);m[at+4]=f4&255;m[at+5]=f5&255;put(m,at+6,1,2)
    return m
def cases():
    for i,(slot,index,limit,pattern,prev,root) in enumerate(itertools.product((0,1),(0,29),(0,4,5,6,8,16),range(10),(0,2,5),(0,1))):
        yield Case(slot,index,limit,pattern,prev,phase=8*(i&1),seed=i%7,root=root)
    for pattern,flag,which in itertools.product(range(10),(-0x80000000,-1,0,1,2,0x7fffffff),range(3)):
        for value in (-32768,-128,-1,0,30,127,32767):
            c=Case(pattern=pattern,previous=1,check=0,value=30)
            yield replace(c,**({'check':flag,'value':value} if which==0 else {'check4':flag,'value4':value} if which==1 else {'check5':flag,'value5':value}))
    for pattern,tag in itertools.product(range(10),(-0x80000000,-129,-128,-1,0,1,3,5,127,128,0x7fffffff)):
        yield Case(pattern=pattern,tag=tag)
    for alias,slot,pattern,root in itertools.product(range(1,7),(0,1),(0,3,5,7),(0,1)):
        yield Case(slot=slot,pattern=pattern,root=root,alias=alias)
    for previous in (3,4,6):yield Case(pattern=9,previous=previous)
def public(memory):return {a:v for a,v in memory.items() if not STACK-512<=a<STACK+512}
def reference(initial,c,*,output_override=None,previous_override=None):
    m=dict(initial);cursor=previous(c) if previous_override is None else previous_override;root=read(m,root_at(c));out=output_at(c) if output_override is None else output_override;inner=False;iterations=0;matching=None
    def match(at):
        return U(cursor)<U(at) and SB(m[at])==S(c.tag) and all(S(flag)==0 or S(flag)==1 and S(value)==actual for flag,value,actual in ((c.check,c.value,H(read(m,at+2,2))),(c.check4,c.value4,SB(m[at+4])),(c.check5,c.value5,SB(m[at+5]))))
    if root:
        count=read(m,read(m,SYMS['D_800C35D8']+c.slot*4)+c.index*2,2);time=H(read(m,root+2,2));i=4
        while i<count:
            iterations+=1;assert iterations<100
            at=root+i*8;tag=SB(m[at]);delta=m[at+1]
            reset=not delta and not tag
            if (inner or not reset) and match(at):matching=at;break
            if reset:time=H(read(m,at+2,2));inner=False
            elif delta:time=S(U(time+delta));inner=False
            else:inner=True
            i+=1
            if inner and i>=count:
                # Retail reads this backed tail delta before failing the scan.
                time=S(U(time+m[root+i*8+1]));break
        if matching is not None:put(m,out,matching);return m,U(time),matching
    put(m,out,0)
    slot=read(m,STACK+c.phase+0x28) if c.alias==5 else U(c.slot)
    return m,read(m,U(SYMS['D_800C3640']+slot*4)),None
class Machine(FactoryOracle):
    def __init__(self,words,c,entry=ENTRY,initial=None,connected=None,args=None):
        self.c=c
        super().__init__(words,fixture(c) if initial is None else initial,c,entry=entry,s=SYMS,connected=connected,arguments=arguments(c) if args is None else args)
        self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:]
    def get(self,a,n):
        if hasattr(self,'memory') and any(a+i not in self.memory for i in range(n)):raise Unmapped(('read',hex(a),n))
        return super().get(a,n)
    def put(self,a,v,n):
        if hasattr(self,'memory') and any(a+i not in self.memory for i in range(n)):raise Unmapped(('write',hex(a),n))
        return super().put(a,v,n)
    def record_call(self,target):raise AssertionError(('Unexpected service in leaf',hex(target)))
def verify(words,c,entry=None):
    m=Machine(words,c,entry=ENTRY if entry is None else entry).run();expected,value,found=reference(m.initial,c)
    if m.r[2]!=value:raise Mismatch(('signed time/fallback',c,hex(m.r[2]),hex(value)))
    if public(m.memory)!=public(expected):raise Mismatch(('public memory',c,[hex(a) for a in public(expected) if m.memory.get(a)!=expected[a]][:12]))
    assert read(m.memory,output_at(c))==read(expected,output_at(c))
    assert all(m.r[i]==m.initial_regs[i] for i in (*range(16,24),28,29,30,31)) and m.f==m.initial_fprs and not m.calls
    return m,found
def main():
    names=('original-target.o','candidate08-count-before-cursor.o');programs=[bound_blob(*p.payload(p.O/name,p.FN),SYMS) for name in names]
    assert struct.pack('>140I',*programs[0])==(p.O/'original-target.bin').read_bytes()
    corpus=list(cases());visited=set();success=failed=0
    for i,c in enumerate(corpus):
        runs=[verify(w,c) for w in programs];visited.update(runs[0][0].visits);success+=runs[0][1] is not None;failed+=runs[0][1] is None
        if (i+1)%512==0:print(json.dumps(dict(semantic_cases_completed=i+1)),flush=True)
    indexes={(at-ENTRY)//4 for at in visited if ENTRY<=at<ENTRY+560}
    report=dict(function=p.FN,semantic_cases=len(corpus),executions=len(corpus)*len(programs),streams=list(names),signed_return_and_output_and_all_public_bytes_equal=True,eleven_word_argument_and_saved_state_checked=True,guest_only_output_global_record_and_incoming_home_aliases=True,successful_cases=success,failed_cases=failed,original_words_visited=len(indexes),unvisited_original_indices=sorted(set(range(140))-indexes),raw_candidate_words=len(programs[1]),raw_candidate_byte_exact=False,full_private_or_fault_state_parity_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'semantic-guest-screen.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
