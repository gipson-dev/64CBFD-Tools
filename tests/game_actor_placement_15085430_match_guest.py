"""Independent placement reference and literal child/query/queue/event closure."""
from tools.experiments.game_actor_placement_15085430_match import *
from dataclasses import dataclass
from types import SimpleNamespace
import math
import tools.tests.game_actor_placement_15085430_match_child as child
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x15085430;PLACEMENT=0x15084D70;UPDATE=0x1506AD30;LINK=0x1507C3E0;MULTI=0x1505D6F0
CHILD=0x15005818;PACKET=0x15169040;NODE=0x15169070
VIEWS=0x30000;LINK_A,LINK_B=0x80000,0x82000;U=lambda n:n&0xFFFFFFFF
VOL=(1,2,3,*range(4,16),24,25,31);PUBLIC_GLOBALS=child.GLOBALS+(('D_800D154C',4),('D_800C3E78',1),('D_800D18A8',1),('D_800BE616',1))
SIGNATURES={PLACEMENT:11,UPDATE:3,LINK:4,MULTI:2,CHILD:3,PACKET:2,NODE:4,**child.SIGNATURES}
def data(m,p,n):return bytes(m[p+i]for i in range(n))
@dataclass(frozen=True)
class Case:
    seed:int=0;slot:int=0;view:int=0;heading:int=0;moving:int=0;route:int=0;camera:bool=True
    mutation:int=0;phase:int=0;mode:int=0;flag:int=0
def actor(c):return SYMBOLS['D_800CC2D0']+c.slot*812
def view(c):return VIEWS+c.view*0x9A0
def public_ranges():
    ranges=[(SYMBOLS['D_800CC2D0']-32,26*812+64),(VIEWS-32,4*0x9A0+64),
      (LINK_A-32,0x1AC+64),(LINK_B-32,0x1AC+64),(child.QUEUE_A-32,4*0xB0+64),(child.QUEUE_B-32,4*0xB0+64)]
    ranges +=[(SYMBOLS[n]-16,size+32)for n,size in PUBLIC_GLOBALS]
    out=[]
    for p,n in sorted(ranges):
        end=p+n
        if out and p<=out[-1][1]:out[-1]=(out[-1][0],max(end,out[-1][1]))
        else:out.append((p,end))
    return tuple((p,end-p)for p,end in out)
def fixture(c):
    home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-4096,256)}
    for p,n in public_ranges():
        assert p+n<=home-4096 or p>=home+256
        for i in range(n):m[p+i]=((p+i)*29+c.seed*11+90)&255
    a=actor(c);link=0 if c.route==5 else LINK_A
    put(m,a+0x31C,link);put(m,a+0x318,view(c)if c.camera else 0)
    m[a+0x127]=255 if c.route in(4,5)else(0x80+c.seed)%255
    m[LINK_A+0x78]=m[LINK_B+0x78]=1 if c.route==0 else 0
    m[LINK_A+0x19B]=m[LINK_B+0x19B]=(4,7,3)[c.route%3]
    m[SYMBOLS['D_800BE616']]=int(c.route in(1,2,3));m[SYMBOLS['D_800D18A8']]=int(c.route in(1,3))
    put(m,SYMBOLS['D_800D154C'],U(0xB1234567+c.seed*17));m[SYMBOLS['D_800C3E78']]=c.seed&255
    for slot in range(4):
        r=VIEWS+slot*0x9A0;m[r+0x23D]=slot
        put(m,r+0x37C,child.PATTERNS[(c.seed+slot)&15]);put(m,r+0x5F0,U(0x10203041*c.seed+slot))
        for q in(child.QUEUE_A,child.QUEUE_B):put(m,q+slot*0xB0+0xAC,(0,18,19)[c.seed%3])
    level,status=child.gate_values(c.seed&3);put(m,SYMBOLS['D_800BE9F0'],level);m[SYMBOLS['D_800C35EA']]=status
    put(m,SYMBOLS['D_800959F0'],bits(3.25));put(m,SYMBOLS['D_800DC2B0'],child.QUEUE_A)
    return m
