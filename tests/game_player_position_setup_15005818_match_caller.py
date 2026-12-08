"""Replay the complete unchanged 184-word parent around the recovered child."""
import tools.tests.game_player_position_setup_15005818_match_guest as g
from tools.tests.game_player_position_setup_15005818_match_guest import *
from dataclasses import replace
from unittest.mock import patch
PARENT=0x15085430;PLACEMENT=0x15084D70;ACTOR_UPDATE=0x1506AD30
LINK_UPDATE=0x1507C3E0;MULTI_UPDATE=0x1505D6F0;PACKET=0x15169040
P_COUNTS={PLACEMENT:11,ACTOR_UPDATE:3,LINK_UPDATE:4,MULTI_UPDATE:2,PACKET:2}
PARENT_WORDS=helper_program('func_15085430')
EXTRA=((0x800BE600,64),(0x800D1800,256),(0x800D1500,128),(0x800C3E40,128),(0xD0000,0x400))
class BoundaryCode(TrackedCode):
    def __getitem__(self,pc):
        if self.owner.active is not None and pc==self.owner.active['return_pc']:self.owner.root_return()
        return super().__getitem__(pc)
class Parent(Machine):
    def __init__(self,child,c,heading,route,spawn=True,override=None):
        c=replace(c,actor_base=SYMBOLS['D_800CC2D0'],alias=0);initial=g.fixture(c);home=STACK+c.phase-128
        for p,n in EXTRA:
            for i in range(n):initial.setdefault(p+i,0xA5)
        a=actor_address(c);link=0 if route==5 else 0xD0000
        put(initial,a+0x31C,link);put(initial,a+0x318,record_address(c)if spawn else 0)
        initial[a+0x127]=255 if route in(4,5)else(0x80+c.seed)&255
        if link:initial[link+0x78]=(1 if route==0 else 0);initial[link+0x19B]=(4,7,3)[route%3]
        initial[0x800BE616]=int(route in(1,2));initial[0x800D18A8]=int(route in(1,3))
        put(initial,0x800D154C,0xB1234567);initial[0x800C3E78]=0xE7
        connected={ENTRY+4*i:w for i,w in enumerate(child)}
        connected.update({p+4*i:w for p,ws in HELPERS.items()for i,w in enumerate(ws)})
        FactoryOracle.__init__(self,PARENT_WORDS if override is None else override,initial,c,entry=PARENT,s=SYMBOLS,
          arguments=(a,U(0x12348001+c.seed*0x80000001),U(0x92340001+c.seed)),connected=connected)
        self.c=c;self.heading=heading;self.route=route;self.spawn=spawn;self.active=None;self.children=[];self.parent_obs=[]
        self.memory=PublicMemory(self.memory,c);self.initial=dict(self.memory);self.before_f=self.f[:]
        self.code=BoundaryCode(self.code,self);self.parent_home=home;self.packet=None
    def record_call(self,t):
        if t==ENTRY:
            args=tuple(map(U,self.arguments(3)));home=self.r[29]
            assert self.active is None and self.spawn and args==(record_address(self.c),actor_address(self.c),home+0x6C),('Caller delay args',args)
            with patch.object(g,'position_address',return_value=args[2]):expected=g.reference(self.memory,self.c)
            self.calls.append((t,args));self.events.append(('CALL',t,args))
            self.active=dict(return_pc=self.r[31],home=home,wanted=expected,start=len(self.calls),obs=len(self.observations),
              gp=self.r[:],fp=self.f[:],frame=data(self.memory,home+0x10,0x80))
        elif self.active is not None:super().record_call(t)
        else:
            assert t in P_COUNTS,('Unqualified parent leaf',hex(t));args=tuple(map(U,self.arguments(P_COUNTS[t])))
            self.calls.append((t,args));self.events.append(('CALL',t,args));self.parent_obs.append((t,args,self.memory.snapshot()))
    def hook(self,t):
        if self.active is not None:return super().hook(t)
        args=self.calls[-1][1];a=actor_address(self.c);h=self.parent_home
        if t==PLACEMENT:
            assert args==(self.memory[a+0x127],U(0x12348001+self.c.seed*0x80000001),self.memory[0x800D18A8],
              h+0x78,h+0x6C,h+0x6B,h+0x6A,h+0x60,h+0x64,U(0x92340001+self.c.seed),0),('Placement ABI',args)
            for j,value in enumerate((-32768,32767,(self.c.seed*7919&65535)-32768)):put(self.memory,args[3]+2*j,value,2)
            for j,value in enumerate(xyz(self.c.seed,1.25)):put(self.memory,args[4]+4*j,value)
            self.memory[args[5]]=self.heading;self.memory[args[6]]=(self.c.seed*73)&255
            put(self.memory,args[7],0x12345678);put(self.memory,args[8],0xA5C30000|self.c.seed)
        elif t==ACTOR_UPDATE:
            assert args==(a,0x44480000,1)
            assert read(self.memory,0x800D154C)==a and self.memory[0x800C3E78]==self.c.slot
        elif t==LINK_UPDATE:assert args==(a,0xD0114,0xD0116,0xD0118)
        elif t==MULTI_UPDATE:assert args==(a,self.c.slot)
        elif t==PACKET:
            assert args==(h+0x50,4)and read(self.memory,args[0])==a and self.memory[args[0]+4]==self.memory[a+0x3B]
            self.packet=(args,data(self.memory,args[0],8))
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        self.poison()
    def root_return(self):
        a=self.active;expected,calls,obs=a['wanted'];self.memory.validate_view();expected.validate_view()
        assert self.memory.public_bytes==expected.public_bytes,'Child complete public state'
        assert self.calls[a['start']:]==calls and self.observations[a['obs']:]==obs,'Child reference calls/state'
        assert data(self.memory,a['home']+0x10,0x80)==a['frame'],'Parent live frame'
        assert self.r[16:24]==a['gp'][16:24]and self.r[26:]==a['gp'][26:]
        assert self.f[20:]==a['fp'][20:]
        self.children.append((calls,obs));self.active=None;self.poison()
    def verify_parent(self):
        self.memory.validate_view();assert self.active is None and len(self.children)==int(self.spawn)and self.packet
        assert read(self.memory,0x800D154C)==0xB1234567 and self.memory[0x800C3E78]==0xE7
        angle=(self.heading*360)//256
        if angle>180:angle-=360
        assert read(self.memory,actor_address(self.c)+0xB8)==bits(float(angle))
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]
        assert self.f[20:]==self.before_f[20:]
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.parent_obs,m.children,m.packet)
def main():
    dest=O/'caller-v22.json';assert not dest.exists()
    assert json.loads((O/'guest-v20.json').read_bytes())['passed']and json.loads((O/'native-v21.json').read_bytes())['passed']
    programs=streams();coverage=set();root=set();entries=cases=0
    for heading in range(256):
        c=Case(slot=heading&3,cursor=(0,18,19)[heading%3],gate=heading%4,mutation=(0,1,2,15)[heading%4],phase=8*(heading&1),seed=heading)
        for spawn in(True,False):
            models=[Parent(ws,c,heading,heading%6,spawn).run()for ws in programs]
            for m in models:m.verify_parent();coverage|={p for p in m.visits if PARENT<=p<PARENT+736};root|={p for p in m.visits if ENTRY<=p<ENTRY+580}
            assert state(models[0])==state(models[1]),('Complete parent state',heading,spawn)
            cases+=1;entries+=int(spawn)*2
        if(heading+1)%64==0:print(json.dumps(dict(parent_headings=heading+1)),flush=True)
    # Exactly one likely-delay instruction requires a second wrap. It cannot
    # execute for the full u8 domain: floor(255*360/256)=358; one subtract
    # leaves at most -2. No external service runs between the comparisons.
    impossible=0x150855F4;missing=set(range(PARENT,PARENT+736,4))-coverage
    assert missing=={impossible},[hex(p)for p in missing]
    assert max((h*360)//256 for h in range(256))==358
    assert all(((h*360)//256)-360<=-2 for h in range(256)if(h*360)//256>180)
    assert len(root)==145
    controls=[];c=Case(slot=2,cursor=19,gate=0,seed=31)
    for name,index,value in(('wrong-position-delay-home',172,0x27A60068),('wrong-actor-argument',169,0x26050004),
      ('wrong-record-pointer',168,0x8E04031C)):
        bad=list(PARENT_WORDS);assert bad[index]!=value;bad[index]=value
        try:m=Parent(programs[1],c,255,0,True,tuple(bad)).run();m.verify_parent()
        except(AssertionError,KeyError):controls.append(name)
        else:raise AssertionError(('Ineffective parent control',name))
    result=dict(passed=True,cases=cases,executions=cases*2,child_entries=entries,complete_parent_words=184,parent_words_visited=len(coverage),
      infeasible_word=hex(impossible),entire_ubyte_heading_domain_proves_second_wrap_unreachable=True,root_words_visited=len(root),
      GP_delay_arguments_all_child_calls_pre_call_state_and_final_public_bytes_checked=True,all_parent_live_frames_and_saved_registers_preserved=True,
      dead_volatile_GP_FP_HILO_RA_poisoned_before_parent_continuation=True,all_child_and_no_child_routes_and_six_link_modes=True,
      effective_parent_controls=controls,parent_services='explicit bounded GP providers',source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
