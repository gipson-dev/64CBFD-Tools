"""Independent ring-state transfer, hostile callbacks and original provider chains."""
from tools.experiments.game_particle_ring_state_15199a10_match import *
from dataclasses import dataclass,replace
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
ENTRY=0x15199a10;STEP=0x1519be1c;PRE=0x1519c910;POST=0x1519bfbc;PARENT=0x15147740;RELEASE=0x1516972c;AUDIO=0x1000f91c
TIME=0x800be9a4;TIMER=0x800be9e4;PRETABLE=0x8008f8c4;POSTTABLE=0x8008f8bc;TABLE=0x8008a200
STATE,DESC,POINTS,OBJECT,ATTACH,COORDS,ALT_DESC,ALT_POINTS,MARK=(0x60000,0x70000,0x80000,0x90000,0xa0000,0xb0000,0xc0000,0xd0000,0xe0000)
FAKE_PRE,FAKE_POST=0x11001000,0x11002000
U=lambda v:v&0xffffffff
S8=lambda v:((v&255)^128)-128
R32=lambda v:floating(bits(v))
REGIONS=((STATE,0xa0),(DESC,0x160),(POINTS,320),(OBJECT,0x90),(ATTACH,0x20),(COORDS,0x20),(ALT_DESC,0x160),(ALT_POINTS,320),(MARK,4))
assert not any(STACK-512<=p<STACK+256 for p,_ in REGIONS)
PROVIDERS=json.loads((O/'providers-v13.json').read_text())
PROVIDER_BYTES={}
for rows in(PROVIDERS['providers'],PROVIDERS['tables']):
    for name,row in rows.items():
        data=(O/row['file']).read_bytes();assert hashlib.sha256(data).hexdigest()==row['sha256'];PROVIDER_BYTES[name]=data

@dataclass(frozen=True)
class Case:
    count:int=3;head:int=1;tail:int=2;active:int=2;flags:int=0;initial:int=1;final:int=0;attachment:int=1;sound:int=1;mutation:int=0;alias:int=0;parent:int=0;real:int=0;phase:int=0;seed:int=1
def fput(m,p,x):put(m,p,bits(x))
def fixture(c):
    home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-512,256)}
    for base,size in REGIONS:
        m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(size)})
    for name,row in PROVIDERS['tables'].items():
        data=PROVIDER_BYTES[name]
        m.update({row['address']+i:b for i,b in enumerate(data)})
    put(m,PRETABLE,PRE if c.real else FAKE_PRE);put(m,POSTTABLE,POST if c.real else FAKE_POST)
    put(m,STATE+0x1e,c.flags,2);m[STATE+0x24]=255;m[STATE+0x25]=c.count;m[STATE+0x2c]=c.active&255;m[STATE+0x2d]=c.head&255;m[STATE+0x2e]=c.tail&255;m[STATE+0x2f]=12;m[STATE+0x30]=0
    put(m,STATE+0x94,POINTS);put(m,STATE+0x98,DESC);put(m,DESC,OBJECT);put(m,ALT_DESC,OBJECT)
    owner_id=(0x8001+c.seed*31)&65535;put(m,OBJECT+0x84,owner_id,2)
    for base in(DESC,ALT_DESC):
        fput(m,base+0x20,(0.0,-9.8,3.1415927)[c.seed%3]);fput(m,base+0x30,(c.seed%5-2)*0.375)
        m[base+0x38]=c.final&255;m[base+0x48]=255 if c.initial<0 else 0;m[base+0x150]=(0,1,16,255)[c.seed%4]
        put(m,base+0x130,0x1234 if c.sound else 0,2);put(m,base+0x148,ATTACH if c.attachment else 0)
        put(m,base+0x158,owner_id if c.initial==1 else owner_id+1);put(m,base+0x15c,owner_id if c.initial==2 else owner_id+2)
    p=COORDS if c.alias==0 else POINTS-14 if c.alias==1 else DESC+0x140;put(m,ATTACH+0x14,p)
    for base in(POINTS,ALT_POINTS):
        for i in range(8):
            for axis in range(3):fput(m,base+40*i+4*axis,(c.seed*3%37-16)+i*4+axis*0.125)
            for axis in range(3):fput(m,base+40*i+12+4*axis,(c.seed%7-3)+i*0.25-axis*0.125)
            fput(m,base+40*i+24,c.seed%11-5+i*0.5)
    fput(m,TIME,(0.0,0.125,-0.5,1.0,4.0)[c.seed%5]);put(m,TIMER,1);put(m,MARK,0x13579bdf);return m
