"""Complete integer retail collector versus semantic C, with independent bit-set decoding."""
from tools.experiments.game_visibility_collector_1518652c_match import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,data
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools
ENTRY=0x1518652c;CONTEXT=0x1510f800;COLLECT=0x1510f720;ZERO=SYMBOLS['bzero'];DRAW=0x150a5b90
LEAVES,FILTER,OUTPUT,MATRIX,MARK=0x30000,0x80000,0x50000,0x60000,0x61000
FLAG=SYMBOLS['D_800DE041'];TABLE=SYMBOLS['D_800D3668'];BASE=SYMBOLS['D_800DBE3C'];LASTBASE=SYMBOLS['D_800D3690'];LASTEND=SYMBOLS['D_800D3694']
BOUNDS=tuple(SYMBOLS[n]for n in ('D_800DF0E8','D_800DF0EC','D_800DF0F0','D_800DF0F4'))
REGIONS=((LEAVES,4096),(FILTER,5984),(OUTPUT,1280),(MATRIX,64),(MARK,32),(FLAG,1),(TABLE,4),(BASE,4),(LASTBASE,4),(LASTEND,4))+tuple((p,4)for p in BOUNDS)
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
@dataclass(frozen=True)
class Case:
    pattern:int=0
    count:int=1
    mode:int=0
    mutation:int=0
    phase:int=0
    seed:int=0
def corpus():
    for p,n,f,m in itertools.product(range(8),(0,1,4,16),(0,1,128,255),range(8)):
        yield Case(p,n,f,m,8*((p+m)&1),(p+m)%4)
    for f in range(256):yield Case(5,1,f,0,0,f%4)
def arguments(c):
    values=(0,1,0x7fffffff,0x80000000,0xffffffff,0x10203040,0xfedcba98,32768)
    return (values[c.pattern],values[(c.pattern+3)%8],values[(c.pattern+5)%8],OUTPUT+320,MATRIX,OUTPUT+1280)