def child_case(c,args):
    r,a,p=args
    return SimpleNamespace(record=r,actor=a,position=p,slot=c.view,gate=c.seed&3,mutation=c.mutation&15,seed=c.seed,phase=c.phase)
def effect(m,c,t,args,private):
    a=actor(c);seed=c.seed
    if t==PLACEMENT:
        assert args[:3]==(m[a+0x127],U(c.mode),m[SYMBOLS['D_800D18A8']])and args[9:]==(U(c.flag),0)
        private['outputs']=args
        for j,v in enumerate((-32768,32767,((seed*7919)&65535)-32768)):put(m,args[3]+2*j,v,2)
        for j,v in enumerate(child.xyz(seed,1.25)):put(m,args[4]+4*j,v)
        m[args[5]]=c.heading;m[args[6]]=c.moving
        put(m,args[7],U(0x12345678^seed));put(m,args[8],U(0xA5C38000+seed*0x10201))
    elif t==UPDATE:
        assert args==(a,0x44480000,1)
        assert read(m,SYMBOLS['D_800D154C'])==a and m[SYMBOLS['D_800C3E78']]==c.slot
        put(m,SYMBOLS['D_800D154C'],0xCAFEBABE);m[SYMBOLS['D_800C3E78']]=255
        if c.mutation&1:
            outputs=private['outputs']
            for j,v in enumerate((32767,-32768,((seed*997)&65535)-32768)):put(m,outputs[3]+2*j,v,2)
            for j,v in enumerate(child.xyz(seed,7.75)):put(m,outputs[4]+4*j,v)
    elif t==LINK:
        linked=read(m,a+0x31C);assert args==(a,linked+0x114,linked+0x116,linked+0x118)
        for j,p in enumerate(args[1:]):put(m,p,0x8001+seed+j*73,2)
        if c.mutation&2:put(m,a+0x31C,LINK_B)
        if c.mutation&4:put(m,a+0x18,child.PATTERNS[seed&15]);m[a+0x3B]^=0x53
    elif t==MULTI:
        assert args==(a,c.slot)
        if c.mutation&2:put(m,a+0x31C,LINK_B)
        if c.mutation&4:put(m,a+0x18,child.PATTERNS[(seed+7)&15]);m[a+0x3B]^=0xA7
    elif t==NODE:
        assert args[:2]==(0,0x68)and args[3]==4
        if c.mutation&8:m[a+0x3B]^=0xE1;put(m,a+0x94,U(0x97531BDF^seed))
    else:raise AssertionError(('Unqualified root provider',hex(t)))