def motion(m,a):
    p,v,acc,dt=a;acc,dt=floating(acc),floating(dt);saved=[floating(read(m,v+4*i))for i in range(3)]
    fput(m,v+4,R32(floating(read(m,v+4))+R32(acc*dt)))
    fput(m,p,R32(floating(read(m,p))+R32(saved[0]*dt)))
    delta=R32(R32(saved[1]*dt)+R32(R32(R32(0.5*acc)*dt)*dt));fput(m,p+4,R32(floating(read(m,p+4))+delta))
    fput(m,p+8,R32(floating(read(m,p+8))+R32(saved[2]*dt)))
def effect(m,c,t,steps):
    if c.real:assert not c.mutation and not c.alias;return
    if t==FAKE_PRE:
        put(m,MARK,0x12340000|c.seed)
        if c.mutation==1:put(m,STATE+0x98,ALT_DESC);put(m,STATE+0x94,ALT_POINTS);m[STATE+0x2d]=0;m[STATE+0x2e]=255;m[STATE+0x2c]=2
        if c.mutation==5:m[STATE+0x25]=2;m[STATE+0x2d]=1;m[STATE+0x2e]=0;m[STATE+0x2c]=3
    if t==STEP and steps==1:
        if c.mutation==2:m[STATE+0x2d]=(c.head+1)%c.count
        if c.mutation==3:fput(m,DESC+0x20,1.5);fput(m,DESC+0x30,-2.5);fput(m,TIME,0.25)
        if c.mutation==6:m[STATE+0x2c]=255;m[DESC+0x150]^=0x11
    if t==FAKE_POST:
        put(m,MARK,0x56780000|c.seed)
        if c.mutation==4:m[STATE+0x2c]=0;m[STATE+0x2d]=0;m[DESC+0x150]|=0x11;put(m,STATE+0x98,ALT_DESC);put(m,STATE+0x94,ALT_POINTS)
def reference(initial,c):
    m=dict(initial);calls=[];steps=0
    if c.parent:calls.append((ENTRY,(STATE,)))
    descriptor=read(m,STATE+0x98);points=read(m,STATE+0x94);m[descriptor+0x150]&=0xef
    def call(t,a):
        nonlocal steps
        a=tuple(map(U,a));calls.append((t,a))
        if t==STEP:steps+=1;motion(m,a);effect(m,c,t,steps);return 0xdeadbeef
        if t==FAKE_PRE:effect(m,c,t,steps);return 0 if c.initial==0 else U(-1)if c.initial==2 else 1
        if t==FAKE_POST:effect(m,c,t,steps);return 0xdeadbeef
        if t==PRE:
            d=read(m,a[0]+0x98);id=read(m,read(m,d)+0x84,2);return int(read(m,d+0x158)==id or read(m,d+0x15c)==id)
        if t==POST:
            d=read(m,a[0]+0x98);p=read(m,a[0]+0x94);index=S8(m[a[0]+0x2d]);handle=read(m,d+0x130,2)
            if S8(m[a[0]+0x2c])and handle:
                coords=tuple(U(math.trunc(floating(read(m,p+40*index+4*i))))for i in range(3));call(AUDIO,(handle,32767,0,0,0,*coords,500,5000))
            return 0xdeadbeef
        if t==AUDIO:put(m,MARK,0xab000000|a[0]);return 0xdeadbeef
        assert t==RELEASE;put(m,MARK,0xfa000000|c.seed);return 0xdeadbeef
    value=0
    if not(S8(m[STATE+0x2c])<2 and read(m,STATE+0x1e,2)&8):
        selector=S8(m[descriptor+0x48]);enabled=selector==-1 or call(read(m,PRETABLE+selector*4),(STATE,))!=0
        if enabled:
            cursor=S8(m[STATE+0x2e]);head=S8(m[STATE+0x2d]);budget=0
            while cursor!=head:
                budget+=1;assert budget<=32,('Unreachable head',c,cursor,head)
                cursor-=1
                if cursor<0:cursor=m[STATE+0x25]-1
                point=U(points+cursor*40);call(STEP,(point,point+12,read(m,descriptor+0x20),read(m,TIME)))
                fput(m,point+24,R32(floating(read(m,point+24))+R32(floating(read(m,descriptor+0x30))*floating(read(m,TIME)))))
                head=S8(m[STATE+0x2d])
            attachment=read(m,descriptor+0x148)
            if attachment and S8(m[STATE+0x2c])>=2:
                dest=read(m,attachment+0x14);point=points+head*40
                for axis in range(3):put(m,dest+14+2*axis,math.trunc(floating(read(m,point+4*axis)))&65535,2)
            selector=S8(m[descriptor+0x38])
            if selector!=-1:call(read(m,POSTTABLE+4*selector),(STATE,))
            m[descriptor+0x150]&=254
            if S8(m[STATE+0x2c])>0:
                point=points+S8(m[STATE+0x2d])*40
                for i in range(3):put(m,STATE+0x54+4*i,read(m,point+4*i))
            else:
                for i in range(3):put(m,STATE+0x54+4*i,0)
            value=1
    if c.parent and not value:call(RELEASE,(STATE,))
    return m,calls,value
