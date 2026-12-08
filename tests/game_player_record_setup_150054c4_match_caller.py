"""Replay both complete original callers around the actual recovered child."""
import tools.tests.game_player_record_setup_150054c4_match_guest as g
from tools.tests.game_player_record_setup_150054c4_match_guest import *
from dataclasses import replace
P_SETUP=0x15005290;P_RESPAWN=0x1507D1D8;NEXT=0x15181DC8
P_RESOURCE=0x1502B5C8;P_ALLOC=0x10003C40;P_FINAL_A=0x1512ABF8;P_FINAL_B=0x1512D238
GET_STATE=0x150859AC;RNG=0x150ADA20;CHANNEL=0xE0000
EXTRA_GLOBALS=((0x80082000,0x1000),(0x80087000,0x1000),(0x80089000,0x1000),
 (0x800B0000,0x1000),(0x800BE000,0x1000),(0x800CC000,0x7000),
 (0x800D2000,0x1000),(0x800DB000,0x4000))
HEAPS=((0xB0000,0x1000),(0xB2000,0x1000),(0xB4000,0x1000),(0xB6000,0x1000),
 (0xC0000,0x4000),(0xD0000,4*RECORD),(CHANNEL,4*48+32))
def program(name):
    blob=(O/'inventory-v1'/(name+'.bin')).read_bytes()
    return struct.unpack('>'+str(len(blob)//4)+'I',blob)
PARENTS={P_SETUP:program('func_15005290'),P_RESPAWN:program('func_1507D1D8')}
NEXT_WORDS=program('func_15181DC8')
P_COUNTS={P_RESOURCE:5,P_ALLOC:4,P_FINAL_A:0,P_FINAL_B:0,
 GET_STATE:2,RNG:0,0x15085710:2,0x15060F28:2,0x15082A44:5,NEXT:1,
 0x1517EE40:6,OBJECT:3,0x1507D158:5,0x15088D58:1}
def signed8(value):return ((value&255)^128)-128
def bytes_at(memory,p,n):return bytes(memory[p+i]for i in range(n))
class BoundaryCode(TrackedCode):
    def __getitem__(self,pc):
        if self.owner.active is not None and pc==self.owner.active['return_pc']:
            self.owner.root_return()
        return super().__getitem__(pc)
class Parent(g.Machine):
    def __init__(self,child,c,parent,count=0,multi=0,spawn=True,override=None):
        initial=g.fixture(c)
        for p,n in EXTRA_GLOBALS+HEAPS:
            for i in range(n):initial.setdefault(p+i,0)
        put(initial,SYMBOLS['D_80082FA0'],count)
        put(initial,SYMBOLS['D_800DBFF0'],ARENA_B if c.arena else ARENA_A)
        put(initial,SYMBOLS['D_800BE620'],216)
        put(initial,0x800BE9F0,U(c.key));initial[0x800BE616]=multi
        put(initial,0x800D20FC,CHANNEL);initial[0x8008726C]=(0x80+c.seed*37)&255
        camera=SYMBOLS['D_800CC2D0']+ACTOR*c.record_slot
        model=read(initial,camera+0x31C)
        put(initial,model+0x1AA,0x8001+c.seed*17,2)
        initial[model+0x1B0]=(0x80^c.seed)&255
        initial[model+0x1AF]=(0x7F^c.seed)&255
        initial[model+0x11B]=(0x80+c.seed*81)&255
        initial[camera+0x328]=(0x80+c.seed*55)&255
        if parent==P_RESPAWN:
            put(initial,SYMBOLS['D_80082FA0'],c.record_slot if spawn else U(c.record_slot-1))
        connected=dict(zip(range(ENTRY,ENTRY+4*len(child),4),child))
        connected.update(zip(range(ZERO,ZERO+160,4),ZERO_WORDS))
        connected.update(zip(range(NEXT,NEXT+80,4),NEXT_WORDS))
        words=PARENTS[parent]if override is None else override
        arguments=(U(c.key),U(c.mode))if parent==P_SETUP else(camera,)
        FactoryOracle.__init__(self,words,initial,c,entry=parent,s=SYMBOLS,arguments=arguments,connected=connected)
        self.memory=g.PublicMemory(self.memory,c);self.initial=dict(self.memory)
        self.base_case=self.c=c;self.parent=parent;self.count=count;self.multi=multi;self.spawn=spawn
        self.active=None;self.root_records=[];self.parent_observations=[];self.allocations=0;self.final=False
        self.frame=112 if parent==P_SETUP else 72;self.before_f=self.f[:]
        self.code=BoundaryCode(self.code,self)
    def execute(self,w):
        if w>>26==0 and w&63==3:
            self.r[w>>11&31]=U(signed(self.r[w>>16&31])>>(w>>6&31));self.r[0]=0;return
        return super().execute(w)
    def record_call(self,target):
        if target==ENTRY:
            assert self.active is None
            home=self.r[29];args=tuple(map(U,self.arguments(4)))
            base=ARENA_B if self.base_case.arena else ARENA_A
            if self.parent==P_SETUP:
                index=len(self.root_records)
                expected=(base+index*RECORD,index,U(H(self.base_case.key)),U(self.base_case.mode))
            else:
                index=self.base_case.record_slot
                expected=(base+index*RECORD,index,U(H(read(self.memory,0x800BE9F0))),
                    U(signed8(self.memory[home+0x3F])))
            assert args==expected,('Original caller GP/delay arguments',hex(self.parent),args,expected)
            self.c=replace(self.base_case,record_slot=index,index=args[1],key=args[2],mode=args[3])
            self.calls.append((target,args));self.events.append(('CALL',target,args))
            self.active=dict(return_pc=self.r[31],home=home,wanted=g.reference(self.memory,self.c),
                call_start=len(self.calls),obs_start=len(self.observations),gp=self.r[:],fp=self.f[:],
                live_frame=bytes_at(self.memory,home+0x14,self.frame+16-0x14))
            return
        if self.active is not None:return g.Machine.record_call(self,target)
        assert target in P_COUNTS,('Unqualified parent leaf',hex(target))
        args=tuple(map(U,self.arguments(P_COUNTS[target])))
        self.calls.append((target,args));self.events.append(('CALL',target,args))
        self.parent_observations.append((target,args,self.memory.snapshot()))
    def poison(self,value=0xE1234567):
        for r in VOLATILE:self.r[r]=0xADDE0000+r
        self.f[:20]=[0xADDE0000+i for i in range(20)]
        self.hi,self.lo,self.condition=0xADDE0010,0xADDE0011,True
        self.r[2]=U(value)
    def hook(self,target):
        if self.active is not None:return g.Machine.hook(self,target)
        args=self.calls[-1][1];value=0
        if target==P_RESOURCE:
            assert args[1:]==(3,12,U(self.base_case.key),8)
            put(self.memory,args[0],24*(1+self.base_case.seed%16))
            value=0xB0000
        elif target==P_ALLOC:
            assert args[1]==1 and args[3]==0
            n=self.allocations;self.allocations+=1
            if n==0:
                assert args[0]==(self.count+1)*RECORD and args[2]==1
                value=ARENA_B if self.base_case.arena else ARENA_A
            elif n<4:value=(0xB2000,0xB4000,0xB6000)[n-1]
            elif self.final:value=0xD0000
            else:value=0xC0000+(n-4)*0x1000
        elif target==P_FINAL_B:self.final=True
        elif target==GET_STATE:value=(16,17,32,33)[self.base_case.seed&3]
        elif target==RNG:value=(0,11,12,15)[(self.base_case.seed//16)&3]
        self.poison(value)
    def root_return(self):
        a=self.active;expected,calls,observations=a['wanted']
        self.memory.validate_view();expected.validate_view()
        assert self.memory.public_bytes==expected.public_bytes,('Child public state',hex(self.parent),self.c)
        assert self.calls[a['call_start']:]==calls,('Child calls',hex(self.parent),self.c)
        assert self.observations[a['obs_start']:]==observations,('Child snapshots',hex(self.parent),self.c)
        assert bytes_at(self.memory,a['home']+0x14,self.frame+16-0x14)==a['live_frame'],'Caller live frame'
        assert self.r[16:24]==a['gp'][16:24]and self.r[26:]==a['gp'][26:]
        assert self.f[20:]==a['fp'][20:]
        self.root_records.append((calls,observations))
        self.active=None;self.c=self.base_case
        self.poison()
def state(m):
    return m.memory,m.r,m.f,m.calls,m.observations,m.parent_observations,m.root_records,m.hi,m.lo,m.condition
def corpus():
    seed=0
    for count,mutation,arena in itertools.product(range(4),(0,15,255,1023),range(2)):
        c=Case(record_slot=count,arena=arena,index=count,key=(0,0x7FFF,0x8000,0xFFFF)[seed&3],
            mode=U(0x12348000+seed*0x80000001),scale=U(seed*0x80000101),level_count=(0,32767,32768,65535)[seed&3],
            alias=seed&3,mutation=mutation,selector=seed%27,phase=8*(seed&1),seed=seed)
        yield P_SETUP,c,count,0,True;seed+=1
    seed=0
    for slot,key,multi,spawn in itertools.product(range(4),(43,51,29,0x8000),range(2),(True,False)):
        c=Case(record_slot=slot,arena=seed&1,index=slot,key=key,mode=U(0x89AB8001+seed*0x80000001),
            scale=U(seed*0x80010001),level_count=(0,65535,32768,32767)[seed&3],
            alias=seed&3,mutation=(0,15,255,1023)[(seed>>2)&3],selector=seed%27,phase=8*(seed&1),seed=seed)
        yield P_RESPAWN,c,slot,multi,spawn;seed+=1
def main():
    dest=O/'caller-v26.json';assert not dest.exists()
    assert json.loads((O/'guest-v18.json').read_bytes())['passed']
    assert json.loads((O/'native-v25.json').read_bytes())['passed']
    programs=streams();coverage={P_SETUP:set(),P_RESPAWN:set()};next_cov=set();cases=Counter();entries=Counter()
    rows=list(corpus())
    for number,(parent,c,count,multi,spawn)in enumerate(rows,1):
        models=[Parent(words,c,parent,count,multi,spawn).run()for words in programs]
        assert state(models[0])==state(models[1])==state(models[2]),('Parent complete state',parent,c)
        expected=count+1 if parent==P_SETUP else int(spawn)
        assert all(len(m.root_records)==expected and m.active is None for m in models)
        entries[parent]+=expected*3;cases[parent]+=1
        for m in models:
            coverage[parent]|={p for p in m.visits if parent<=p<parent+len(PARENTS[parent])*4}
            next_cov|={p for p in m.visits if NEXT<=p<NEXT+80}
        if number%16==0:print(json.dumps(dict(complete_parent_cases=number,root_entries=sum(entries.values()))),flush=True)
    controls=[]
    checks=((P_SETUP,'wrong-mode-home-in-delay',99,0x8FA70070),
      (P_SETUP,'wrong-index-register',97,0x24050001),
      (P_RESPAWN,'wrong-record-address-in-delay',124,0x25040004),
      (P_RESPAWN,'wrong-signed-mode-home',122,0x83A7003E))
    c=Case(record_slot=2,arena=1,index=2,key=43,mode=0x12348001,scale=216,level_count=65535,alias=1,seed=3)
    for parent,name,index,value in checks:
        bad=list(PARENTS[parent]);assert bad[index]!=value;bad[index]=value
        try:Parent(programs[2],c,parent,3,1,True,tuple(bad)).run()
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective complete caller control',name))
    assert len(coverage[P_SETUP])==141 and len(coverage[P_RESPAWN])==200 and len(next_cov)==20
    result=dict(passed=True,cases=sum(cases.values()),executions=sum(cases.values())*3,
        root_entries=sum(entries.values()),parents={hex(p):dict(cases=cases[p],words=len(PARENTS[p]),visited_words=len(coverage[p]),child_entries=entries[p])for p in PARENTS},
        literal_next_callee_words=20,literal_next_callee_visited=20,effective_controls=controls,
        all_child_GP_delay_inputs_and_independent_references_checked=True,
        all_parent_live_frames_and_saved_registers_preserved=True,
        all_dead_volatile_GP_FP_HILO_RA_outputs_poisoned=True,complete_original_parent_states_equal=True,
        no_child_respawn_route_and_level43_random_and_level51_tail_routes=True,
        nonchild_parent_leaves_explicit_bounded_GP_services=True,
        guards_links_cuts_images_and_production_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
