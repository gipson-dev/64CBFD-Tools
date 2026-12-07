"""Both complete retail parents with all four call boundaries and escaped contexts."""
from tools.tests.game_line_dispatch_1514c470_match_guest import *
from tools.tests.game_line_dispatch_1514c470_match_abi import fp_liveness,VOLATILE,SAVED,CFG
from tools.tests.test_game_character_effect_pair import WindowCode
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
PARENTS={0x150bd740:(133,312,(82,120)),0x150c2424:(62,56,(27,56))};RNG=0x150ada68;TRANSFORM=0x15143134;ACTOR=0x30000
class BadArguments(Exception):pass
class BoundaryCode(WindowCode):
    def __getitem__(self,pc):
        if pc in self.owner.after:self.owner.check_return(pc)
        return super().__getitem__(pc)
class Caller(Machine):
    def __init__(self,words,c,parent,gate=0,poison=0,wrong=None):
        self.base=c;self.c=c;self.parent=parent;self.gate=gate;self.poison=poison;self.wrong=wrong;self.active=None
        self.cb_count=0;self.injected=False;self.roots=[];self.return_contexts=[];self.services=[];self.samples=[];self.transformed={};self.observations=[]
        n,frame,sites=PARENTS[parent];home=STACK+c.phase;self.parent_home=home-frame;self.after={parent+4*i+8 for i in sites}
        memory=fixture(c)
        for i in range(1,3):
            put(memory,home-512-i*4,0)
        memory.update({ACTOR+i:0 for i in range(512)});put(memory,ACTOR+0x1d4,0x70000 if gate!=2 else 0)
        for slot in(1,3,13):put(memory,TABLE+slot*4,CB if c.mode else 0)
        elf=(B/'conker/build/conker.us.elf').read_bytes()
        for addr,size in((0x8009ff40,144),(0x800a0268,8)):
            at=elf_slot_offset(elf,addr,size);memory.update({addr+i:v for i,v in enumerate(elf[at:at+size])})
        name='func_'+f'{parent:08X}';body=struct.unpack('>'+str(n)+'I',(O/'interfaces-v2'/(name+'.bin')).read_bytes())
        extra=dict(zip(range(ENTRY,ENTRY+520,4),words));args=(ACTOR if gate!=1 else 0,c.arg11,0)if parent==0x150bd740 else(c.arg11,)
        FactoryOracle.__init__(self,body,memory,c,entry=parent,s=SYMBOLS,arguments=args,connected=extra)
        self.initial=dict(self.memory);self.before=self.r[:];self.before_f=self.f[:];self.observations=[];self.code=BoundaryCode(self.code,self);self.code.ends=()
    def rng_value(self):return bits((0.,.25,.5,.875)[(len(self.samples)+self.base.seed)%4])
    def expected(self,ordinal):
        home=self.parent_home;channel=self.base.arg11&255
        if self.parent==0x150bd740:
            start=0x8009ff40+(24 if ordinal==0 else 36);end=0x8009ff40+(36 if ordinal==0 else 0)
            coords=(*self.transformed[start],*self.transformed[end]);count=fp('add',fp('mul',self.samples[-1],bits(6.)),bits(14.))
            return(*coords,count,13,0,0,home+(0x8c if ordinal==0 else 0x98),channel)
        a=0x800a0268+4*ordinal;v=read(self.memory,a)
        coords=(v,bits(-490.),bits(-328.),v,bits(-490.),bits(328.))if ordinal==0 else(v,bits(-560.),bits(-580.),bits(8117.),bits(-560.),bits(-580.))
        count=fp('add',fp('mul',self.samples[-1],bits(8. if ordinal==0 else 3.)),bits(8. if ordinal==0 else 4.))
        return(*coords,count,1 if ordinal==0 else 3,0,0,0,channel)
    def record_call(self,t):
        if t==ENTRY:
            assert self.active is None;ordinal=len(self.roots);a=(self.f[12],self.f[14],self.r[6],self.r[7],*self.arguments(12)[4:])
            if self.wrong==(ordinal,'z'):self.r[6]^=1;a=(*a[:2],self.r[6],*a[3:])
            if self.wrong==(ordinal,'context'):put(self.memory,self.r[29]+40,0);a=(*a[:10],0,a[11])
            if a!=self.expected(ordinal):raise BadArguments((self.parent,ordinal,a,self.expected(ordinal)))
            ctx=0 if not a[10]else 2 if a[10]-self.r[29]==0x8c else 3;assert a[10]in(0,self.r[29]+0x8c,self.r[29]+0x98)
            self.c=replace(self.base,x=a[0],y=a[1],z=a[2],ex=a[3],ey=a[4],ez=a[5],count=a[6],selector=a[7],arg8=a[8],arg9=a[9],context=ctx,arg11=a[11],phase=self.r[29]-STACK)
            self.cb_count=0;self.active=dict(wanted=reference(self.memory,self.c),calls=len(self.calls),obs=len(self.observations),g=self.r[:],f=self.f[:]);self.roots.append(a);return
        if t==RNG:
            self.services.append((t,()));return
        if t==TRANSFORM:
            a=tuple(self.arguments(3));assert a[2]==0x70000 and a[0]in{b+12*i for b in(0x8009ff40,0x8009ff70,0x8009ffa0)for i in range(4)}
            assert self.parent_home+0xa8<=a[1]<self.parent_home+0x138;self.services.append((t,a));return
        return super().record_call(t)
    def hook(self,t):
        if t not in(RNG,TRANSFORM):return super().hook(t)
        if t==RNG:value=self.rng_value();self.samples.append(value)
        else:
            a=self.services[-1][1];v=tuple(bits((a[0]&255)*.125+self.base.seed+axis*1.25)for axis in range(3));self.transformed[a[0]]=v
            for i,b in enumerate(v):put(self.memory,a[1]+4*i,b)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
        if t==RNG:self.f[0]=value
    def check_return(self,pc):
        if self.active is None:return
        a=self.active;wanted,calls,obs=a['wanted']
        assert public(self.memory,self.c)==public(wanted,self.c),('root memory',hex(self.parent),len(self.roots))
        assert self.calls[a['calls']:]==calls and self.observations[a['obs']:]==obs
        assert self.r[16:24]==a['g'][16:24]and self.r[28:]==a['g'][28:]and self.f[20:]==a['f'][20:]
        self.return_contexts.append(tuple(read(self.memory,context(self.c)+4*i)for i in range(3))if context(self.c)else())
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=U(self.poison+r*0x10001)
        self.f[:20]=[U(self.poison+i*0x10001)for i in range(20)]
        self.active=None;self.c=self.base
