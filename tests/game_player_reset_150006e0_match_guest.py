"""Independent reset model, bounded protocols and connected original helpers."""
from tools.tests.game_player_reset_150006e0_match_proof import *
from dataclasses import dataclass,replace
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests import game_axis_quad_vertices_150db2d8_guest as fp
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools
BASE=0x800d9ac0;LENGTH=0x480;HEADER=0x30000;OTHER=0x32000
PTR=0x800b0df0;COUNT=0x80082fa0;MEAN=0x800d3670;CATEGORY=0x800be9f0
SETUP=0x15000940;BLOCK=0x1515d480;ALLOC=0x10003c40;ZERO=0x100226f0
U=lambda v:v&0xffffffff;S=lambda v:(v&0x7fffffff)-(v&0x80000000)
BITS=fp.bits;FLOAT=fp.floating
def data(m,p,n):return bytes(m[U(p+i)] for i in range(n))
def public(m,c):return {p:v for p,v in m.items() if not STACK+c.phase-2048<=p<STACK+c.phase+512}
def output(n):return 0x50000+(n-1)*0x8000
def extent(c):return 0x6000 if c.connected&2 else 64
elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,0x800a2cd0,128);PALETTE=elf[at:at+128]
@dataclass(frozen=True)
class Case:
    near:int=65535
    far:int=32768
    count:int=3
    category:int=0x87654321
    returns:int=1
    mutation:int=0
    connected:int=0
    phase:int=0
    rm:int=0
    seed:int=0
def fixture(c):
    m={};banks=((STACK+c.phase-2048,2560),(BASE,LENGTH),(HEADER,80),(OTHER,80),(PTR,4),(COUNT,4),(MEAN,4),(CATEGORY,4),(0x800a2cd0,128))+tuple((output(n),extent(c)) for n in range(1,5))
    for base,n in banks:
        for i in range(n):assert base+i not in m,('Overlapping fixture',hex(base+i));m[base+i]=(i*29+c.seed*11+90)&255
    for p in (HEADER,OTHER):
        put(m,p,c.near,2);put(m,p+2,c.far,2);m[p+0x29]=c.seed&7
    put(m,PTR,HEADER);put(m,COUNT,c.count);put(m,CATEGORY,c.category)
    m.update({0x800a2cd0+i:b for i,b in enumerate(PALETTE)})
    return m
def handle(c,n):return (0,output(n),0x80000000+n,0xffffffff)[c.returns]
def snapshot(m,c):return (data(m,BASE,LENGTH),data(m,HEADER,80),data(m,OTHER,80),data(m,COUNT,4)+data(m,PTR,4)+data(m,MEAN,4),*(data(m,output(n),extent(c)) for n in range(1,5)))
def effects(m,c,t,n,home):
    if t==SETUP:
        put(m,BASE+0x470,U(c.category+0x940))
        if c.mutation&1:
            put(m,HEADER,0x55aa,2);put(m,HEADER+2,0x7fff,2);put(m,PTR,OTHER);put(m,BASE+0x5c,BITS(123.25))
        if c.mutation&2:put(m,COUNT,((c.count+3)%6)-2)
        if c.mutation&16:put(m,home,0xabcd1234)
    else:
        assert t==BLOCK
        put(m,BASE+0x450+4*n,(n<<24)^c.seed)
        if c.mutation&4 and n==1:put(m,COUNT,0 if c.count>1 else 3)
        if c.mutation&8:m[0x800d9e20]=(c.seed+n*73)&255
def palette(m):
    selected=0x800a2cd0+m[read(m,PTR)+0x29]*3;indices=data(m,selected,3)
    starts=(0x800a2ce8+indices[0]*3,0x800a2cec+indices[1]*3,0x800a2d04+indices[2]*3)
    for row in range(4):
        for column in range(3):
            first,second,third=(m[p+column] for p in starts)
            put(m,0x800d9e70+(row*3+column)*2,0,2);m[0x800d9eb8+row*3+column]=0
            m[0x800d9eb4+column]=third;m[0x800d9ea8+row*3+column]=third
            m[0x800d9e88+row*3+column]=first;m[0x800d9e98+row*3+column]=second
