"""Both complete original callers, with independently checked target boundaries."""
from tools.tests.game_ground_rebound_effect_151389a8_match_guest import *
from dataclasses import replace
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness
import math
PARENTS=(('func_15132DDC',0x15132DDC,0x380),('func_15133894',0x15133894,0x50))
PWORDS={n:struct.unpack('>'+str((O/(n+'-original-v21.bin')).stat().st_size//4)+'I',(O/(n+'-original-v21.bin')).read_bytes()) for n,_,_ in PARENTS}
TABLE=0x80089934;AUX=0x150B8F44;AMP=0x150B89E0;COPY=0x10022EC0;MOVE=0x151337C0;QUERY=0x15046C80;WALL=0x15044380;NORMAL=0x150484A0;ATTACHED=0x70000
image=(B/'conker/build/conker.us.elf').read_bytes();CONSTANTS={}
for p,n in((TABLE,72),(SYMBOLS['D_800A386C'],4),(SYMBOLS['D_800A3870'],4)):
    at=elf_slot_offset(image,p,n);CONSTANTS.update({p+j:v for j,v in enumerate(image[at:at+n])})
assert read(CONSTANTS,TABLE+8*4)==ENTRY and read(CONSTANTS,TABLE+4)==AMP and read(CONSTANTS,TABLE+0x44)==AUX
def query_height(c):return bits((-6.5,0.,7.5)[c.seed%3])
def fixture_parent(c,index,force=False):
    c=replace(c,alias=0);m=fixture(c);p=state(c)
    for off,v in((0x20,0.),(0x24,1.),(0x28,2.),(0x38,1.25),(0x3c,3.25),(0x40,-2.5),(0x110,7.5),(0x114,0.),(0x118,1.),(0x11c,0.),(0x140,1.),(0x144,1.)):
        put(m,p+off,bits(v))
    if c.seed%9==0:
        for off in(0x44,0x48,0x4c):put(m,p+off,0)
    put(m,p+0x60,0x7f if force else (0,1,4,7,0x7f,0x11,0x15,0x21,0x41,0x61)[c.seed%10])
    m[p+0x73]=8 if force else (8,0,1)[(c.seed//3)%3];m[p+0x74]=2 if c.seed&2 else 0;m[p+0x75]=1 if c.seed&4 else 0
    m[p+0x12c]=c.seed&3;m[p+0x12d]=1 if force else (c.seed//5)%4;m[p+0x148]=0;m[p+0x14a]=0
    put(m,p+0x130,0 if force or c.seed%3==0 else ATTACHED)
    m.update({ATTACHED+j:(j*7+c.seed)&255 for j in range(128)});m[ATTACHED+0x4f]=(0,0x40,0x60)[c.seed%3]
    m.update(CONSTANTS)
    for j in range(4):m[SYMBOLS['D_800BE9A4']+j]=0
    put(m,SYMBOLS['D_800BE9A4'],bits(0.5))
    return m
class Code(TrackedCode):
    def __getitem__(self,p):
        if self.owner.active is not None and p==self.owner.active['return']:self.owner.child_return()
        return super().__getitem__(p)
class Parent(Machine):
    def __init__(self,child,c,index,force=False,parent_override=None):
        self.c=replace(c,alias=0);self.index=index;self.force=force;self.active=None;self.boundaries=[];self.root_entries=0;self.caller_trace=[]
        name,entry,frame=PARENTS[index];self.parent_frame=frame;self.parent_entry=entry;self.parent_words=PWORDS[name] if parent_override is None else parent_override
        initial=fixture_parent(self.c,index,force);self.old_point=tuple(read(initial,state(c)+off) for off in(0x38,0x3c,0x40))
        FactoryOracle.__init__(self,self.parent_words,initial,c,entry=entry,s=SYMBOLS,arguments=(state(c),),connected={ENTRY+4*i:w for i,w in enumerate(child)})
        self.before_f=self.f[:];self.code=Code(self.code,self)
    def execute(self,w):
        op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
        if op==17 and rs==16 and fn==4:
            self.dispatched_word=w;self.f[w>>6&31]=bits(math.sqrt(floating(self.f[w>>11&31])))
        elif op in(34,38,42,46):
            imm=((w&65535)^32768)-32768;p=U(self.r[rs]+imm);assert p%4==(0 if op in(34,42) else 3),('Aligned literal LWL/LWR pair',hex(p),hex(w))
            prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
            try:
                if op in(34,38):self.r[rt]=self.get(p&~3,4)
                else:self.put(p&~3,self.r[rt],4)
                self.r[0]=0
            finally:self.own_instruction=prior
        else:super().execute(w)
    def get(self,p,n):
        v=super().get(p,n)
        if self.own_instruction and self.active is None:self.caller_trace.append(('R',p,n,v))
        return v
    def put(self,p,v,n):
        super().put(p,v,n)
        if self.recording and self.own_instruction and self.active is None:self.caller_trace.append(('W',p,n,v&((1<<(n*8))-1)))
    def record_call(self,t):
        if t==ENTRY:
            a=tuple(map(U,self.arguments(6)));home=self.r[29]
            assert a[0]==state(self.c) and a[1:4]==self.old_point and a[4]==query_height(self.c) and a[5]==a[0]+0x114,('Actual six-word callback ABI',self.index,a,self.old_point)
            expected=reference(self.memory,replace(self.c,phase=home-STACK),a)
            self.calls.append((t,a));self.events.append(('CALL',t,a));self.root_entries+=1;self.counts={FLOAT:0,INT:0}
            self.active=dict(return_=self.r[31],home=home,expected=expected,start=len(self.calls),obs=len(self.observations),gp=self.r[:],fp=self.f[:],frame=bytes(self.memory[home+j] for j in range(16,self.parent_frame+16)))
            self.active['return']=self.active.pop('return_');return
        if self.active is not None:return Machine.record_call(self,t)
        assert t in(COPY,MOVE,QUERY,WALL,NORMAL,AUX,AMP),hex(t)
        if t==WALL:a=(self.f[12],self.f[14],self.r[6],self.r[7],read(self.memory,self.r[29]+16),read(self.memory,self.r[29]+20))
        elif t==NORMAL:a=(self.f[12],self.f[14])
        else:a=tuple(map(U,self.arguments({COPY:3,MOVE:1,QUERY:4,AUX:5,AMP:6}[t])))
        self.calls.append((t,a));self.events.append(('CALL',t,a))
    def hook(self,t):
        if self.active is not None:
            full=self.calls;self.calls=self.calls[self.active['start']:]
            try:Machine.hook(self,t)
            finally:self.calls=full
            return
        c=self.c;p=state(c);a=self.calls[-1][1];answer=1;fp=None
        if t==COPY:
            assert a[2]==12;data=bytes(self.memory[a[1]+j] for j in range(a[2]))
            for j,b in enumerate(data):self.memory[a[0]+j]=b
            answer=a[0]
        elif t==MOVE:
            assert a==(p,);put(self.memory,p+0x3c,add(read(self.memory,p+0x3c),bits(-2. if self.force or c.seed&1 else 2.)))
        elif t==QUERY:
            assert a[3]==p+0x110;put(self.memory,p+0x110,query_height(c));answer=1 if self.force else int(c.seed%5!=0)
            for off,v in((0x114,0.),(0x118,1.),(0x11c,0.)):put(self.memory,p+off,bits(v))
        elif t==WALL:
            packet=a[3];assert packet==self.r[29]+0x38
            # Explicit bounded geometry-query effects on its escaped packet.
            put(self.memory,packet+0x14,add(read(self.memory,packet+0x14),bits(0.25)))
            put(self.memory,packet+0x1c,add(read(self.memory,packet+0x1c),bits(-0.5)));answer=int(c.seed%7!=0)
        elif t==NORMAL:fp=bits((c.seed%8)*0.125)
        elif t==AMP:answer=int(c.seed&8!=0)
        elif t==AUX:answer=int(c.seed&16!=0)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
        self.r[2]=U(answer)
        if fp is not None:self.f[0]=fp
    def child_return(self):
        a=self.active;m,calls,obs,result=a['expected']
        assert self.calls[a['start']:]==calls and self.observations[a['obs']:]==obs
        assert public_bytes(self.memory,self.c)==public_bytes(m,self.c) and self.r[2]==result==1
        assert self.r[16:24]==a['gp'][16:24] and self.r[26:]==a['gp'][26:] and self.f[20:]==a['fp'][20:],'Child saved GP/FP'
        assert bytes(self.memory[a['home']+j] for j in range(16,self.parent_frame+16))==a['frame'],'Live caller frame changed'
        self.boundaries.append((result,tuple(calls)));self.active=None
    def verify(self):
        assert self.active is None and self.f[20:]==self.before_f[20:]
        assert self.r[16:24]==self.before[16:24] and self.r[26:]==self.before[26:]
def observables(m):return (dict(m.memory),m.r,m.f[20:],m.calls,m.observations,m.caller_trace,m.hi,m.lo,m.condition,m.boundaries)
def main():
    dest=O/'callers-v27.json';assert not dest.exists();programs=streams();coverage=[set(),set()];childcoverage=[set(),set(),set()];entries=[0,0];cases=0
    for seed in range(256):
        c=Case(seed,seed&1,0,(seed&1)*8,seed%len(MODES),(seed//3)%len(VERTICAL),(seed//7)%len(DAMPING))
        for index,(n,entry,_) in enumerate(PARENTS):
            models=[]
            for j,ws in enumerate(programs):
                m=Parent(ws,c,index).run();m.verify();models.append(m);coverage[index]|={q for q in m.visits if entry<=q<entry+len(PWORDS[n])*4};childcoverage[j]|={q for q in m.visits if ENTRY<=q<ENTRY+536}
            assert observables(models[0])==observables(models[1])==observables(models[2]),('Complete caller state',seed,index)
            assert fullstate(models[0])==fullstate(models[2]);entries[index]+=models[0].root_entries;cases+=1
    # Check actual caller continuation liveness; none may retain volatile FP
    # values across the target's normal O32 integer-return interface.
    live_info=[]
    for n,entry,_ in PARENTS:
        cfg=CFG(PWORDS[n],entry);summaries={c['target']:(set(),set(range(20))) for c in cfg.calls.values()}
        summaries[NORMAL]=({12,14},set(range(20)));summaries[WALL]=({12,14},set(range(20)))
        live,_=fp_liveness(cfg,summaries);i=140 if n=='func_15132DDC' else 71
        assert not live[('i',i+2)],live[('i',i+2)];live_info.append(dict(parent=n,live_FP_after_target=[]))
    result=dict(passed=True,cases=cases,executions=cases*3,complete_original_parent_lengths=[320,80],parent_words_visited=list(map(len,coverage)),
        missing_parent_words=[[i for i in range(len(PWORDS[n])) if e+4*i not in coverage[j]] for j,(n,e,_) in enumerate(PARENTS)],
        root_words_visited=list(map(len,childcoverage)),root_entries=entries,all_six_actual_callback_arguments_independently_checked=True,
        every_target_entrance_reference_verified=True,complete_parent_private_frames_and_saved_GP_FP_preserved=True,integer_result_continuations_equal=True,
        target_volatile_FP_outputs_proved_dead=live_info,larger_production_parent_still_placeholder_and_uncredited=True,
        motion_geometry_copy_and_other_callback_services_are_explicit_bounded_contracts=True,source_installed=False,matching_credit=0,goal_status='active')
    assert all(entries);dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