def reference(initial,c,observer=None):
    m=child.PublicMemory(initial,c);calls=[];obs=[];packets=[];private={};a=actor(c);home=STACK+c.phase-128
    def event(t,args):
        args=tuple(map(U,args));calls.append((t,args));obs.append((t,args,m.snapshot()))
        if t in(PACKET,NODE):packets.append((t,data(m,args[0]if t==PACKET else args[2],5)))
        if observer:observer(t,args,m)
    outputs=(m[a+0x127],U(c.mode),m[SYMBOLS['D_800D18A8']],home+0x78,home+0x6C,home+0x6B,home+0x6A,home+0x60,home+0x64,U(c.flag),0)
    event(PLACEMENT,outputs);effect(m,c,PLACEMENT,outputs,private)
    old_actor=read(m,SYMBOLS['D_800D154C']);old_slot=m[SYMBOLS['D_800C3E78']]
    put(m,SYMBOLS['D_800D154C'],a);m[SYMBOLS['D_800C3E78']]=c.slot
    event(UPDATE,(a,0x44480000,1));effect(m,c,UPDATE,(a,0x44480000,1),private)
    put(m,SYMBOLS['D_800D154C'],old_actor);m[SYMBOLS['D_800C3E78']]=old_slot
    for j in range(3):
        h=read(m,home+0x78+2*j,2);value=((h^32768)-32768);put(m,a+0x14+4*j,bits(float(value)))
    for j in range(3):put(m,a+0x2C+4*j,read(m,a+0x14+4*j))
    moving=m[home+0x6A]<<8
    for off in(0x7A,0x78,0x76):put(m,a+off,moving,2)
    turn=(((moving+0x4000)&65535)^32768)-32768;put(m,a+0x40,bits(turn*0.0054931640625))
    angle=(m[home+0x6B]*360)//256
    if angle>180:angle-=360
    put(m,a+0xB8,bits(float(angle)));put(m,a+0x28,0);put(m,a+0x180,read(m,a+0x18))
    linked=read(m,a+0x31C)
    if linked:
        args=(a,linked+0x114,linked+0x116,linked+0x118);event(LINK,args);effect(m,c,LINK,args,private)
    put(m,a+0x1CC,read(m,a+0x18));put(m,a+0x2F8,read(m,a+0x2F8,2)&~0x10,2)
    put(m,a+0x22C,read(m,a+0x22C,2)|0x200,2)
    for off in(0x164,0x168,0x16C,0x170):put(m,a+off,0)
    if m[a+0x127]!=255:
        linked=read(m,a+0x31C);m[linked+0x23]=read(m,home+0x64)&255
        if m[SYMBOLS['D_800BE616']]and m[SYMBOLS['D_800D18A8']]:
            event(MULTI,(a,c.slot));effect(m,c,MULTI,(a,c.slot),private)
        linked=read(m,a+0x31C)
        if m[linked+0x78]==0 and m[linked+0x19B]not in(4,7):m[a+0x83]=0
    else:m[a+0x83]=0
    camera=read(m,a+0x318)
    if camera:
        args=(camera,a,home+0x6C);event(CHILD,args)
        expected,cc,co=child.reference(m,child_case(c,args),observer)
        m=expected;calls.extend(cc);obs.extend(co)
    p=home+0x50;put(m,p,a);m[p+4]=m[a+0x3B]
    event(PACKET,(p,4));event(NODE,(0,0x68,p,4));effect(m,c,NODE,(0,0x68,p,4),private)
    m.validate_view();return m,calls,obs,packets
def program(path):
    b=path.read_bytes();return struct.unpack('>'+str(len(b)//4)+'I',b)
CONNECTED={CHILD:program(O/'inventory-v1/func_15005818.bin'),PACKET:program(O/'inventory-v1/func_15169040.bin'),
 child.QUERY:program(O/'guest-inputs-v21/func_1510E7A4.bin'),child.QUEUE:program(O/'guest-inputs-v21/func_1512D560.bin')}
class Machine(FactoryOracle):
    def __init__(self,words,c):
        connected={p+4*i:w for p,ws in CONNECTED.items()for i,w in enumerate(ws)}
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=(actor(c),U(c.mode),U(c.flag)),connected=connected)
        self.c=c;self.memory=child.PublicMemory(self.memory,c);self.initial=dict(self.memory)
        self.private_state={};self.child_case=None;self.packets=[];self.code=TrackedCode(self.code,self);self.before_f=self.f[:]
    def execute(self,w):
        if w>>26==0 and w&63==3:
            self.r[w>>11&31]=U(signed(self.r[w>>16&31])>>(w>>6&31));self.r[0]=0;return
        if w>>26==17 and w>>21&31==16 and w&63==4:
            v=floating(self.f[w>>11&31]);assert math.isfinite(v)and v>=0;self.f[w>>6&31]=bits(math.sqrt(v));return
        return super().execute(w)
    def record_call(self,t):
        assert t in SIGNATURES,('Unqualified call',hex(t));args=tuple(map(U,self.arguments(SIGNATURES[t])))
        self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append((t,args,self.memory.snapshot()))
        if t==CHILD:
            assert args==(view(self.c),actor(self.c),STACK+self.c.phase-128+0x6C)
            self.child_case=child_case(self.c,args)
        if t in(PACKET,NODE):self.packets.append((t,data(self.memory,args[0]if t==PACKET else args[2],5)))
    def hook(self,t):
        assert t not in CONNECTED,'Literal connected routines must execute'
        if t in child.SIGNATURES:
            assert self.child_case is not None;child.effect(self.memory,self.child_case,t,self.calls[-1][1])
        else:effect(self.memory,self.c,t,self.calls[-1][1],self.private_state)
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for r in VOL:self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xA5000010,0xA5000011,True
    def verify(self):
        expected,calls,obs,packets=reference(self.initial,self.c);self.memory.validate_view()
        assert self.memory.public_bytes==expected.public_bytes,('Public state',self.c)
        assert self.calls==calls,('Call ABI',self.c,self.calls,calls)
        assert self.observations==obs,('Pre-call snapshots',self.c)
        assert self.packets==packets,('Defined event bytes',self.c)
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]
        assert self.f[20:]==self.before_f[20:]