def stream(pattern):
    return (bytes((0,)),bytes((1,30,1,1,127,0)),bytes((0x80,0,1,0x80,31,1,0)),bytes((0x97,0x5f,1,0x97,0x60,0x7f,0)),bytes((0xff,0xff,1,0x80,0,0)),bytes((0x80,31,1,0x80,63,1,0x97,0x5f,0)),bytes((1,1,1,0x80,1,1,0)),bytes((0x97,0x5f,0x80,0,0x80,32,0)))[pattern%8]
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-0x800,0x200)}
    for j,(p,n)in enumerate(REGIONS):
        for q,size in REGIONS[:j]:assert p+n<=q or p>=q+size
        assert p+n<=STACK-0x800 or p>=STACK+0x200
        for i in range(n):m[p+i]=(i*29+c.seed*11+p//256)&255
    for i in range(5984):m[FILTER+i]=(0,1,2,255)[(i+c.seed)%4]
    for i in range(16):
        seq=stream(c.pattern+i)
        for j,v in enumerate(seq):m[LEAVES+256*i+14+j]=v
    put(m,TABLE,FILTER);m[FLAG]=c.mode;put(m,BASE,0x12345678+c.seed);put(m,LASTBASE,0xabcddcba);put(m,LASTEND,MARK)
    return m
def wire(m):return b''.join(data(m,p,n)for p,n in REGIONS)
def public(m):return{p:v for p,v in m.items()if not STACK-0x800<=p<STACK+0x200}
def decoded(m,leafs,mode):
    values=[0]*187;maximum=0;table=read(m,TABLE)
    for leaf in reversed(leafs):
        p=leaf+14;index=0
        for _ in range(128):
            token=m[p]
            if not token:break
            if token&128:index=((token<<8)|m[p+1])&32767;p+=2
            else:index=U(index+token);p+=1
            if index<5984 and(not mode or m[table+index]==1):
                values[index//32]|=1<<(index%32);maximum=max(maximum,index)
        else:raise AssertionError('Nonterminating fixture stream')
    return b''.join(struct.pack('>I',v)for v in values),maximum
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None):
        self.root_home=STACK+c.phase;self.boundary_wires=[];self.after_wires=[];self.mask_observations=[];self.leafs=[];self.expected=None
        super().__init__(words,dict(fixture(c)if memory is None else memory),c,entry=ENTRY,s={},arguments=arguments(c))
        self.before_r=self.r[:];self.before_f=self.f[:]
    def execute(self,w):
        op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
        if op==0 and fn==4:
            self.r[rd]=U(self.r[rt]<<(self.r[rs]&31));self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        assert t in(CONTEXT,COLLECT,ZERO,DRAW),hex(t);n={CONTEXT:1,COLLECT:4,ZERO:2,DRAW:4}[t];args=tuple(map(U,self.arguments(n)))
        self.calls.append((t,args));self.events.append(('CALL',t,args));self.boundary_wires.append(wire(self.memory))
    def hook(self,t):
        c=self.case;a=self.calls[-1][1];home=self.root_home;frame=home-880
        if t==CONTEXT:
            assert a==(0,)
            if c.mutation&1:self.memory[FLAG]^=255;put(self.memory,BASE,0xf1234000+c.seed)
            put(self.memory,MARK,1);answer=0x12345678
        elif t==COLLECT:
            assert a==(*arguments(c)[:3],frame+0x330),a
            self.leafs=[LEAVES+256*i for i in range(c.count)]
            for i,p in enumerate(self.leafs):put(self.memory,a[3]+4*i,p)
            if c.mutation&2:self.memory[FLAG]^=128;self.memory[FILTER+31]=1;put(self.memory,BASE,0x87654321)
            put(self.memory,MARK+4,c.count);answer=c.count
        elif t==ZERO:
            assert a==(frame+0x40,748),a
            for i in range(748):self.memory[a[0]+i]=0
            if c.mutation&4:self.memory[FLAG]^=255;self.memory[FILTER+5983]=1;put(self.memory,BASE,0xcafebabe)
            self.expected=decoded(self.memory,self.leafs,self.memory[FLAG]);put(self.memory,MARK+8,748);answer=0xa5000002
        else:
            assert a==(frame+0x40,*arguments(c)[3:]),a;actual=data(self.memory,a[0],748);expected,maximum=self.expected
            assert actual==expected,('Bitset',c,[(i,x,y)for i,(x,y)in enumerate(zip(actual,expected))if x!=y][:5])
            assert read(self.memory,LASTEND)==frame+0x40+4*(maximum//32+1)
            assert read(self.memory,LASTBASE)==read(self.memory,BASE)
            x,z,radius=arguments(c)[:3];bounds=tuple(U(v)for v in (x-radius,x+radius,z-radius,z+radius));assert tuple(read(self.memory,p)for p in BOUNDS)==bounds
            self.mask_observations.append((actual,read(self.memory,LASTEND),bounds))
            digest=sum((i+1)*v for i,v in enumerate(actual))&0xffffffff;put(self.memory,MARK+12,digest)
            for i in range(20):self.memory[OUTPUT+320+i]=(digest+i*7+c.seed)&255
            returns=(-16,-1,0,1,7,48,16,3);answer=OUTPUT+320+20*returns[c.pattern]
        for i in range(4):put(self.memory,self.r[29]+4*i,0xb5000000+i)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(answer);self.after_wires.append(wire(self.memory))
def original_words():return struct.unpack('>154I',(O/'original-target.bin').read_bytes())
def raw_words():return tuple(bound_blob(*payload(O/'candidate-v28-owner.o',FN),SYMBOLS))
def preserved(m):return m.r[16:24]==m.before_r[16:24]and m.r[28:]==m.before_r[28:]and m.f[20:]==m.before_f[20:]
def public_state(m):return(public(m.memory),m.calls,m.boundary_wires,m.after_wires,m.mask_observations,m.r[2])
def full_state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.boundary_wires,m.after_wires,m.mask_observations,m.trace,m.current_pc,m.delay_of,m.all_accesses)
def main():
    dest=O/'guest-v24.json';assert not dest.exists();original,raw=original_words(),raw_words();seen=set();rawseen=set();count=0
    for c in corpus():
        pair=[Machine(w,c)for w in (original,raw)]
        for m in pair:m.run();assert preserved(m),('Preserved',c)
        assert public_state(pair[0])==public_state(pair[1]),('Public',c)
        expected=0 if c.count==0 else (-16,-1,0,1,7,48,16,3)[c.pattern];assert S(pair[0].r[2])==expected
        seen.update((p-ENTRY)//4 for p in pair[0].visits if ENTRY<=p<ENTRY+616);rawseen.update((p-ENTRY)//4 for p in pair[1].visits if ENTRY<=p<ENTRY+4*len(raw));count+=1
    result=dict(passed=True,cases=count,executions=2*count,original_words=154,raw_words=len(raw),original_reached_words=len(seen),original_unreachable_words=sorted(set(range(154))-seen),raw_reached_words=len(rawseen),raw_unreachable_words=sorted(set(range(len(raw)))-rawseen),frame=880,public_bytes=sum(n for _,n in REGIONS),all_public_memory_calls_boundaries_and_live_bitset_snapshots_equal=True,independent_complete187_word_decode_reference=True,all_saved_GPR_FPR_and_SP_preserved=True,all256_filter_flag_values=True,all16_leaf_slots_and_reverse_order=True,short_absolute_zero_and_out_of_range_tokens=True,zero_count_early_exit=True,wrapped_query_bounds_and_signed_output_counts=True,provider_mutations_before_and_after_zeroing=True,normalization_caller_native_and_image_gates_still_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
