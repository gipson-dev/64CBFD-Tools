"""Independent full setup reference and literal allocator-wrapper executions.

The five original root provider boundaries are typed bounded models. The real
11-word allocate_memory wrapper executes to its five-argument allocator boundary.
Record initialization writes a complete 0x9A0-byte backing; mutation cases are
explicit extensions, not claims of observed gameplay/provider behavior.
"""
from tools.experiments.game_player_storage_setup_15005290_match import *
from dataclasses import dataclass,replace
import itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import signed
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode

ENTRY=0x15005290;RESOURCE=0x1502B5C8;ALLOC=0x10003C40;CORE=0x10003C6C
INIT=0x150054C4;HELPER_A=0x1512ABF8;HELPER_B=0x1512D238
ARENA_A=0x30000;ARENA_B=0x60000;RECORD=0x9A0;ARENA_BYTES=4*RECORD
U=lambda x:x&0xFFFFFFFF
GLOBALS=(('D_800DC020',4),('D_80089550',2),('D_80082FA0',4),
    ('D_800DBFF0',4),('D_800DC2B0',4),('D_800DC2A0',8),
    ('D_800BE2B0',16),('D_800DBFF4',4),('D_800BE620',4),
    ('D_800894B0',4),('D_800DC010',4))
PUBLIC_WORDS=(('D_800DC020',4,0),('D_80089550',2,0),('D_80082FA0',4,0),
    ('D_800DBFF0',4,0),('D_800DC2B0',4,0),('D_800DC2A0',4,0),
    ('D_800DC2A0',4,4),*(('D_800BE2B0',4,4*i) for i in range(4)),
    *(('D_800DBFF4',1,i) for i in range(4)),('D_800BE620',4,0),
    ('D_800894B0',4,0),('D_800DC010',4,0))
VOLATILE=(1,2,3,*range(4,16),24,25,31)

@dataclass(frozen=True)
class Case:
    count:int=0;limit:int=0;bound_mode:int=0;aux:int=216;final_count:int=0
    mutation:int=0;key:int=0;mode:int=0;resource_bytes:int=24;phase:int=0;seed:int=0

def data(m,p,n):return bytes(m[p+i] for i in range(n))
def public(m,c):
    home=STACK+c.phase
    return {p:v for p,v in m.items() if not home-2048<=p<home+256}
def fixture(c,s=None):
    s=SYMBOLS if s is None else s;home=STACK+c.phase
    assert all(base+ARENA_BYTES+32<=home-2048 or base-32>=home+256 for base in (ARENA_A,ARENA_B))
    m={home+i:(i*17+c.seed*13+165)&255 for i in range(-2048,256)}
    for name,n in GLOBALS:
        base=s[name]
        for i in range(-16,n+16):m[base+i]=(i*29+c.seed*11+90)&255
    for base in (ARENA_A,ARENA_B):
        for i in range(-32,ARENA_BYTES+32):m[base+i]=(i*29+c.seed*11+90)&255
    values={'D_800DC020':0x11111111,'D_80089550':0xA55A,'D_80082FA0':U(c.count),
        'D_800DBFF0':ARENA_A,'D_800DC2B0':0x22222222,
        'D_800BE620':U(c.aux),'D_800894B0':0xDEADBEEF,'D_800DC010':0x55555555}
    for name,v in values.items():put(m,s[name],v,2 if name=='D_80089550' else 4)
    for i,v in enumerate((0x33333333,0x44444444)):put(m,s['D_800DC2A0']+4*i,v)
    for i in range(4):put(m,s['D_800BE2B0']+4*i,0x66660000+i);m[s['D_800DBFF4']+i]=0xA0+i
    return m

def canonical_snapshot(m,s=None):
    s=SYMBOLS if s is None else s
    return b''.join(read(m,s[name]+off,n).to_bytes(4,'big') for name,n,off in PUBLIC_WORDS)+b''.join(data(m,base-32,ARENA_BYTES+64) for base in (ARENA_A,ARENA_B))
def snapshot(m,s=None):return hashlib.sha256(canonical_snapshot(m,s)).digest()
def bound(c,index):
    return c.limit if c.bound_mode==0 else 0 if c.bound_mode==1 else 3 if c.bound_mode==2 else (1,3,2,0)[index]
def resource_effect(m,c,out,s):
    put(m,out,U(c.resource_bytes))
    if c.mutation&32:put(m,s['D_80082FA0'],U(c.count^0x80000000))
    return 0 if c.mutation&16 else 0x5F000
def allocation_effect(m,c,ordinal,final,s):
    if final:return 0x55000
    if ordinal==0:
        if c.mutation&4:put(m,s['D_80082FA0'],c.limit)
        return ARENA_A
    if ordinal in (1,2,3):
        return ((ARENA_A,0,ARENA_B+64)[ordinal-1] if c.mutation&8 else 0x50000+ordinal*0x1000)
    if c.mutation&1:
        base=ARENA_B if (ordinal+c.seed)&1 else ARENA_A
        put(m,s['D_800DBFF0'],base)
    return 0x54000+(ordinal-4)*0x100
