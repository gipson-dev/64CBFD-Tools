"""Execute all three complete original callers with a literal placement closure."""
from tools.tests.game_actor_placement_15085430_match_guest import *
import tools.tests.game_actor_placement_15085430_match_guest as g
from dataclasses import replace
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
PARENTS=(('func_150054C4',0x150054C4,40),('func_1507D1D8',0x1507D1D8,72),('func_15172D28',0x15172D28,24))
COUNTS={0x100226F0:2,0x151239CC:2,0x15124B18:1,0x15124AB4:1,0x15125394:1,0x1512D66C:1,0x151298C0:2,
 0x1512D6F0:1,0x15125924:1,0x15005A60:2,0x150859AC:2,0x150ADA20:0,0x15085710:3,0x15060F28:2,
 0x15082A44:5,0x150054C4:4,0x15181DC8:1,0x1517EE40:6,0x1507D158:5,0x15088D58:1}
EXTRA_GLOBALS=(('D_800BE624',4),('D_800B0DF0',4),('D_800BE2B0',16),('D_80089520',4),('D_800C3671',1),
 ('D_80089524',16),('D_80089534',16),('D_800959E0',4),('D_800959E4',4),('D_800959E8',4),('D_800959EC',4),
 ('D_800D20FC',4),('D_80082FA0',4),('D_8008726C',1),('D_800BE9B4',1))
LEVEL=0xC0000;TABLE=0xD0000
# All caller and nested frames share one private region. It does not overlap
# the explicit public backing, and avoids reclassifying an outer home as public.
child.private=lambda c,p:STACK-16384<=p<STACK+4096

def caller_words(name):return program(O/('inventory-v1/'+name+'.bin'))
ZERO_PATH=O/'guest-inputs-v32/bzero.bin'
ZERO_WORDS=program(ZERO_PATH)
rom=(R/'conker/conker.us.bin').read_bytes();assert ZERO_PATH.read_bytes()==rom[0x226F0:0x22790]
CONSTANTS={};image=(B/'conker/build/conker.us.elf').read_bytes()
for n in('D_800959E0','D_800959E4','D_800959E8','D_800959EC'):
    at=elf_slot_offset(image,SYMBOLS[n],4);CONSTANTS.update({SYMBOLS[n]+i:v for i,v in enumerate(image[at:at+4])})

def fixture_parent(c,parent):
    m=fixture(c)
    for p,n in[(SYMBOLS[k]-16,size+32)for k,size in EXTRA_GLOBALS]+[(LEVEL-32,256),(TABLE-32,26*48+64)]:
        for i in range(n):m.setdefault(p+i,((p+i)*29+c.seed*11+90)&255)
    for i in range(26):
        a=SYMBOLS['D_800CC2D0']+i*812;put(m,a+0x31C,LINK_A);put(m,a+0x318,view(c)if c.camera else 0)
    put(m,SYMBOLS['D_800BE624'],216);put(m,SYMBOLS['D_800B0DF0'],LEVEL);put(m,LEVEL+2,c.seed&65535,2);m[LEVEL+0xE]=c.seed&1
    put(m,SYMBOLS['D_800D20FC'],TABLE);put(m,SYMBOLS['D_80082FA0'],0xFFFFFFFF);m[SYMBOLS['D_8008726C']]=c.seed&255
    m[SYMBOLS['D_800BE9B4']]=c.seed&1;m[LINK_A+0x11B]=c.seed&255
    for i in range(4):put(m,SYMBOLS['D_800BE2B0']+4*i,0xE0000+i*0x100)
    m.update(CONSTANTS)
    # Keep parent-side arithmetic finite; copied child payload patterns retain
    # their separate full-domain qualification in guest/native receipts.
    if parent==1:put(m,SYMBOLS['D_800BE9F0'],0x2B if c.seed%3==0 else 0)
    return m

class BoundaryCode(TrackedCode):
    def __getitem__(self,p):
        if self.owner.active is not None and p==self.owner.active['return_pc']:self.owner.root_return()
        return super().__getitem__(p)