def canonical(m):
    home=STACK+m.base.phase;frame=PARENTS[m.parent][1]
    outside={a:b for a,b in m.memory.items()if not home-frame-168<=a<home+16}
    vectors=tuple(read(m.memory,m.parent_home+off+4*i)for off in(0x8c,0x98)for i in range(3))if m.parent==0x150bd740 and not m.gate else()
    return(outside,m.roots,m.calls,m.observations,m.return_contexts,m.services,m.r[16:24],m.r[28:31],m.f[20:],vectors)
def main():
    assert not(O/'caller-v15.json').exists();programs=streams();runs=roots=0;seen={p:set()for p in PARENTS};controls=[]
    for parent,seed,mode,fail,mutation in itertools.product(PARENTS,(0,1),(0,1),(0,100),(0,1,2,8,15)):
        for poison in(0,0xffffffff):
            c=Case(seed=seed,phase=8*(seed%2),mode=mode,fail=fail,mutation=mutation,arg11=0xffff0000|(255 if seed else 0));models=[]
            for ws in programs:
                m=Caller(ws,c,parent,poison=poison).run();assert m.active is None and len(m.roots)==2;models.append(m);seen[parent]|={p for p in m.visits if parent<=p<parent+4*PARENTS[parent][0]};runs+=1
            assert canonical(models[0])==canonical(models[1])==canonical(models[2]);assert state(models[0])==state(models[2]);roots+=2*3
    for gate in(1,2):
        for ws in programs:
            m=Caller(ws,Case(),0x150bd740,gate=gate).run();assert not m.roots;runs+=1;seen[m.parent]|={p for p in m.visits if m.parent<=p<m.parent+532}
    for parent,ordinal in itertools.product(PARENTS,(0,1)):
        try:Caller(programs[0],Case(),parent,wrong=(ordinal,'z')).run()
        except BadArguments:controls.append((hex(parent),ordinal,'wrong z'))
        else:raise AssertionError('Wrong Z accepted')
        if parent==0x150bd740:
            try:Caller(programs[0],Case(),parent,wrong=(ordinal,'context')).run()
            except BadArguments:controls.append((hex(parent),ordinal,'lost escaped context'))
            else:raise AssertionError('Lost context accepted')
    gp={t:dict(reads=sorted(SAVED|a|{29,31}),writes=sorted(VOLATILE))for t,a in{ENTRY:{6,7},RNG:set(),TRANSFORM:{4,5,6}}.items()}
    contracts={ENTRY:({12,14},set()),RNG:(set(),{0}),TRANSFORM:(set(),set())}
    for parent,(n,frame,sites)in PARENTS.items():
        body=struct.unpack('>'+str(n)+'I',(O/'interfaces-v2'/('func_'+f'{parent:08X}'+'.bin')).read_bytes())
        for i in sites:
            bad=list(body);bad[i+2]=0x00401021;live,_=CFG(bad,parent).liveness(gp);assert 2 in live[('i',i+2)];controls.append((hex(parent),i,'reads V0'))
            bad[i+2]=0x44020000;live,_=fp_liveness(CFG(bad,parent),contracts);assert 0 in live[('i',i+2)];controls.append((hex(parent),i,'reads F0'))
    q=dict(passed=True,complete_retail_parent_words=[133,62],all_four_call_sites=True,executions=runs,connected_root_entries=roots,
           all_parent_words_visited={hex(p):len(v)for p,v in seen.items()},actual_root_12_arguments_independently_checked=True,
           both_escaped_vectors_observed_at_each_root_return=True,all15_constructor_arguments_and_context_mutations=True,
           all_volatile_return_GP_FP_poisoned=True,full_parent_GP_FP_liveness='abi-v4.json',effective_controls=controls,
           RNG_and_transform_are_explicit_typed_opaque_contracts=True,other_constructor_internals_not_executed=True,
           only_one_parent_currently_converted_byte_exact=True,whole_gameplay_FCSR_acceptance_not_claimed=True,source_installed=False,matching_credit=0)
    assert len(seen[0x150bd740])==133 and len(seen[0x150c2424])==62
    (O/'caller-v15.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