def initialize_effect(m,c,args,s):
    record,index,key,mode=args
    assert index<4 and record in (ARENA_A+index*RECORD,ARENA_B+index*RECORD),(args,c)
    for j in range(RECORD):m[record+j]=(j*17+index*31+c.seed*13+(key&255)+(mode&255))&255
    put(m,s['D_80082FA0'],bound(c,index))
    if c.mutation&2:
        put(m,s['D_800BE620'],U(c.aux+(index+1)*0x80000001))
        put(m,s['D_800DBFF0'],ARENA_A if index&1 else ARENA_B)
def helper_effect(m,c,t,s):
    if t==HELPER_A:
        if c.mutation&8:put(m,s['D_80082FA0'],U(c.final_count^0x80000000))
    else:put(m,s['D_80082FA0'],U(c.final_count))

def reference(initial,c,s=None,home=None,observer=None):
    s=SYMBOLS if s is None else s
    m=dict(initial);calls=[];observations=[];ordinal=0
    home=STACK+c.phase if home is None else home;out=home-8
    def event(t,args):
        args=tuple(map(U,args));calls.append((t,args));observations.append((t,args,snapshot(m,s)))
        if observer is not None:observer(t,args,m)
    event(s['func_1502B5C8'],(out,3,12,c.key,8))
    answer=resource_effect(m,c,out,s)
    put(m,s['D_800DC020'],answer)
    put(m,s['D_80089550'],(read(m,out)//24)&65535,2)
    count=U(read(m,s['D_80082FA0'])+1)
    def allocate(size,policy,final=False):
        nonlocal ordinal
        args=(U(size),1,policy,0)
        event(s['allocate_memory'],args)
        event(CORE,(args[0],args[1],args[2],0,args[3]))
        value=allocation_effect(m,c,ordinal,final,s)
        ordinal+=1;return value
    for name,off,size,policy in (('D_800DBFF0',0,count*RECORD,1),
            ('D_800DC2B0',0,count*0xB0,0),('D_800DC2A0',0,count<<6,1),
            ('D_800DC2A0',4,count<<6,1)):
        value=allocate(size,policy);put(m,s[name]+off,value)
    index=0;offset=0
    while True:
        assert index<4
        record=U(read(m,s['D_800DBFF0'])+offset)
        size=U(read(m,s['D_800BE620'])<<1)
        value=allocate(size,2);put(m,s['D_800BE2B0']+4*index,value)
        args=(record,index,U(((c.key&65535)^32768)-32768),U(c.mode))
        event(s['func_150054C4'],args);initialize_effect(m,c,args,s)
        m[s['D_800DBFF4']+index]=0
        index=U(index+1);offset=U(offset+RECORD)
        if read(m,s['D_80082FA0'])<index:break
    for t in (s['func_1512ABF8'],s['func_1512D238']):
        event(t,());helper_effect(m,c,HELPER_A if t==s['func_1512ABF8'] else HELPER_B,s)
    put(m,s['D_800894B0'],0)
    value=allocate(read(m,s['D_80082FA0'])*RECORD+RECORD,2,True)
    put(m,s['D_800DC010'],value)
    return m,calls,observations

PROGRAMS={n:struct.unpack('>'+str(row['words'])+'I',(O/'interfaces-v5'/(n+'.bin')).read_bytes()) for n,row in json.loads((O/'interfaces-v5.json').read_bytes())['captures'].items()}

class Machine(FactoryOracle):
    def __init__(self,words,c,s=None):
        s=SYMBOLS if s is None else s
        connected=dict(zip(range(s['allocate_memory'],s['allocate_memory']+44,4),PROGRAMS['allocate_memory']))
        super().__init__(words,fixture(c,s),c,entry=ENTRY,s=s,
            arguments=(U(c.key),U(c.mode)),connected=connected)
        self.c=c;self.initial=dict(self.memory);self.alloc_ordinal=0;self.final=False
        self.code=TrackedCode(self.code,self);self.before_f=self.f[:]
    def execute(self,w):
        if w>>26==0 and w&63==3:
            self.r[w>>11&31]=U(signed(self.r[w>>16&31])>>(w>>6&31));self.r[0]=0;return
        return super().execute(w)
    def record_call(self,t):
        counts={self.syms['func_1502B5C8']:5,self.syms['allocate_memory']:4,CORE:5,
            self.syms['func_150054C4']:4,self.syms['func_1512ABF8']:0,self.syms['func_1512D238']:0}
        assert t in counts,hex(t)
        args=tuple(map(U,self.arguments(counts[t])))
        self.calls.append((t,args));self.events.append(('CALL',t,args))
        self.observations.append((t,args,snapshot(self.memory,self.syms)))
    def hook(self,t):
        args=self.calls[-1][1]
        if t==self.syms['func_1502B5C8']:
            assert args==(STACK+self.c.phase-8,3,12,U(self.c.key),8),args
            value=resource_effect(self.memory,self.c,args[0],self.syms)
        elif t==CORE:
            assert args[1]==1 and args[3:]==(0,0)
            value=allocation_effect(self.memory,self.c,self.alloc_ordinal,self.final,self.syms)
            self.alloc_ordinal+=1
        elif t==self.syms['func_150054C4']:
            initialize_effect(self.memory,self.c,args,self.syms);value=0x87654321
        else:
            assert t in (self.syms['func_1512ABF8'],self.syms['func_1512D238'])
            helper_effect(self.memory,self.c,HELPER_A if t==self.syms['func_1512ABF8'] else HELPER_B,self.syms)
            self.final=t==self.syms['func_1512D238'];value=0x12345678
        for r in VOLATILE:self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)]
        self.hi,self.lo,self.condition=0xA5000010,0xA5000011,True
        self.r[2]=U(value)
    def verify(self):
        m,calls,observations=reference(self.initial,self.c,self.syms)
        assert public(self.memory,self.c)==public(m,self.c),('public',self.c)
        assert self.calls==calls,('calls',self.c,self.calls,calls)
        assert self.observations==observations,('snapshots',self.c)
        assert self.r[16:24]==self.before[16:24] and self.r[26:]==self.before[26:]
        assert self.f[20:]==self.before_f[20:]
        assert self.alloc_ordinal==5+sum(t==self.syms['func_150054C4'] for t,_ in calls)