class Parent(Machine):
    def __init__(self,root,c,index,override=None):
        name,entry,frame=PARENTS[index];self.parent=index;self.parent_c=c;self.frame=frame;self.active=None;self.root_entries=0;self.boundaries=[]
        initial=fixture_parent(c,index);connected={p+4*i:w for p,ws in CONNECTED.items()for i,w in enumerate(ws)}
        connected.update({ENTRY+4*i:w for i,w in enumerate(root)});connected.update({0x100226F0+4*i:w for i,w in enumerate(ZERO_WORDS)})
        args=(view(c),c.slot,0x8001,U(c.mode))if index==0 else((actor(c),)if index==1 else(actor(c),U(c.mode)))
        FactoryOracle.__init__(self,caller_words(name)if override is None else override,initial,c,entry=entry,s=SYMBOLS,arguments=args,connected=connected)
        self.c=c;self.memory=child.PublicMemory(self.memory,c);self.initial=dict(self.memory);self.before_f=self.f[:]
        self.private_state={};self.child_case=None;self.packets=[];self.code=BoundaryCode(self.code,self)
    def poison(self):
        for r in VOL:self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xA5000010,0xA5000011,True
    def record_call(self,t):
        if t==ENTRY:
            args=tuple(map(U,self.arguments(3)));expected_flag=int(self.parent==2)
            expected_mode=U(self.parent_c.mode)
            if self.parent==1:
                byte=self.initial[LINK_A+0x11B]if self.initial[SYMBOLS['D_800BE616']]else 255
                expected_mode=U((byte^128)-128)
            assert args==(actor(self.parent_c),expected_mode,expected_flag),('Original caller GP/delay boundary',self.parent,args)
            assert self.r[29]==STACK+self.parent_c.phase-self.frame
            self.c=replace(self.parent_c,phase=self.parent_c.phase-self.frame,mode=args[1],flag=args[2]);self.private_state={};self.child_case=None
            wanted=reference(self.memory,self.c);home=self.r[29]
            self.calls.append((t,args));self.events.append(('CALL',t,args));self.root_entries+=1
            self.active=dict(return_pc=self.r[31],home=home,wanted=wanted,start=len(self.calls),obs=len(self.observations),packets=len(self.packets),
              gp=self.r[:],fp=self.f[:],frame=data(self.memory,home+16,self.frame+16))
        elif self.active is not None:Machine.record_call(self,t)
        else:
            assert t in COUNTS,('Unqualified caller provider',self.parent,hex(t));args=tuple(map(U,self.arguments(COUNTS[t])))
            self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append((t,args,self.memory.snapshot()))
    def hook(self,t):
        if self.active is not None:return Machine.hook(self,t)
        assert t!=0x100226F0,'Literal original bzero must execute'
        args=self.calls[-1][1];c=self.parent_c;r=view(c);seed=c.seed;result=None
        if t==0x151239CC:
            assert args==(r,args[1])and 0<=args[1]<21;put(self.memory,r+0x1B6+2*args[1],0x8000+seed+args[1],2)
        elif t==0x15124B18:
            assert args==(r,)
            for j,v in enumerate(child.xyz(seed,23.5)):put(self.memory,r+0x2A4+4*j,v)
            put(self.memory,r+0x3A0,bits(1.25));put(self.memory,r+0x5F0,0x10203040+seed)
        elif t==0x150859AC:result=(0,17,28,32)[seed%4]
        elif t==0x150ADA20:result=seed&15
        elif t==0x15082A44:
            assert args==(TABLE+c.slot*48,c.slot,0,0,0)
        elif t==0x15060F28:assert args==(actor(c),0)
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        self.poison()
        if result is not None:self.r[2]=result
    def root_return(self):
        a=self.active;expected,calls,obs,packets=a['wanted'];self.memory.validate_view();expected.validate_view()
        assert self.memory.public_bytes==expected.public_bytes,('Connected root public result',self.parent)
        assert self.calls[a['start']:]==calls and self.observations[a['obs']:]==obs,('Connected root ABI and snapshots',self.parent)
        assert self.packets[a['packets']:]==packets
        assert data(self.memory,a['home']+16,self.frame+16)==a['frame'],'Caller live frame'
        assert self.r[16:24]==a['gp'][16:24]and self.r[26:]==a['gp'][26:]and self.f[20:]==a['fp'][20:]
        self.boundaries.append((calls,obs,packets));self.active=None;self.c=self.parent_c;self.poison()
    def verify_parent(self):
        self.memory.validate_view();assert self.active is None and self.root_entries==1
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]and self.f[20:]==self.before_f[20:]

def full_state(m):return(m.memory,m.r,m.f,m.calls,m.observations,m.trace,m.events,m.hi,m.lo,m.condition,m.packets,m.boundaries)

def main():
    dest=O/'callers-v29.json';assert not dest.exists();assert json.loads((O/'native-v31.json').read_bytes())['passed']
    original,_,normal=streams();coverage=[set()for _ in PARENTS];root=set();cases=0
    for seed in (0,1,2,3,15,31,63,64,65,126,127,128,129,179,180,181,254,255):
        for index,(name,entry,frame)in enumerate(PARENTS):
            c=Case(seed,seed%4,(seed//3)%4,seed,(seed*73)&255,seed%5,not(seed&1),(0,1,2,4,8,15)[seed%6],8*(seed&1),
              (0,1,0xFFFFFFFF,0x80000000,0x7FFFFFFF,0x12348001)[seed%6],0)
            models=[Parent(ws,c,index).run()for ws in(original,normal)]
            for m in models:
                m.verify_parent();coverage[index]|={p for p in m.visits if entry<=p<entry+len(caller_words(name))*4};root|={p for p in m.visits if ENTRY<=p<ENTRY+736}
            assert full_state(models[0])==full_state(models[1]),('Full literal caller state',index,seed);cases+=1
        if(seed+1)%32==0:print(json.dumps(dict(caller_seeds=seed+1)),flush=True)
    controls=[];c=Case(31,2,1,255,129,3,True,15,8,0x92348001,0)
    for name,parent,index,value in(('wrong-mode-delay-home',0,157,0x8FA50030),('wrong-zero-flag-delay',1,145,0x24060001),('wrong-saved-actor-home',2,4,0xAFA50018)):
        words=list(caller_words(PARENTS[parent][0]));assert words[index]!=value;words[index]=value
        try:m=Parent(normal,c,parent,tuple(words)).run();m.verify_parent()
        except(AssertionError,KeyError):controls.append(name)
        else:raise AssertionError(('Ineffective caller control',name))
    result=dict(passed=True,cases=cases,executions=cases*2,complete_original_callers=[n for n,_,_ in PARENTS],
      complete_original_caller_lengths=[len(caller_words(n))for n,_,_ in PARENTS],caller_words_visited=list(map(len,coverage)),root_words_visited=len(root),
      literal_root_camera_query_queue_packet_and_SDK_bzero=True,all_root_entrances_independent_reference_checked=True,
      GP_delay_arguments_private_frame_saved_GP_FP_pre_call_state_and_final_public_bytes=True,dead_GP_FP_HILO_RA_poisoned_before_continuation=True,
      full_original_normalized_caller_machine_states_equal=True,fresh_selected_caller_seeds=18,full_private_256_seed_receipt_reused=True,
      caller_pre_root_services='explicit bounded providers; transitive gameplay not claimed',effective_controls=controls,
      source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