class Reference:
    def __init__(self,m,c,home=None):self.m=dict(m);self.c=c;self.home=STACK+c.phase if home is None else home;self.calls=[];self.snaps=[];self.ops=[];self.csr=c.rm;self.allocations=0
    def record(self,t,a):self.calls.append((t,tuple(map(U,a))));self.snaps.append(snapshot(self.m,self.c))
    def convert(self,v):self.ops.append((32,v,0,self.csr));self.csr&=~0x3f000;return BITS(float(S(v)))
    def call(self,t,a):
        self.record(t,a);m=self.m;c=self.c
        if t==SETUP:
            if c.connected&1:palette(m)
            else:effects(m,c,t,0,self.home)
            return 0
        assert t==BLOCK;self.allocations+=1;n=self.allocations
        if c.connected&2:
            size=U(a[0]*96);self.record(ALLOC,(size,1,2,0));effects(m,c,BLOCK,n,self.home);value=output(n);self.record(ZERO,(value,size))
            for i in range(size):m[value+i]=0
            return value
        effects(m,c,BLOCK,n,self.home);return handle(c,n)
    def run(self):
        m=self.m;c=self.c;p=read(m,PTR)
        put(m,0x800d9b20,self.convert(read(m,p+2,2)));put(m,0x800d9b1c,self.convert(read(m,p,2)))
        a,b=BITS(100.),read(m,0x800d9b1c);self.ops.append((1,a,b,self.csr));v,flags=fp.arithmetic(a,b,1,self.csr&3);self.csr=(self.csr&~0x3f000)|flags;put(m,MEAN,v)
        self.call(SETUP,(c.category,))
        for row in range(4):
            for col in range(3):m[0x800d9b68+row*3+col]=0;m[0x800d9b78+row*3+col]=0
        for i in range(3):m[0x800d9b84+i]=0;m[0x800d9b88+i]=0
        m[0x800d9b8b]=255;m[0x800d9b8c]=255;m[0x800d9e20]=11
        i=0
        while i<=S(read(m,COUNT)):
            assert i<4,('Unbounded provider count',c,i);v=self.call(BLOCK,(m[0x800d9e20],));put(m,0x800d9e10+4*i,v);i+=1
        count=S(read(m,COUNT))
        for row in range(count+1):
            for column in range(2):
                p=0x800d9bd0+row*16+column*8
                for off in (4,0,5,1,6,2):m[p+off]=255
        for i in range(count+1):put(m,0x800d9ac0+12*i,0xbf800000)
        m[0x800d9af0]=0
        for i in range(count+1):put(m,0x800d9af8+8*i,0xbf800000)
        m[0x800d9b18]=0;return self