def streams():
    out=[]
    for name in('original-v19.o','selected-v16-owner.o','selected-v20-generic.o'):
        data,refs=payload(O/name,FN);out.append(tuple(bound_blob(data,refs,SYMBOLS)))
    assert out[0]==out[2]and out[0]!=out[1];return out
def corpus():
    for seed in range(512):
        mode=(0,1,0xFFFFFFFF,0x7FFFFFFF,0x80000000,0x12348001,0xFFFF8000,0xABCD007F)[seed%8]
        flag=(0,1,0x7FFFFFFF,0x80000000,0xFFFFFFFF,0x92348001,0xFFFF8000,0x123400FF)[(seed//3)%8]
        yield Case(seed,(seed//2)%26,(seed//3)%4,seed//2,(seed*73)&255,(seed//2)%6,not(seed&1),
          (0,1,2,4,8,15)[(seed//12)%6],8*(seed&1),mode,flag)
def main():
    dest=O/'guest-v23.json';assert not dest.exists();assert json.loads((O/'selection-v20.json').read_bytes())['passed']
    programs=streams();coverage=[set(),set(),set()];connected={p:set()for p in CONNECTED};count=0;actor_slots=set();view_inputs=set();headings=set();moving_bytes=set();Y_patterns=set()
    for count,c in enumerate(corpus(),1):
        models=[Machine(ws,c).run()for ws in programs]
        actor_slots.add(c.slot);headings.add(c.heading);moving_bytes.add(c.moving)
        view_inputs|={args[0]for t,args in models[0].calls if t==CHILD}
        if c.mutation&4 and any(t==LINK for t,args in models[0].calls):
            Y_patterns.add(read(models[0].memory,actor(c)+0x1CC))
        for j,m in enumerate(models):
            m.verify();coverage[j]|={p for p in m.visits if ENTRY<=p<ENTRY+736}
            for p,ws in CONNECTED.items():connected[p]|={v for v in m.visits if p<=v<p+len(ws)*4}
        assert models[0].memory==models[2].memory and models[0].memory.public_bytes==models[1].memory.public_bytes
        assert models[0].r==models[1].r==models[2].r and models[0].f==models[1].f==models[2].f
        if count%64==0:print(json.dumps(dict(guest_cases=count)),flush=True)
    assert count==512 and list(map(len,coverage))==[183,183,183]
    assert actor_slots==set(range(26))and view_inputs=={VIEWS+i*0x9A0 for i in range(4)}
    assert headings==moving_bytes==set(range(256))and Y_patterns==set(child.PATTERNS)
    assert len(connected[CHILD])==145 and len(connected[PACKET])==12 and len(connected[child.QUERY])==34 and len(connected[child.QUEUE])==41
    result=dict(passed=True,cases=count,executions=count*3,root_words_visited=list(map(len,coverage)),
      connected_child_words_visited=145,query_wrapper_words_visited=34,queue_words_visited=41,packet_wrapper_words_visited=12,
      independent_full_root_and_child_references=True,all_GP_stack_calls_and_every_pre_call_public_snapshot_equal=True,
      full_final_public_bytes_and_saved_GP_FP_checked=True,five_defined_packet_bytes_and_forwarded_event_checked=True,
      all_26_actor_indices_all_heading_and_moving_bytes_and_four_views=True,live_actor_link_context_and_private_output_mutations=True,
      post_link_Y_copy_preserves_all_16_selected_float_bit_patterns=True,explicit_input_coverage_verified=True,numeric_domain='finite IEEE single RNE; NaN payloads only copied',
      private_output_mutation_is_an_explicit_adversarial_extension=True,remaining_providers_explicit_bounded_services=True,
      source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