def external(m,c):
    home=STACK+c.phase;return{p:v for p,v in m.items()if not home-512<=p<home+256}
def streams():
    original=struct.unpack('>137I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'selected-raw-v17.o',FN),SYMBOLS));normal=tuple(bound_blob(*payload(O/'selected-v12-generated.o',FN),SYMBOLS));assert original==normal and sum(x==y for x,y in zip(raw,original))==133;return original,raw,normal
class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.steps=0;entry=ENTRY;body=words;connected={}
        if c.parent:
            row=PROVIDERS['providers']['func_15147740'];body=struct.unpack('>100I',PROVIDER_BYTES['func_15147740']);entry=PARENT;connected.update(zip(range(ENTRY,ENTRY+548,4),words))
        if c.real:
            for n in('func_1519BE1C','func_1519C910','func_1519BFBC'):
                row=PROVIDERS['providers'][n];blob=PROVIDER_BYTES[n];code=struct.unpack('>%dI'%row['words'],blob);connected.update(zip(range(row['address'],row['address']+len(blob),4),code))
        super().__init__(body,fixture(c),c,entry=entry,s={},connected=connected,arguments=(STATE,));self.saved_f=self.f[20:].copy()
    def record_call(self,t):
        n={ENTRY:1,STEP:4,PRE:1,POST:1,FAKE_PRE:1,FAKE_POST:1,AUDIO:10,RELEASE:1}[t];a=tuple(map(U,self.arguments(n)));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==STEP:self.steps+=1
    def hook(self,t):
        a=self.calls[-1][1];value=0xdeadbeef
        if t==STEP:assert not self.c.real;motion(self.memory,a);effect(self.memory,self.c,t,self.steps)
        elif t==FAKE_PRE:effect(self.memory,self.c,t,self.steps);value=0 if self.c.initial==0 else U(-1)if self.c.initial==2 else 1
        elif t==FAKE_POST:effect(self.memory,self.c,t,self.steps)
        elif t==AUDIO:put(self.memory,MARK,0xab000000|a[0])
        else:assert t==RELEASE;put(self.memory,MARK,0xfa000000|self.c.seed)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for register in(1,2,3,*range(4,16),24,25):self.r[register]=0xa5000000+register
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
    def verify(self):
        wanted,calls,value=reference(fixture(self.c),self.c)
        assert external(self.memory,self.c)==external(wanted,self.c),('memory',self.c,[(hex(p),v,wanted.get(p))for p,v in external(self.memory,self.c).items()if v!=wanted.get(p)][:8])
        assert self.calls==calls,('calls',self.c,self.calls,calls)
        if not self.c.parent:assert self.r[2]==value,('return',self.c,self.r[2],value)
        assert self.r[16:24]==self.before[16:24]and self.r[26:31]==self.before[26:31]and self.r[31]==self.before[31]and self.f[20:]==self.saved_f
        return self
def corpus():
    n=0
    for count in(1,3):
        for active,head,tail_mode,flags,initial,final,attachment in itertools.product((-1,0,1,2,3),range(count),(0,1,2),(0,8),(-1,0,1),(-1,0),(0,1)):
            tail=head if tail_mode==0 else(head+1)%count if tail_mode==1 else-1;n+=1
            yield Case(count,head,tail,active,flags,initial,final,attachment,phase=8*(n%2),seed=n)
    for mutation,initial,tail in itertools.product(range(1,7),(1,2),(-1,2)):
        n+=1;yield Case(mutation=mutation,initial=initial,tail=tail,seed=n)
    for alias,active in itertools.product((1,2),(0,1,2,3)):
        n+=1;yield Case(alias=alias,active=active,seed=n)
    for active,flags,initial,final,attachment in itertools.product((0,1,2),(0,8),(-1,0,1),(-1,0),(0,1)):
        n+=1;yield Case(active=active,flags=flags,initial=initial,final=final,attachment=attachment,parent=1,phase=8*(n%2),seed=n)
def connected_cases():
    n=0
    for active,flags,initial,final,attachment,sound,parent in itertools.product((0,1,2),(0,8),(-1,0,1,2),(-1,0),(0,1),(0,1),(0,1)):
        n+=1;yield Case(active=active,flags=flags,initial=initial,final=final,attachment=attachment,sound=sound,parent=parent,real=1,phase=8*(n%2),seed=n)
def static_reachable(words,entry):
    code=dict(zip(range(entry,entry+4*len(words),4),words));seen=set();pending=[entry]
    def push(pc):
        if pc in code and pc not in seen:pending.append(pc)
    while pending:
        pc=pending.pop()
        if pc in seen:continue
        seen.add(pc);w=code[pc];op=w>>26;rs=w>>21&31;rt=w>>16&31;fn=w&63
        if op in(1,4,5,6,7,20,21,22,23):
            likely=op in(20,21,22,23)or(op==1 and rt in(2,3));take=None
            if op in(4,5,20,21)and rs==rt:take=op in(4,20)
            if op in(6,7,22,23)and rs==0:take=op in(6,22)
            if op==1 and rs==0:take=bool(rt&1)
            if not likely or take is not False:seen.add(pc+4)
            offset=((w&65535)^32768)-32768
            if take is not False:push(pc+4+4*offset)
            if take is not True:push(pc+8)
        elif op in(2,3)or(op==0 and fn in(8,9)):
            seen.add(pc+4)
            if op==3 or(op==0 and fn==9):push(pc+8)
            elif op==2:push((pc+4&0xf0000000)|((w&0x3ffffff)<<2))
        else:push(pc+4)
    return seen
def main():
    assert not(O/'guest-v15.json').exists();original,raw,normal=streams();coverage=set();n=0;parents=0
    for c in corpus():
        a,b,d=[Machine(w,c).run().verify()for w in(original,raw,normal)];assert(a.memory,a.r,a.f,a.hi,a.lo,a.condition,a.calls)==(d.memory,d.r,d.f,d.hi,d.lo,d.condition,d.calls);coverage|=a.visits;n+=1;parents+=c.parent
        if n%400==0:print(json.dumps(dict(independent_cases_checked=n)),flush=True)
    target_reachable=static_reachable(original,ENTRY);target_seen=set(range(ENTRY,ENTRY+548,4))&coverage;assert target_seen==target_reachable,(sorted(target_reachable-target_seen),sorted(target_seen-target_reachable));target_coverage=len(target_seen)
    count=0;seen=set()
    for c in connected_cases():
        machines=[Machine(w,c).run().verify()for w in(original,raw,normal)];a,b,d=machines;assert(a.memory,a.r,a.f,a.hi,a.lo,a.condition,a.calls)==(d.memory,d.r,d.f,d.hi,d.lo,d.condition,d.calls)
        for m in machines:seen|=m.visits;count+=1
    reached={};provider_dead={}
    for name,row in PROVIDERS['providers'].items():
        body=struct.unpack('>%dI'%row['words'],PROVIDER_BYTES[name]);reachable=static_reachable(body,row['address']);visited=set(range(row['address'],row['address']+4*row['words'],4))&seen;reached[name]=len(visited);provider_dead[name]=[i for i in range(row['words'])if row['address']+4*i not in reachable]
        if name!='func_15147740':assert visited==reachable,(name,sorted(reachable-visited),sorted(visited-reachable))
    result=dict(passed=True,independent_cases=n,executions=3*n,target_body_words=137,target_reachable_words_covered=target_coverage,target_static_unreachable_word_indices=[i for i in range(137)if ENTRY+4*i not in target_reachable],original_and_normalized_complete_terminal_states_equal=True,unpatched_raw_public_memory_calls_return_and_saved_state_equal=True,synthetic_mutations_and_hostile_clobbers=True,guest_only_alias_cases=True,authentic_parent_cases=parents,real_connected_executions=count,original_provider_words_covered=reached,provider_static_unreachable_word_indices=provider_dead,parent_paths_bounded=True,audio_and_release_services_opaque=True,source_installed=False,matching_credit=0)
    (O/'guest-v15.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
