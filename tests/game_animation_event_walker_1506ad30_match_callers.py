"""Complete three retail parents with actual original/raw/normalized walkers.

Every child entrance is independently checked against the walker reference.
Other caller services are explicit bounded provider models; placement retains
its already qualified literal camera/query/queue/event closure.
"""
from tools.tests.game_animation_event_walker_1506ad30_match_guest import *
import tools.tests.game_animation_event_walker_1506ad30_match_guest as g
import os
os.environ['CBFD_ACTOR_PLACEMENT_15085430_OUT']=str(ARTIFACTS.parent/'game-next-function-15085430-n297-private')
import tools.tests.game_actor_placement_15085430_match_guest as p
from dataclasses import replace
from unittest.mock import patch
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
VOL=(1,2,3,*range(4,16),24,25,31)
PARENTS=(('func_1505B9C4',0x1505B9C4,104),('func_1507BDB0',0x1507BDB0,56),('func_15085430',0x15085430,128))
PWORDS={n:struct.unpack('>'+str((O/'inventory-v1'/(n+'.bin')).stat().st_size//4)+'I',(O/'inventory-v1'/(n+'.bin')).read_bytes())for n,_,_ in PARENTS}
g.EA,g.EB,g.SA,g.SB=0x110000,0x112000,0x130000,0x132000
DESC_A,DESC_B=0x150000,0x152000;TIMELINE_CALLBACK=0x18010000
original_effect=g.effect
REGISTERED={int(r['target'],0)for r in SLOTS[:165]if int(r['target'],0)}
image=(B/'conker/build/conker.us.elf').read_bytes();CONSTANTS={}
for n,size in(('D_80086694',16),('D_80099518',4)):
    a=SYMBOLS[n];at=elf_slot_offset(image,a,size);CONSTANTS.update({a+i:v for i,v in enumerate(image[at:at+size])})
DISPATCH={read(CONSTANTS,SYMBOLS['D_80086694']+4*i)for i in range(4)};assert all(0x15000000<=v<0x15200000 for v in DISPATCH)
def root_effect(m,c,ordinal):
    original_effect(m,c,ordinal)
    # Parent arithmetic uses finite returned frames. Full payload/return bit
    # domains, including sNaNs, already have separate guest/native coverage.
    if c.mutation&16:put(m,SYMBOLS['D_800D1878'],bits((0.,1.25,6.25,-1.)[(c.seed+ordinal)%4]))
def add_backing(m,base,n,seed):
    for i in range(n):m.setdefault(base+i,((base+i)*29+seed*11+90)&255)
def fixture_parent(c,index):
    m=p.fixture(c);seed=c.seed;parent_actor=p.actor(c)
    for base,n in[(g.EA-16,3104),(g.EB-16,3104),(g.SA-16,96),(g.SB-16,96),(DESC_A-16,208),(DESC_B-16,208),
      (TABLE,1024),(FILTER,9),(SYMBOLS['D_800C35EA'],4),(SYMBOLS['D_800C365E'],4),
      (SYMBOLS['D_800BE9A4'],4),(SYMBOLS['D_800BE9E4'],4),(SYMBOLS['D_800BEA0C'],1),(SYMBOLS['D_80086694'],16),
      (SYMBOLS['D_80099518'],4),(SYMBOLS['D_800CC270'],12)]+[(SYMBOLS[n],k)for n,k in GLOBAL_FIELDS]:add_backing(m,base,n,seed)
    m.update(CONSTANTS);m.update({TABLE+i:v for i,v in enumerate(TABLE_BYTES)});m.update({FILTER+i:v for i,v in enumerate(FILTER_BYTES)})
    for base in(g.EA,g.EB):
        for j in range(256):
            put(m,base+12*j,bits(float(j)if j<4 else 1000.));m[base+12*j+7]=(105,41,1,0)[(seed+j)%4];put(m,base+12*j+8,PATTERNS[(seed+j)%len(PATTERNS)])
    for a in range(SYMBOLS['D_800CC2D0'],SYMBOLS['D_800CC2D0']+26*812,812):
        m[a+5]=4 if seed%23==0 else 0;put(m,a+0xB4,bits(0.));m[a+0x138]=0
        put(m,a+0x1C4,g.EA);put(m,a+0x2D0,g.SA);put(m,a+0x31C,p.LINK_A)
        m[a+0x65]=0;put(m,a+0xF4,0);put(m,a+0xF8,0)
    for state in(g.SA,g.SB):
        put(m,state, TIMELINE_CALLBACK if seed&1 else 0);put(m,state+4,0x8000 if seed&2 else 0,2)
        for off,value in((8,(0.,8.,9.,10.)[(seed//4)%4]),(0x10,-1. if seed&16 else 1.),(0x18,10.),(0x20,1.)):put(m,state+off,bits(value))
        put(m,state+0x28,0 if seed%29==0 else 0x12345678+(state==g.SB));put(m,state+0x3A,(0,1,0xFFFF,0x8000)[seed%4],2);put(m,state+0x3C,(0,1,32767,0xFFFF)[(seed//2)%4],2)
    for j in range(4):m[SYMBOLS['D_800C35EA']+j]=(0,1,255,0)[(seed+j)%4];m[SYMBOLS['D_800C365E']+j]=(1,0,0,255)[(seed+2*j)%4]
    put(m,SYMBOLS['D_800BE9A4'],bits((0.5,1.,2.,3.)[(seed//3)%4]));put(m,SYMBOLS['D_800BE9E4'],(0,1,0xFFFFFFFF,0x80000000)[seed%4]);m[SYMBOLS['D_800BEA0C']]=int(seed%17==0)
    m[parent_actor+0x1FD]=(0,1,127,255)[seed%4];put(m,parent_actor+0xF4,(0,2,4,8,10)[seed%5]);put(m,parent_actor,1 if seed%13 else 0)
    for base in(DESC_A,DESC_B):
        for j in range(4):
            r=base+40*j
            for k in range(40):m[r+k]=0
            m[r]=((1,39,5,127)[seed%4]|(0x80 if base==DESC_B and seed&1 else 0))
            put(m,r+4,0 if seed%3 else 0xFF020133);m[r+8]=seed%4;m[r+15]=(seed*13)&127;m[r+16]=seed&255
            put(m,r+0x1C,bits(4.5));m[r+0x20]=seed&255;m[r+0x22]=seed&255;put(m,r+0x24,(seed*73)&0x7FF,2)
    m[parent_actor+0x104]=seed&1;m[parent_actor+0x23B]=0;put(m,parent_actor+0x20,bits(40. if seed&1 else -1.));put(m,parent_actor+0x28,bits(2.))
    m[p.LINK_A+0x4E]=2 if seed&1 else 3;m[p.LINK_A+0x98]=seed&1;m[p.LINK_A+0x95]=255;m[p.LINK_A+0x6B]=255
    m[SYMBOLS['D_800BE616']]=seed&1
    leader=SYMBOLS['D_800CC2D0']+((c.slot+1)%26)*812
    m[leader+0x124]=(seed%26)+1
    if seed>=256:
        variant=seed-256
        if index==0:
            put(m,parent_actor,1);m[parent_actor+0x65]=(variant%26)+1;m[parent_actor+0x1CA]=4
            carried=SYMBOLS['D_800CC2D0']+(variant%26)*812
            m[carried+4]=(0x8A,0x23,0x0C,1)[(variant//8)%4]
            put(m,parent_actor+0x20,bits(40. if variant&1 else -1.))
        if index==1:
            put(m,g.SA+8,bits((0.,8.,9.,10.)[variant%4]));put(m,g.SA+0x10,bits((-1.,0.,1.)[(variant//4)%3]))
            put(m,g.SA+4,0x8000 if variant&16 else 0,2);put(m,g.SA,TIMELINE_CALLBACK if variant&32 else 0)
            put(m,g.SA+0x28,0x12345678);put(m,parent_actor+0xF4,(0,2,4,8,10)[(variant//64)%5])
            m[parent_actor+0x1FD]=0 if variant&64 else 255
            put(m,SYMBOLS['D_800BE9A4'],bits(1.));m[SYMBOLS['D_800BEA0C']]=0
            for j in range(4):m[SYMBOLS['D_800C35EA']+j]=0;m[SYMBOLS['D_800C365E']+j]=1

    if seed>=256 and index==0:m[SYMBOLS['D_800BE616']]=((seed-256)//4)&1
    if index==2:
        # Preserve the placement/camera fixture's bounded gates and setup values.
        level,status=p.child.gate_values(seed&3);put(m,SYMBOLS['D_800BE9F0'],level);m[SYMBOLS['D_800C35EA']]=status
    return m
class BoundaryCode(TrackedCode):
    def __getitem__(self,address):
        if self.owner.active_root is not None and address==self.owner.active_root['return_pc']:self.owner.root_return()
        return super().__getitem__(address)
class Parent(p.Machine):
    def __init__(self,child,c,index,override=None):
        name,entry,frame=PARENTS[index];self.parent=index;self.parent_c=c;self.parent_frame=frame;self.parent_actor=p.actor(c);self.active_root=None
        self.root_entries=0;self.boundaries=[];self.callback_observations=[];self.caller_trace=[];self.root_frames=[];self.timeline_callbacks=0;self.root_sites=[];self.live_results=[]
        initial=fixture_parent(c,index);connected={g.ENTRY+4*i:w for i,w in enumerate(child)} if hasattr(g,'ENTRY')else{0x1506AD30+4*i:w for i,w in enumerate(child)}
        if index==2:connected.update({base+4*i:w for base,words in p.CONNECTED.items()for i,w in enumerate(words)})
        assert not REGISTERED&set(connected),'The child callback contract must stay opaque'
        args=(SYMBOLS['D_800CC2D0']+((c.slot+1)%26)*812,self.parent_actor,DESC_A,DESC_B,c.seed%4,(c.seed%26)+1,c.seed&7)if index==0 else(g.SA,bits((0.5,1.,2.)[c.seed%3]),self.parent_actor if c.seed%31 else 0,c.seed%4)if index==1 else(self.parent_actor,U(c.mode),U(c.flag))
        FactoryOracle.__init__(self,PWORDS[name]if override is None else override,initial,c,entry=entry,s=SYMBOLS,arguments=args,connected=connected)
        self.c=c;self.memory=p.child.PublicMemory(self.memory,c);self.initial=dict(self.memory);self.before_f=self.f[:]
        self.private_state={};self.child_case=None;self.packets=[];self.code=BoundaryCode(self.code,self)
    def get(self,address,n):
        v=super().get(address,n)
        if self.own_instruction and self.active_root is None:self.caller_trace.append(('R',address,n,v))
        return v
    def put(self,address,v,n):
        super().put(address,v,n)
        if self.recording and self.own_instruction and self.active_root is None:self.caller_trace.append(('W',address,n,v&((1<<(8*n))-1)))
    def record_call(self,target):
        if target==0x1506AD30:
            args=tuple(map(U,self.arguments(3)));expected_actor=read(self.memory,SYMBOLS['D_800D154C'])if self.parent==1 else self.parent_actor
            assert args[0]==expected_actor and args[2]==int(self.parent!=1),('Caller GP actor/mode',self.parent,args)
            assert self.r[29]==STACK+self.parent_c.phase-self.parent_frame
            if self.parent!=1:assert args[1]==0x44480000
            else:
                expected=read(self.memory,self.r[29]+0x34)if self.r[31]==0x1507BF14 else read(self.memory,g.SA+8)
                assert args[1]==expected,('Caller float/delay home',self.parent,args,hex(expected))
            case=g.Case(self.parent_c.seed,args[2],mutation=(self.parent_c.seed*7)&127,phase=self.r[29]-STACK)
            g.PUBLIC=tuple(self.memory.addresses);g.ACTOR=args[0]
            with patch.object(g,'limit',return_value=args[1]),patch.object(g,'effect',root_effect):wanted=g.reference(self.memory,case)
            self.calls.append((target,args));self.events.append(('CALL',target,args));self.root_entries+=1;self.root_frames.append(args[1]);self.root_sites.append(self.r[31]-8)
            self.active_root=dict(return_pc=self.r[31],home=self.r[29],case=case,wanted=wanted,start=len(self.calls),obs=len(self.observations),gp=self.r[:],fp=self.f[:],frame=p.data(self.memory,self.r[29]+16,self.parent_frame+16))
        elif self.active_root is not None:
            assert target in REGISTERED,('Unknown child provider',hex(target));self.calls.append((target,()));self.events.append(('CALL',target,()))
            self.observations.append((target,(),self.memory.snapshot()))
        elif self.parent==2:p.Machine.record_call(self,target)
        else:
            allowed=({0x1505A630,0x151AE264,0x151E5FF4,0x15169070,0x1506E46C,0x10010630,0x1505E7CC,0x1505E874}|DISPATCH)if self.parent==0 else{TIMELINE_CALLBACK}
            assert target in allowed,('Unqualified parent provider',self.parent,hex(target))
            # Full register boundaries are retained without inventing formal
            # arguments from temporary GP/FP values at unknown parent services.
            boundary=(tuple(self.r[4:8]),tuple(self.f[12:16]));self.calls.append((target,boundary));self.events.append(('CALL',target,boundary));self.observations.append((target,boundary,self.memory.snapshot()))
    def hook(self,target):
        if self.active_root is not None:
            a=self.active_root;ordinal=len(self.calls)-a['start'];root_effect(self.memory,a['case'],ordinal)
            for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
            self.poison();return
        if self.parent==2:return p.Machine.hook(self,target)
        c=self.parent_c;result=None
        if self.parent==1:
            assert target==TIMELINE_CALLBACK;self.timeline_callbacks+=1
            if c.seed&1:put(self.memory,g.SA+0x28,read(self.memory,g.SA+0x28)^0x80000001);put(self.memory,g.SA+8,bits(4.5))
            if c.seed&2:put(self.memory,g.SA+0x18,bits(20.));put(self.memory,g.SA+0x10,bits(-1.))
            if c.seed&4:put(self.memory,SYMBOLS['D_800D154C'],SYMBOLS['D_800CC2D0']+((c.slot+1)%26)*812)
        elif target==0x1505A630:result=(0x8001+c.seed)&65535
        elif target==0x151AE264:self.memory[self.parent_actor+0x137]=c.seed&255
        elif target in DISPATCH:
            assert self.r[6]==self.r[29]+0x67;self.memory[self.r[6]]=(c.seed*3)&127
        elif target==0x1506E46C:result=(c.seed//3)&1
        elif target==0x1505E7CC:result=(c.seed*17)&255
        elif target==0x15169070:
            assert (self.r[4],self.r[5],self.r[7])==(0,0x68,2);self.packets.append(p.data(self.memory,self.r[6],5))
        elif target in(0x151E5FF4,0x10010630,0x1505E874):pass
        else:raise AssertionError(('Unmodeled parent service',hex(target)))
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        self.poison()
        if result is not None:self.r[2]=result
    def poison(self,keep_f0=False):
        f0=self.f[0]
        for r in VOL:self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xA5000010,0xA5000011,True
        if keep_f0:self.f[0]=f0
    def root_return(self):
        a=self.active_root;expected,calls,obs,answer=a['wanted'];self.memory.validate_view()
        assert self.memory.public_bytes==expected.values,('Connected child public state',self.parent,self.parent_c.seed)
        assert self.calls[a['start']:]==[(t,())for t in calls]
        assert self.observations[a['obs']:]==[(t,(),bytes.fromhex(snapshot))for t,snapshot in zip(calls,obs)]
        assert self.f[0]==answer,('Connected child float result',self.parent)
        assert p.data(self.memory,a['home']+16,self.parent_frame+16)==a['frame'],'Live caller frame'
        assert self.r[16:24]==a['gp'][16:24]and self.r[26:]==a['gp'][26:]and self.f[20:]==a['fp'][20:],'Saved child boundary'
        self.boundaries.append((tuple(calls),tuple(obs),answer));self.live_results.append((a['return_pc']-8,answer));keep=self.parent==1 and a['return_pc']==0x1507BF14
        self.active_root=None;g.ACTOR=self.parent_actor;self.poison(keep)
    def verify(self):
        self.memory.validate_view();assert self.active_root is None
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]and self.f[20:]==self.before_f[20:]
        if self.parent==2:assert self.root_entries==1
        if self.parent==0:assert self.root_entries==int(self.parent_c.seed>=256 or self.parent_c.seed%13!=0)
def observables(m):return (dict(m.memory),m.r,m.f,m.calls,m.observations,m.caller_trace,m.hi,m.lo,m.condition,m.packets,m.boundaries)
def main():
    dest=O/'callers-v59.json';assert not dest.exists();assert json.loads((O/'transfer-v52.json').read_bytes())['passed']
    from collections import Counter
    site_counts=Counter();live_values=set()
    programs=streams();coverage=[set()for _ in PARENTS];root_coverage=[set(),set(),set()];cases=0;entries=[0,0,0];max_entries=[0,0,0];callbacks=[0,0,0]
    for seed in range(512):
        c=p.Case(seed=seed,slot=seed%26,view=seed%4,heading=seed&255,moving=(seed*73)&255,route=seed%5,camera=bool(seed&1),mutation=0,phase=(seed&1)*8,mode=(0,1,0xFFFFFFFF,0x80000000)[seed%4],flag=seed&1)
        for index,(name,entry,_)in enumerate(PARENTS):
            models=[]
            for j,ws in enumerate(programs):
                m=Parent(ws,c,index).run();m.verify();models.append(m);coverage[index]|={a for a in m.visits if entry<=a<entry+len(PWORDS[name])*4};root_coverage[j]|={a for a in m.visits if 0x1506AD30<=a<0x1506AF74}
            assert observables(models[0])==observables(models[1])==observables(models[2]),('Complete caller observational state',index,seed)
            assert (models[0].memory,models[0].trace,models[0].events)==(models[2].memory,models[2].trace,models[2].events),'Literal original/normalized full state'
            site_counts.update(models[0].root_sites);live_values.update(v!=0 for site,v in models[0].live_results if site==0x1507BF0C)
            entries[index]+=models[0].root_entries;max_entries[index]=max(max_entries[index],models[0].root_entries);callbacks[index]+=models[0].timeline_callbacks;cases+=1
        if seed%32==0:print(json.dumps(dict(completed_seeds=seed+1,caller_cases=cases)),flush=True)
    assert set(site_counts)=={0x1505BC00,0x1507BF0C,0x1507C208,0x150854D8}and live_values=={False,True}
    result=dict(valid_parent_actor_pointer_domains=True,additional_independent_timeline_and_carried_actor_routes=True,root_site_counts={hex(k):v for k,v in site_counts.items()},first_timeline_zero_and_nonzero_FP0_asserted=True,passed=True,cases=cases,executions=cases*3,complete_original_callers=[n for n,_,_ in PARENTS],original_lengths=[len(PWORDS[n])for n,_,_ in PARENTS],
      caller_words_visited=list(map(len,coverage)),root_words_visited=list(map(len,root_coverage)),root_entries=entries,max_entries_per_parent=max_entries,timeline_callbacks=callbacks,
      all_child_entrances_reference_verified=True,live_first_timeline_FP0_retained=True,dead_GP_FP_HILO_RA_poisoned_before_continuation=True,
      caller_private_frames_saved_GP_FP_and_complete_public_bytes_equal=True,raw_caller_observables_equal_and_original_normalized_full_machine_state_equal=True,
      placement_literal_camera_query_queue_event_closure_retained=True,parent_services_explicit_bounded_contracts_not_transitive_gameplay=True,
      source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
