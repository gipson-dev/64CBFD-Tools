"""Original argument-formation/post-return windows; full-parent liveness reused."""
from tools.tests.game_random_angle_dispatch_1514c858_match_guest import *
from tools.tests.test_game_character_effect_pair import WindowBoundary
from tools.tests.game_random_angle_dispatch_1514c858_match_abi import CFG,fp_liveness,VOLATILE,SAVED
RECORD=0x30000
WINDOWS={0x150b2740:(477,0x150b293c,0x150b29b0,0x150b299c,(0x150b2928,0x150b29b0)),
         0x150b3ab0:(87,0x150b3b44,0x150b3ba4,0x150b3ba0,(0x150b3ba4,))}
class BadArguments(Exception):pass
class BoundaryCode(ProviderCode):
    def __getitem__(self,pc):
        if pc==self.owner.after:self.owner.check_return()
        if pc in self.owner.ends:self.owner.stop_pc=pc;raise WindowBoundary
        return super().__getitem__(pc)
class Caller(Machine):
    def __init__(self,words,c,parent,heading,prior,loop,poison,wrong=None):
        self.parent=parent;self.base=c;self.c=c;self.heading=heading;self.prior=prior;self.loop=loop;self.poison=poison;self.wrong=wrong
        self.active=None;self.roots=[];self.stop_pc=None;self.counts={SINE:0,RNG:0,CB:0};self.provider_returns=set();self.observations=[]
        n,start,end,self.after,self.ends=WINDOWS[parent];home=STACK+c.phase
        memory=fixture(c);memory.update({RECORD+i:0 for i in range(16)})
        for i,v in enumerate((c.x,c.y,c.z)):put(memory,RECORD+4*i,v);put(memory,home+0x50+4*i,v)
        put(memory,RECORD+12,heading,1);put(memory,home+0x5e,heading+64,2);put(memory,home+0x67,c.channel,1)
        selector=9 if parent==0x150b2740 else 8;put(memory,TABLE+4*selector,CB if c.mode else 0)
        body=struct.unpack('>'+str(n)+'I',(O/'interfaces-v3'/('func_'+f'{parent:08X}'+'.bin')).read_bytes());first=(start-parent)//4
        extra=dict(zip(range(ENTRY,ENTRY+540,4),words))
        if c.real:
            for fn,addr,nw in(('func_151423D8',SINE,27),('func_150ADA20',RNG,18)):
                extra.update(zip(range(addr,addr+4*nw,4),struct.unpack('>'+str(nw)+'I',(O/'interfaces-v3'/(fn+'.bin')).read_bytes())))
        FactoryOracle.__init__(self,body[first:(end-parent)//4],memory,c,entry=start,s=SYMBOLS,arguments=(),connected=extra)
        self.r[2]=prior;self.r[16]=loop;self.r[17]=RECORD;self.r[18]=7;self.r[19]=c.channel
        self.f[20]=c.radius;self.f[26]=c.extra;self.code=BoundaryCode(self.code,self)
    def expected(self):
        c=self.base
        return (c.x,c.y,c.z,c.radius if self.parent==0x150b2740 else bits(10.),self.heading+64,0,255,
                self.prior%(7 if self.parent==0x150b2740 else 31)+(4 if self.parent==0x150b2740 else 40),
                9 if self.parent==0x150b2740 else 8,0,c.extra if self.parent==0x150b2740 else 0,0,
                c.channel if self.parent==0x150b2740 else c.channel&255)
    def record_call(self,t):
        if t!=ENTRY:return super().record_call(t)
        assert self.active is None
        if self.wrong=='z':self.r[6]^=1
        elif self.wrong=='start':put(self.memory,self.r[29]+16,0)
        elif self.wrong=='selector':put(self.memory,self.r[29]+32,7)
        a=tuple(map(U,(self.f[12],self.f[14],self.r[6],self.r[7],*self.arguments(13)[4:])))
        if a!=tuple(map(U,self.expected())):raise BadArguments((hex(self.parent),a,self.expected()))
        self.c=replace(self.base,x=a[0],y=a[1],z=a[2],radius=a[3],start=a[4],low=a[5],high=a[6],count=a[7],selector=a[8],style=a[9],extra=a[10],context=a[11],channel=a[12],phase=self.r[29]-STACK)
        self.counts={SINE:0,RNG:0,CB:0};self.active=(reference(self.memory,self.c),len(self.calls),len(self.observations),self.r[:],self.f[:]);self.roots.append(a)
    def check_return(self):
        assert self.active is not None
        (memory,calls,obs,trapped),nc,no,g,f=self.active;assert not trapped
        assert public(self.memory,self.c)==public(memory,self.c);assert self.calls[nc:]==calls and self.observations[no:]==obs
        assert self.r[16:24]==g[16:24]and self.r[26:]==g[26:]and self.f[20:]==f[20:]
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=U(self.poison+r*0x10001)
        self.f[:20]=[U(self.poison+r*0x10001)for r in range(20)];self.hi,self.lo,self.condition=self.poison,U(~self.poison),True
        self.active=None;self.c=self.base
    def finish(self):
        try:self.run()
        except WindowBoundary:pass
        assert self.active is None and len(self.roots)==1 and self.stop_pc in self.ends
        if self.parent==0x150b2740:
            assert self.stop_pc==(0x150b2928 if self.loop else 0x150b29b0)and self.r[16]==U(half(self.loop-1))
        else:assert self.r[25]==1
        return self
def canonical(m):
    home=STACK+m.base.phase
    outside={a:v for a,v in m.memory.items()if not home-216<=a<home+16}
    return(outside,m.roots,m.calls,m.observations,m.stop_pc,m.r[16:24],m.r[26:],m.f[20:])
def main():
    assert not(O/'caller-v21.json').exists();programs=streams();runs=roots=0;seen={p:set()for p in WINDOWS};controls=[]
    for parent,heading,prior,outcome in itertools.product(WINDOWS,(0,1,63,127,191,192,254,255),(0,0xffffffff),range(4)):
        for poison in(0,0xffffffff):
            c=Case(mode=outcome!=0,fail=(0,0,1,100)[outcome],mutation=(0,0,16,8)[outcome],real=heading%2,phase=8*(heading%2),channel=0xffff0000|(heading^255),salt=heading)
            models=[]
            for ws in programs:
                m=Caller(ws,c,parent,heading,prior,heading%2,poison).finish();models.append(m);runs+=1;roots+=1
                seen[parent]|={p for p in m.visits if WINDOWS[parent][1]<=p<WINDOWS[parent][2]}
            assert canonical(models[0])==canonical(models[1])==canonical(models[2]);assert state(models[0])==state(models[2])
    for parent in WINDOWS:
        for wrong in('z','start','selector'):
            try:Caller(programs[0],Case(),parent,255,0xffffffff,1,0,wrong=wrong).finish()
            except BadArguments:controls.append((hex(parent),wrong))
            else:raise AssertionError(('Ineffective input negative',parent,wrong))
    abi=json.loads((O/'abi-v6.json').read_bytes());gp={int(t,0):dict(reads=sorted(SAVED|set(v['GP'])|{29,31}),writes=sorted(VOLATILE))for t,v in abi['typed_GP_FP_contracts'].items()}
    contracts={int(t,0):(set(v['FP_read']),set(v['FP_defined']))for t,v in abi['typed_GP_FP_contracts'].items()}
    for parent,(n,start,end,after,ends)in WINDOWS.items():
        body=struct.unpack('>'+str(n)+'I',(O/'interfaces-v3'/('func_'+f'{parent:08X}'+'.bin')).read_bytes());i=(after-parent)//4
        bad=list(body);bad[i]=0x00401021;live,_=CFG(bad,parent).liveness(gp);assert 2 in live[('i',i)];controls.append((hex(parent),'reads V0'))
        bad[i]=0x44020000;live,_=fp_liveness(CFG(bad,parent),contracts);assert 0 in live[('i',i)];controls.append((hex(parent),'reads F0'))
    q=dict(passed=True,executions=runs,connected_root_entries=roots,retail_parent_window_extents={hex(p):[hex(v[1]),hex(v[2])]for p,v in WINDOWS.items()},visited_window_words={hex(p):len(v)for p,v in seen.items()},all13_formed_arguments_independently_checked=True,heading64_through319_observed=True,parent_unsigned_modulus_and_4_or40_bias_checked=True,post_root_loop_and_constant_update_observed=True,all_volatile_return_GP_FP_and_HILO_poisoned=True,complete477_and87_word_parent_liveness_reused='abi-v6.json',paired_C_caller_all87_direct_and_whole_object_fixed='selection-v15.json',effective_controls=controls,scope='argument-formation and immediate post-return windows; not complete parent execution',source_installed=False,matching_credit=0)
    (O/'caller-v21.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
