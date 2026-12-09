"""Independent sprite draw reference and complete original/raw/normalized execution."""
from tools.experiments.game_sprite_draw_15169a48_match import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode,AccessBoundary
ENTRY=0x15169a48;COMBINER=0x1513f4e4;TEXTURE=0x15094f70;RENDER=0x15142fbc;DRAW=0x1509629c
INPUT=0x81100040;OUTPUT=0x81200040;MARK=0x81300000;SOURCE0=0x81400040;SOURCE1=0x81400080
GLOBAL=0x800d2c9c;TABLE=0x800a4ac8
ARITY={COMBINER:3,TEXTURE:9,RENDER:4,DRAW:12}
U=lambda n:n&0xffffffff
H=lambda n:((n&65535)^32768)-32768
F=lambda n:struct.unpack('>I',struct.pack('>f',n))[0]
@dataclass(frozen=True)
class Case:
    seed:int=0;flags:int=-1;gate:int=0;mutation:int=0;phase:int=0;index:int=-1;view:int=0;stack_input:int=0;unmap:int=0
def input_address(c):return STACK+c.phase+64 if c.stack_input else INPUT
def addresses(c):
    return tuple(sorted({p+i for p,n in ((input_address(c)-16,128),(OUTPUT-16,2048),(MARK,32),
        (SOURCE0-16,112),(GLOBAL-4,12),(TABLE,2048)) for i in range(n)}))