def streams(s=None):
    s=SYMBOLS if s is None else s
    raw,refs=payload(O/'selected-v11-owner.o',FN)
    normalized,nrefs=payload(O/'selected-v11-generic.o',FN)
    truth,trefs=payload(O/'original-v10.o',FN)
    return tuple(tuple(bound_blob(b,r,s)) for b,r in ((truth,trefs),(raw,refs),(normalized,nrefs)))

def corpus():
    for seed,(limit,mode,mutation) in enumerate(itertools.product(range(4),range(4),(0,1,2,3,8,15,16,32,63))):
        yield Case(count=limit,limit=limit,bound_mode=mode,
            aux=(0,1,216,0x7FFFFFFF,0x80000000,0xFFFFFFFF)[seed%6],
            final_count=(0,1,3,0x7FFFFFFF,0x80000000,0xFFFFFFFF)[seed%6],
            mutation=mutation,key=(0,0x7FFF,0x8000,0xFFFF,0x80000000,0xFFFFFFFF)[seed%6],
            mode=U(seed*0x10203041),resource_bytes=(0,23,24,25,0x80000000,0xFFFFFFFF)[seed%6],
            phase=8*(seed&1),seed=seed)
    for j,(size,key) in enumerate(itertools.product((0,1,23,24,25,0x17FFE8,0x180000,0x7FFFFFFF,0x80000000,0xFFFFFFFF),
            (0,0x7FFF,0x8000,0xFFFF,0x10000,0x7FFFFFFF,0x80000000,0xFFFFFFFF)),144):
        yield Case(count=(0,3,0x7FFFFFFF,0x80000000,0xFFFFFFFF)[j%5],limit=j&3,
            bound_mode=j%4,aux=U(j*0x80010001),final_count=U(j*0x80000101),
            mutation=j%64,key=key,mode=U(0x12345678+j*0x80000001),
            resource_bytes=size,phase=8*(j&1),seed=j)

def main():
    dest=O/'guest-v15.json';assert not dest.exists()
    assert json.loads((O/'selection-v11.json').read_bytes())['passed']
    programs=streams();coverage=set();wrapper=set();count=0
    for count,c in enumerate(corpus(),1):
        models=[Machine(p,c).run() for p in programs]
        for m in models:
            m.verify();coverage|={p for p in m.visits if ENTRY<=p<ENTRY+564}
            wrapper|={p for p in m.visits if ALLOC<=p<ALLOC+44}
        assert models[0].memory==models[2].memory
        assert models[0].r==models[1].r==models[2].r
        assert models[0].f==models[1].f==models[2].f
        assert (models[0].hi,models[0].lo)==(models[1].hi,models[1].lo)==(models[2].hi,models[2].lo)
        if count%32==0:print(json.dumps(dict(completed_cases=count)),flush=True)
    assert len(coverage)==141 and len(wrapper)==11
    q=dict(passed=True,cases=count,executions=count*3,all141_root_and11_allocator_wrapper_words_visited=True,
        original_raw_normalized_checked_against_independent_reference=True,
        every_public_byte_global_guard_and_two_complete_record_arenas_checked=True,
        all_call_arguments_pre_call_public_snapshots_and_saved_ABI_state_checked=True,
        allocator_wrapper_actual_five_argument_forwarding_executed=True,
        live_bound_base_size_and_final_count_mutations=True,captured_record_before_allocator_mutation=True,
        full32_size_division_and_sign16_edges=True,all_four_slot_extents_and_return_aliases=True,
        opaque_resource_initializer_and_two_helpers_are_explicit_bounded_models=True,
        mutation_cases_are_extensions_not_provider_runtime_claims=True,
        source_installed=False,matching_credit=0,Claude_calls_attempted=0,goal_status='active')
    dest.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)

if __name__=='__main__':
    main()
