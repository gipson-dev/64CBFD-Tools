"""Independent actor-bit model, original variadic query code and literal fault cuts."""
from tools.tests.game_actor_water_script_flags_15103430_match_qualify import *
from dataclasses import dataclass,replace
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools
ACTOR=0x30000;RECORD=0x50000;OTHER=0x70000;HEADER=0x90000
CATEGORY=0x800be9f0;COUNT=0x800d3840;BUFFER=0x800d2f60;PTABLE=0x80088498;TABLE=0x80089670;HEADERPTR=0x800b0df0
QUERY=0x1509be40;CALLER=0x15130230;PROVIDER=int(json.loads((O/'providers-v11.json').read_bytes())['bounded_provider_VA'],16)
U=lambda v:v&0xffffffff
def data(m,p,n):return bytes(m[U(p+i)]for i in range(n))
def public(m,c):return {p:v for p,v in m.items()if not STACK+c.phase-2048<=p<STACK+c.phase+512}
@dataclass(frozen=True)
class Case:
    category:int=0x2d
    water:int=1
    tag:int=0x85
    flags:int=0x87654321
    returns:tuple=(0,0,0,0,0,0)
    mutation:int=0
    private:int=0
    connected:int=0
    phase:int=0
    seed:int=0
    mode:int=15
def fixture(c):
    m={}
    for p,n in((STACK+c.phase-2048,2560),(ACTOR,4096),(RECORD,4096),(OTHER,4096),(HEADER,64),(CATEGORY,4),(COUNT,4),(BUFFER,32),(PTABLE,60),(TABLE,192),(HEADERPTR,4)):
        for i in range(n):assert p+i not in m,('Fixture overlap',hex(p+i));m[p+i]=(i*17+c.seed*13+165)&255
    put(m,ACTOR+0x84,c.flags);put(m,ACTOR+0x3d0,RECORD);m[ACTOR+0x23d]=c.tag&255;m[RECORD+0xad]=c.water&255;m[OTHER+0xad]=255
    put(m,CATEGORY,c.category);put(m,COUNT,U(0xabcdf001+c.seed));put(m,PTABLE+12,PROVIDER);put(m,HEADERPTR,HEADER);m[HEADER+15]=c.mode
    table=(O/'original-callback-table-v11.bin').read_bytes();m.update({TABLE+i:v for i,v in enumerate(table)});return m
def snapshot(m):return data(m,ACTOR,4096),data(m,RECORD,4096),data(m,OTHER,4096),data(m,CATEGORY,4)+data(m,COUNT,4)+data(m,BUFFER,32)
def effects(m,c,n,home):
    if c.mutation&1:put(m,ACTOR+0x84,U(read(m,ACTOR+0x84)^0xa5a50200^n))
    if c.mutation&2:
        m[ACTOR+0x23d]=(m[ACTOR+0x23d]+17+n)&255;put(m,ACTOR+0x3d0,OTHER);m[RECORD+0xad]^=255;put(m,CATEGORY,0x34+n)
    if c.mutation&4:put(m,COUNT,0xdead0000+n)
    if c.mutation&8:put(m,BUFFER+8,U(read(m,BUFFER+8)^0x55aa0000^n))
    if c.private==1 and n==1:put(m,home-4,0x9007)
    if c.private==2:put(m,home,0x12348000+n)
class Reference:
    def __init__(self,m,c,home=None):self.m=dict(m);self.c=c;self.h=STACK+c.phase if home is None else home;self.calls=[];self.snaps=[];self.n=0
    def record(self,t,a):self.calls.append((t,tuple(map(U,a))));self.snaps.append(snapshot(self.m))
    def query(self,code,flags,save=False):
        m=self.m;c=self.c
        if save:put(m,self.h-4,flags)
        self.record(QUERY,(1,code,6,flags));self.n+=1
        if c.connected:
            previous=read(m,COUNT);put(m,BUFFER,code&4095);put(m,BUFFER+4,6);put(m,BUFFER+8,flags);put(m,COUNT,3);self.record(PROVIDER,(code&4095,6,BUFFER));effects(m,c,self.n,self.h);put(m,COUNT,previous)
        else:effects(m,c,self.n,self.h)
        return U(c.returns[self.n-1]),read(m,self.h-4)if save else flags
    def bit(self,bit,enabled):put(self.m,ACTOR+0x84,U((read(self.m,ACTOR+0x84)|bit)if enabled else(read(self.m,ACTOR+0x84)&~bit)))
    def run(self):
        m=self.m;c=self.c;flags=m[ACTOR+0x23d]|0x9000;self.bit(0x1000000,m[read(m,ACTOR+0x3d0)+0xad]==1);category=read(m,CATEGORY)
        if category==0x34:a,_=self.query(0x406d,flags);self.bit(0x200,bool(a))
        elif category==0x30:
            a,flags=self.query(0x403c,flags,True)
            if not a:a,flags=self.query(0x403d,flags)
            self.bit(0x200,bool(a))
        elif category==0x2d:
            a=0
            for i,code in enumerate((0x4053,0x4054,0x4056,0x4057)):
                a,flags=self.query(code,flags,i<3)
                if a:break
            self.bit(0x20000000,bool(a));a,_=self.query(0x4058,0x9000)
            if not a:a,_=self.query(0x4059,0x9000)
            self.bit(0x80000000,bool(a))
        return self