def helpers(c):
    code={}
    for flag,t,name in ((1,SETUP,'func_15000940'),(2,BLOCK,'func_1515D480')):
        if c.connected&flag:
            b=(O/('original-'+name+'.bin')).read_bytes();code.update(zip(range(t,t+len(b),4),struct.unpack('>%dI'%(len(b)//4),b)))
    return code
class Machine(Instructions):
    def __init__(self,w,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        self.c=c;self.home=STACK+c.phase;self.allocations=0;self.snaps=[];self.fp_operations=[];code=helpers(c);code.update(connected or {})
        super().__init__(w,fixture(c) if memory is None else memory,c,entry=entry,arguments=(c.category,) if arguments is None else arguments,connected=code)
        self.initial=dict(self.memory);self.fcsr=c.rm;self.before_f=self.f[:]
    def execute(self,w):
        op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and rs==20 and fn==32:
            v=self.f[fs];self.fp_operations.append((32,v,0,self.fcsr));self.f[fd]=BITS(float(S(v)));self.fcsr&=~0x3f000
        elif op==17 and rs==16 and fn in (0,1,2,3):
            a,b=self.f[fs],self.f[rt];self.fp_operations.append((fn,a,b,self.fcsr));self.f[fd],flags=fp.arithmetic(a,b,fn,self.fcsr&3);self.fcsr=(self.fcsr&~0x3f000)|flags
        else:super().execute(w)
    def record_call(self,t):
        count={SETUP:1,BLOCK:1,ALLOC:4,ZERO:2}.get(t);assert count is not None,hex(t)
        a=tuple(map(U,self.arguments(count)));self.calls.append((t,a));self.events.append(('CALL',t,a));self.snaps.append(snapshot(self.memory,self.c))
        if t==BLOCK:self.allocations+=1
    def hook(self,t):
        c=self.c;a=self.calls[-1][1];value=0
        if t==SETUP:effects(self.memory,c,t,0,self.home)
        elif t==BLOCK:effects(self.memory,c,t,self.allocations,self.home);value=handle(c,self.allocations)
        elif t==ALLOC:effects(self.memory,c,BLOCK,self.allocations,self.home);value=output(self.allocations)
        else:
            assert t==ZERO and 0<=a[1]<=0x6000
            for i in range(a[1]):assert a[0]+i in self.memory;self.memory[a[0]+i]=0
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
def streams():return (struct.unpack('>150I',(O/'original-target.bin').read_bytes()),bind_ordered(RAW),bind_ordered(O/'selected-v13c-layout.o'))
def observation(m):return public(m.memory,m.c),m.calls,m.snaps,m.fp_operations,m.fcsr
def state(m):return (m.memory,m.r,m.f,m.fcsr,m.hi,m.lo,m.calls,m.snaps,m.fp_operations,m.trace,m.current_pc,m.delay_of,m.condition)
def check(w,c):
    m=Machine(w,c);r=Reference(m.initial,c).run();m.run();a=observation(m);b=(public(r.m,c),r.calls,r.snaps,r.ops,r.csr)
    assert a==b,dict(case=str(c),components=[x==y for x,y in zip(a,b)])
    assert all(m.r[i]==m.before[i] for i in (*range(16,24),28,29,30,31)) and m.f[20:]==m.before_f[20:]
    return m
def cases():
    rows=[Case(near=a,far=b,count=n,returns=k,rm=rm,seed=i) for i,(a,b,n,k,rm) in enumerate(itertools.product((0,32767,32768,65535),(0,65535),(-2,-1,0,1,2,3),range(4),range(4)))]
    rows += [Case(count=n,mutation=mode,phase=phase,rm=rm,seed=19) for n,mode,phase,rm in itertools.product((-1,0,1,3),(1,2,4,8,15,16),(0,8),range(4))]
    rows += [Case(count=1,mutation=8,seed=i) for i in range(256)]
    rows += [Case(near=(i*257)&65535,far=(65535-i*131)&65535,count=i%4,seed=i,rm=i&3) for i in range(128)]
    rows += [Case(count=n,connected=mode,mutation=e,seed=i&7,rm=rm) for i,(n,mode,e,rm) in enumerate(itertools.product((-1,0,1,3),(1,2,3),(0,4),range(4)))]
    return rows
def main():
    dest=O/'guest-v17.json';assert not dest.exists() and json.loads((O/'proof-v16.json').read_bytes())['passed'];programs=streams();rows=cases();seen=set()
    for c in rows:
        ms=[check(w,c) for w in programs];assert observation(ms[0])==observation(ms[1]) and ms[0].memory==ms[1].memory and ms[0].trace==ms[1].trace;assert state(ms[0])==state(ms[2]);seen|=set(ms[0].visits)
    unreachable={16,17,18,26,27,28};assert set(range(ENTRY,ENTRY+600,4))-seen=={ENTRY+4*i for i in unreachable}
    words=programs[0]
    for load,branch,fixup in ((12,14,(16,17,18)),(21,24,(26,27,28))):
        assert words[load]>>26==37 and words[branch]>>26==1 and (words[branch]>>16&31)==1 and (words[branch]&65535)==4
        assert words[load]>>16&31==words[branch]>>21&31 and all(programs[2][i]==words[i] for i in fixup)
    cuts=0
    for c in (Case(count=-1),Case(count=0),Case(count=3,mutation=15),Case(count=0,connected=3)):
        full=Machine(words,c).run()
        for cut in range(full.all_accesses):
            ms=[]
            for w in programs:
                m=Machine(w,c);m.cut=cut
                try:m.run()
                except AccessBoundary:ms.append(m)
                else:raise AssertionError('Missing cut')
            assert ms[0].memory==ms[1].memory and ms[0].trace==ms[1].trace and ms[0].calls==ms[1].calls and ms[0].fp_operations==ms[1].fp_operations and ms[0].fcsr==ms[1].fcsr
            assert state(ms[0])==state(ms[2]);cuts+=1
    helper_coverage={hex(t):sum(t+4*i in seen for i in range(n)) for t,n in ((SETUP,96),(BLOCK,21))}
    row=dict(passed=True,cases=len(rows),executions=len(rows)*3,root_reachable_words_visited=144,root_statically_exact_unreachable_conversion_words=6,slot_alignment_words=2,all_four_RM=True,full_state_headers_control_scalars_and_output_banks_compared=True,all256_mutated_mode_bytes_forwarded=True,signed_negative_and_all_valid_player_counts=True,category_and_provider_count_reloads_qualified=True,helper_words_visited=helper_coverage,allocator_and_bzero_bounded=True,raw_same_ordered_accesses_memory_calls_and_FP_FCSR=True,original_padded_complete_literal_private_and_fault_states_equal=True,access_cuts=cuts,access_cut_runs=cuts*3,native_private_home_or_hardware_claim=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