def public(m,c):return bytes(m[p] for p in addresses(c) if p in m)
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-4096,1536)}
    m.update({p:(p*29+c.seed*11+90)&255 for p in addresses(c)});p=input_address(c)
    put(m,p+0x10,SOURCE0);put(m,p+0x14,SOURCE1)
    values=(0,1,-1,32767,-32768,0x1234,-0x2345,255,-256,1024)
    for off in (0x26,0x34,0x36,0x38,0x3a):put(m,p+off,values[(c.seed+off//2)%len(values)],2)
    if c.gate==1:put(m,p+0x38,0,2)
    elif c.gate==2:put(m,p+0x3a,0,2)
    elif read(m,p+0x38,2)==0:put(m,p+0x38,1,2)
    if not c.gate and read(m,p+0x3a,2)==0:put(m,p+0x3a,1,2)
    for off in (0x2c,0x30):put(m,p+off,(0,0x80000000,F(1.25),F(-32768.5),0x7fc12345,0x7f800000,0xff800000)[(c.seed+off//4)%7])
    for off in (0x3c,0x3e):put(m,p+off,(0,1,65535,32768)[(c.seed+off//2)%4],2)
    for i in range(4):m[p+0x42+i]=(c.seed*37+i*53)&255
    m[p+0x46]=c.index if c.index>=0 else c.seed&255
    m[p+0x47]=(c.seed*11)&255;m[p+0x48]=(0,1,2,255)[c.seed%4]
    m[p+0x49]=c.flags if c.flags>=0 else c.seed*19&255
    put(m,GLOBAL,(0,0x2ca0,0x100000,0xffffffff,0x80000000)[c.seed%5])
    for i in range(512):put(m,TABLE+i*4,U(i*0x1020304+c.seed*0x918273))
    for src in (SOURCE0,SOURCE1):
        put(m,src,0x81401000+src-SOURCE0);put(m,src+6,32,2);put(m,src+8,24,2)
    if c.unmap:
        holes=[*range(16),*range(0x18,0x26),0x28,0x29,0x2a,0x2b,0x40,0x41,0x4a,0x4b]
        if not m[p+0x49]&1:holes+=list(range(0x14,0x18))
        for off in holes:m.pop(p+off,None)
    return m
def data(m,p,n):return bytes(m[p+i] for i in range(n))
def service(m,c,target,args,home,ordinal):
    """Bounded mutable providers, with complete public side effects."""
    p=input_address(c);dirty=home-9
    put(m,MARK+4*(ordinal-1),U(target^ordinal^c.seed))
    cursor=args[0];count=1+(c.seed+ordinal)%3
    for j in range(count):
        put(m,cursor+j*8,0xa1000000|ordinal<<16|j);put(m,cursor+j*8+4,U(target+c.seed+j))
    if target in (COMBINER,RENDER):put(m,dirty,(0,1,255)[(c.seed+ordinal)%3],1)
    if c.mutation&1 and target==COMBINER:
        for i in range(4):m[p+0x42+i]^=0x55
        m[p+0x49]^=0x21
    if c.mutation&2 and target==TEXTURE:
        m[p+0x49]^=0x3c;m[p+0x48]=2;m[p+0x46]=(m[p+0x46]+3)&255
        put(m,GLOBAL,read(m,GLOBAL)^0xdead2ca0)
    if c.mutation&4 and target==RENDER:
        put(m,p+0x10,SOURCE1);put(m,p+0x38,-17,2);put(m,p+0x3a,23,2)
        put(m,p+0x2c,F(-12.25));put(m,p+0x30,0x80000000)
        put(m,p+0x26,0x8001,2);put(m,p+0x34,0xfffe,2);put(m,p+0x36,0x7fff,2)
        put(m,p+0x3c,65535,2);put(m,p+0x3e,32768,2)
    if c.mutation&8:put(m,home+8,0x12348001)
    return U(cursor+count*8)
def reference(initial,c,home=None):
    home=STACK+c.phase if home is None else home;m=dict(initial);p=input_address(c)
    calls=[];observations=[];cursor=OUTPUT
    def call(target,*args):
        nonlocal cursor
        args=tuple(map(U,args));calls.append((target,args))
        observations.append((target,public(m,c),read(m,home-9,1) if target in (COMBINER,RENDER) else None))
        cursor=service(m,c,target,args,home,len(calls));return cursor
    def emit(w0,w1):
        nonlocal cursor
        put(m,cursor,w0);put(m,cursor+4,w1);cursor+=8
    if not H(read(m,p+0x38,2)) or not H(read(m,p+0x3a,2)):return m,calls,observations,cursor
    put(m,home-9,1,1)
    call(COMBINER,cursor,read(m,p+0x47,1),home-9)
    color=sum(read(m,p+0x42+i,1)<<(24-8*i) for i in range(4));emit(0xfa000100,color)
    if read(m,p+0x49,1)&1:
        offset=(H(read(m,p+0x34,2))*4)>>5 if read(m,p+0x49,1)&2 else 0
        call(TEXTURE,cursor,read(m,p+0x14),0,0,256,1,offset,2,3)
    raw=read(m,p+0x49,1);flags=int(bool(raw&16))|int(bool(raw&4))*2|int(bool(raw&8))*4
    if raw&32:emit(0xee000000,0x795a0000)
    depth=0x100000 if read(m,p+0x48,1)==2 else 0;mode=TABLE+read(m,p+0x46,1)*8
    call(RENDER,cursor,read(m,GLOBAL)|depth|0x2ca0,read(m,mode)|read(m,mode+4)|4,home-9)
    call(DRAW,cursor,read(m,p+0x10),F(float(H(read(m,p+0x38,2)))),F(float(H(read(m,p+0x3a,2)))),
        read(m,p+0x2c),read(m,p+0x30),read(m,p+0x3c,2),read(m,p+0x3e,2),
        flags,H(read(m,p+0x34,2)),H(read(m,p+0x36,2)),H(read(m,p+0x26,2))>>8)
    return m,calls,observations,cursor
class Machine(FactoryOracle):
    def __init__(self,words,c,entry=ENTRY,connected=None,arguments=None):
        self.c=c;self.home=STACK+c.phase
        super().__init__(words,fixture(c),c,entry=entry,s=SYMBOLS,connected=connected,
            arguments=(OUTPUT,input_address(c),c.view) if arguments is None else arguments)
        self.initial=dict(self.memory);self.observations=[];self.code=TrackedCode(self.code,self)
        for reg in (*range(1,29),30):self.r[reg]=U(0x91827364+c.seed*0x10203+reg*0x1020304)
        self.r[4:7]=[OUTPUT,input_address(c),U(c.view)];self.r[0]=0
        self.f[:]=[U(0xabc12345+i*0x1234567+c.seed) for i in range(32)]
        self.before=self.r[:];self.before_f=self.f[:];self.saved_f=self.f[20:]
    def record_call(self,target):
        assert target in ARITY,hex(target);args=tuple(map(U,self.arguments(ARITY[target])))
        self.calls.append((target,args));self.events.append(('CALL',target,args))
        self.observations.append((target,public(self.memory,self.c),
            read(self.memory,self.home-9,1) if target in (COMBINER,RENDER) else None))
        if target in (COMBINER,RENDER):assert args[-1]==self.home-9,(target,args)
    def hook(self,target):
        value=service(self.memory,self.c,target,self.calls[-1][1],self.home,len(self.calls))
        for i in range(4):self.put(self.r[29]+i*4,0xb5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=U(0xa5000000+reg+self.c.seed*0x10000)
        self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=value
        self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
    def verify(self,expected):
        m,calls,obs,value=expected
        assert public(self.memory,self.c)==public(m,self.c),('Public RAM',self.c)
        assert self.calls==calls,('Calls',self.c,self.calls,calls)
        assert self.observations==obs,('Observations',self.c)
        assert self.r[2]==value,('Full cursor',self.c,self.r[2],value)
        assert self.r[16:24]==self.before[16:24] and self.r[28:31]==self.before[28:31] and self.f[20:]==self.before_f[20:]
def corpus():
    for seed in range(256):yield Case(seed,seed,0,(seed//4)%8,(seed&1)*8,seed,(-32768,-1,0,32767)[seed%4])
    for seed in range(64):
        for gate in (0,1,2):yield Case(seed,-1,gate,(seed//4)%16,(seed&1)*8,seed%28,0xffff8001 if seed&1 else 0x12340001)
    for seed in range(12):yield Case(seed,3,0,15,0,seed,seed,1)
    for seed in range(16):yield Case(seed,seed&~1,0,0,0,seed,0,0,1)
def streams():return [tuple(bound_blob(*payload(O/n,FN),SYMBOLS)) for n in ('original-v6.o','candidate-v21-owner.o','normalized-v13.o')]
def state(m):return (m.memory,m.r,m.f,m.calls,m.observations,m.events,m.trace,m.current_pc,m.dispatched_word,m.delay_of,m.all_accesses,m.visits,m.condition,m.hi,m.lo)
def main():
    dest=O/'guest-v15.json';assert not dest.exists();programs=streams();seen=[set(),set(),set()];count=0
    for c in corpus():
        first=Machine(programs[0],c);expected=reference(first.initial,c);models=[]
        for j,words in enumerate(programs):
            model=first if j==0 else Machine(words,c);model.run();model.verify(expected);seen[j]|=model.visits;models.append(model)
        assert state(models[0])==state(models[2]);count+=1
    missing=[[i for i in range(135) if ENTRY+i*4 not in visits] for visits in seen];assert missing==[[15],[15],[15]],missing
    cuts=0
    for c in (Case(3,63,0,7),Case(7,0,0,0,8,1),Case(2,1,1,0)):
        limit=Machine(programs[0],c).run().all_accesses
        for cut in range(limit+1):
            pair=[];ends=[]
            for words in (programs[0],programs[2]):
                model=Machine(words,c);model.cut=cut
                try:model.run();ends.append('return')
                except AccessBoundary:ends.append('cut')
                pair.append(model)
            assert ends[0]==ends[1] and state(pair[0])==state(pair[1]);cuts+=1
    controls=[]
    truth=programs[2]
    reread=max(i for i,w in enumerate(truth) if w==0x92030049)
    changes=[
        ('width-gate',6,truth[6]^(1<<26),Case(0,3)),
        ('primitive-color-command',19,truth[19]^0x100,Case(0,3)),
        ('texture-offset',44,(truth[44]&~(31<<6))|(6<<6),Case(3,3)),
        ('flags-reread',reread,0,Case(3,3,0,2)),
        ('render-state',96,truth[96]^1,Case(0,3)),
        ('unsigned-source-coordinate',111,(33<<26)|(truth[111]&0x3ffffff),Case(0,3)),
        ('signed-phase-shift',127,(truth[127]&~63)|2,Case(5,3,0,4)),
        ('full-cursor-return',134,0x304200ff,Case(3,3))]
    for name,index,value,c in changes:
        bad=list(truth);assert bad[index]!=value;bad[index]=value
        try:
            model=Machine(tuple(bad),c);model.run();model.verify(reference(model.initial,c))
        except (AssertionError,KeyError):controls.append(name)
        else:raise AssertionError(('Ineffective semantic control',name,index))
    result=dict(passed=True,cases=count,executions=count*3,body_words=135,all_reachable_words_visited=True,
        effective_semantic_controls=controls,mutation_selection_independent_of_flag_parity=True,
        unvisited_index15_duplicate_unreachable_dirty_store=True,original_normalized_complete_state_access_cut_pairs=cuts,
        all_256_flags_and_table_indices_qualified=True,all_four_provider_argument_vectors_observations_and_effects_equal=True,
        mutable_record_global_table_incoming_homes_and_saved_GP_FP_qualified=True,
        actual_record76_and_dirty_byte_identity_qualified=True,full_advanced_cursor_preserved=True,
        private_flag_store_schedule_and_OR_tree_cannot_claim_identical_raw_fault_prefix=True,
        native_table_object_bounds_and_compatible_signatures_still_required=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