def helpers(c):
    if not c.connected:return{}
    b=(O/'original-func_1509BE40.bin').read_bytes();return dict(zip(range(QUERY,QUERY+len(b),4),struct.unpack('>92I',b)))
class Machine(Instructions):
    def __init__(self,w,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        self.c=c;self.h=STACK+c.phase;self.n=0;self.snaps=[];code=helpers(c);code.update(connected or{})
        super().__init__(w,fixture(c)if memory is None else memory,c,entry=entry,arguments=(ACTOR,)if arguments is None else arguments,connected=code);self.initial=dict(self.memory);self.before_f=self.f[:]
    def record_call(self,t):
        count={QUERY:4,PROVIDER:3}.get(t);assert count is not None,hex(t);a=tuple(map(U,self.arguments(count)));self.calls.append((t,a));self.events.append(('CALL',t,a));self.snaps.append(snapshot(self.memory))
        if t==QUERY:self.n+=1
    def hook(self,t):
        assert t in(QUERY,PROVIDER);effects(self.memory,self.c,self.n,self.h);value=self.c.returns[self.n-1]
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
def streams():return struct.unpack('>149I',(O/'original-target.bin').read_bytes()),tuple(bound_blob(*payload(RAW,FN),SYMBOLS)),tuple(bound_blob(*payload(O/'selected-v12-generated.o',FN),SYMBOLS))
def observation(m):return public(m.memory,m.c),m.calls,m.snaps
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.snaps,m.trace,m.current_pc,m.delay_of,m.condition
def check(w,c):
    m=Machine(w,c);r=Reference(m.initial,c).run();m.run();a=observation(m);b=(public(r.m,c),r.calls,r.snaps)
    assert a==b,dict(case=str(c),components=[x==y for x,y in zip(a,b)],call_diff=[(i,x,y)for i,(x,y)in enumerate(zip(m.calls,r.calls))if x!=y])
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:];return m
def cases():
    rows=[Case(category=i,tag=i,water=(0,1,255)[i%3],connected=i&1,seed=i)for i in range(256)]
    rows +=[Case(category=cat,water=water,returns=tuple((bits>>i)&1 for i in range(6)),connected=mode,flags=(0,0xffffffff,0xa5a5a5a5)[water%3],seed=bits)for cat,water,bits,mode in itertools.product((0x34,0x30,0x2d),(0,1,255),range(64),(0,1))]
    rows +=[Case(category=cat,mutation=e,private=p,connected=mode,phase=phase,returns=(0,0,0,0,0,0),seed=17)for cat,e,p,mode,phase in itertools.product((0x34,0x30,0x2d),(1,2,4,8,15),range(3),(0,1),(0,8))]
    rows +=[Case(category=cat,returns=(v,)*6,connected=mode,flags=v)for cat,v,mode in itertools.product((0x34,0x30,0x2d,0xffffffff,0x80000000,0x12340034),(0x80000000,0xffffffff),(0,1))]
    return rows
def main():
    dest=O/'guest-v13.json';assert not dest.exists();rows=cases();programs=streams();seen=set()
    for c in rows:
        ms=[check(w,c)for w in programs];assert state(ms[0])==state(ms[1])==state(ms[2]);seen|=set(ms[0].visits)
    missing={i for i in range(149)if ENTRY+4*i not in seen};assert set(range(129,144))<=missing and 25 not in missing and 127 not in missing,missing
    cuts=0
    for c in(Case(category=0),Case(category=0x2d,connected=1),Case(category=0x30,mutation=15,private=1)):
        full=Machine(programs[0],c).run()
        for cut in range(full.all_accesses):
            ms=[]
            for w in programs:
                m=Machine(w,c);m.cut=cut
                try:m.run()
                except AccessBoundary:ms.append(m)
                else:raise AssertionError('Missing fault cut')
            assert state(ms[0])==state(ms[1])==state(ms[2]);cuts+=1
    row=dict(passed=True,cases=len(rows),executions=len(rows)*3,root_words_visited=149-len(missing),statically_exact_unreachable_words=sorted(missing),duplicate_category34_body_unreachable=True,original_variadic_helper_words_visited=sum(QUERY+4*i in seen for i in range(92)),helper_count1_path_only=True,script_provider_bounded=True,complete_three4096_byte_object_banks_and_all_public_memory_equal=True,all_register_private_stack_access_call_and_fault_states_equal=True,queryFlags_snapshot_and_retail_private_spill_home=True,all256_category_and_tag_bytes=True,access_cuts=cuts,access_cut_runs=cuts*3,hardware_and_portable_private_home_mutations_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
