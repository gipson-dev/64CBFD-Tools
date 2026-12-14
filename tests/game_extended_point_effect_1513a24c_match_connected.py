"""Original provider/command bodies and both genuine caller setup windows."""
from tools.tests.game_extended_point_effect_1513a24c_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ALLOC=SYMBOLS['allocate_memory'];INT=0x150ADA20;FLOAT=0x150ADA68;VECTOR=0x15143794;OBJECT=0x1513264C;COPY=SYMBOLS['memcpy'];COMMAND_LEAF=0x15169260
ALLOCATED=0x80070000;OBJECTS=0x80071000;COMMAND_TABLE=0x800A3860
COUNT_TABLE=0x800A3F14;IDENTITY_TABLE=0x800A3F64;SELECTOR_TABLE=0x80089A20;SCALE_TABLE=0x800A3C30

def complete_code():
    code={}
    for name,entry in (('func_1515080C',EMIT),('func_15133E3C',COMMAND)):
        blob=(O/('original-'+name+'.bin')).read_bytes();code.update(zip(range(entry,entry+len(blob),4),struct.unpack('>%dI'%(len(blob)//4),blob)))
    return code

def provider_fixture(c):
    m=fixture(c)
    for base,n in((ALLOCATED-16,128),(OBJECTS-16,4096),(COMMAND_TABLE-4,16),(0x800A5FF8-4,12)):
        m.update({base+i:(i*23+c.seed+0x5A)&255 for i in range(n)})
    put(m,0x800A5FF8,bits(0.25))
    for i in range(6):put(m,GLOBALS+4*i,bits((i+1)*0.25))
    for i in range(3):put(m,POINT+4*i,bits(float(i)-1.5))
    for i in range(32):put(m,SCALES+4*i,bits(0.5));put(m,SELECTORS+4*i,0xABCD0000+i)
    return m

class Providers(FactoryOracle):
    def __init__(self,words,c,allocated=True):
        self.c=c;self.allocated=allocated;self.emitted=0;self.randoms=0;self.packet_observations=[];self.copies=[];self.root_args=None
        super().__init__(words,provider_fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=arguments(c),connected=complete_code());self.initial=dict(self.memory);self.before_f=self.f[:]
    def record_call(self,t):
        counts={EMIT:15,COMMAND:2,ALLOC:4,INT:0,FLOAT:0,VECTOR:4,OBJECT:7,COPY:3,COMMAND_LEAF:4};assert t in counts,hex(t)
        a=tuple(map(U,self.arguments(counts[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==EMIT:
            self.root_args=a;expected,calls,obs=reference(self.initial,self.c);assert a==calls[0][1];actual=(data(self.memory,a[0],68),data(self.memory,a[4],12));assert actual==obs[0];self.packet_observations.append(actual)
        elif t==COMMAND:assert a==(0,69)
        elif t==ALLOC:assert a==(U(self.c.limit),2,2,1)
        elif t==OBJECT:
            assert a[1:]==(3,255,self.root_args[9],12,self.c.channel,self.c.context),(a,self.root_args)
            assert self.memory[a[0]+0x69]==(1 if self.c.kind==1 else 255)
        elif t==COPY:
            assert a[1:]==(self.root_args[4],12);assert data(self.memory,a[1],12)==self.packet_observations[0][1]
        elif t==COMMAND_LEAF:
            assert a[1:]==(2,0,69);assert data(self.memory,a[0],8)==data(self.memory,COMMAND_TABLE,8)
    def hook(self,t):
        a=self.calls[-1][1];value=0;answer_f=None
        if t==ALLOC:value=ALLOCATED if self.allocated else 0
        elif t==INT:self.randoms+=1;value=0xFFFFFFFF if self.c.seed&1 else 0
        elif t==FLOAT:answer_f=bits((0.,0.5,1.)[self.c.seed%3])
        elif t==VECTOR:
            for i in range(3):put(self.memory,a[3]+4*i,bits((i-1)*0.25))
        elif t==OBJECT:
            value=OBJECTS+0x200*self.emitted if not self.c.seed&2 else 0;self.emitted+=1
        elif t==COPY:
            blob=data(self.memory,a[1],a[2]);self.copies.append(blob)
            for i,v in enumerate(blob):self.memory[a[0]+i]=v
            value=a[0]
        else:assert t==COMMAND_LEAF;value=0xBEEFF00D
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=U(value)
        if answer_f is not None:self.f[0]=answer_f

WINDOWS=(('func_15136C3C',0x15136CA8,0x15136D5C,184),('func_1513783C',0x15137950,0x151379C4,224))

def window_fixture(c,index,gate,adjust,actor_identity):
    m=fixture(c);home=STACK+c.phase
    for base,n in((COUNT_TABLE,80),(IDENTITY_TABLE,80),(SELECTOR_TABLE,80),(SCALE_TABLE,128)):
        m.update({base+i:0xA5 for i in range(n)})
    for i in range(20):put(m,COUNT_TABLE+4*i,U(c.limit));put(m,IDENTITY_TABLE+4*i,0x12340000|c.identity);put(m,SELECTOR_TABLE+4*i,SELECTORS)
    m[ACTOR+4]=actor_identity;put(m,home+0x78,c.kind);put(m,home+0x94,c.kind)
    for off in(0xAC,0xD4):
        for i in range(3):put(m,home+off+4*i,OPAQUE[(c.seed+i*3)%len(OPAQUE)])
    if index==0:
        put(m,home+0xB8,ACTOR);m[home+0xC7]=gate;m[home+0xCF]=adjust;put(m,home+0xA0,c.scale);m[home+0xD3]=c.channel;put(m,home+0xD4,c.context)
    else:
        put(m,home+0xE0,ACTOR);put(m,home+0xC8,c.scale);m[home+0xE7]=c.channel;put(m,home+0xE8,c.context);m[home+0x93]=c.seed&1
    return m

class CallerWindow(Machine):
    def __init__(self,root,c,index,gate,adjust,actor_identity):
        self.c=c;self.index=index;self.packet_observations=[];self.root_parameters=None
        name,entry,end,frame=WINDOWS[index];blob=(O/('original-'+name+'.bin')).read_bytes();base=0x15136C3C if index==0 else 0x1513783C;words=struct.unpack('>%dI'%((end-entry)//4),blob[entry-base:end-base])
        home=STACK+c.phase;initial=window_fixture(c,index,gate,adjust,actor_identity);code=dict(zip(range(ENTRY,ENTRY+576,4),root))
        FactoryOracle.__init__(self,words,initial,c,entry=entry,s=SYMBOLS,arguments=(home+0xD4 if index else 0,0,0,0),connected=code)
        self.r[3]=c.seed&1;self.initial=dict(self.memory);self.before_f=self.f[:];self.code=WindowCode(self.code,self);self.code[end]=0;self.code.ends=(end,)
        changed=bool(index or adjust or(c.kind==4 and actor_identity!=0x16))
        self.expected_args=(home+(0xD4 if index else 0xAC),SELECTORS+(8 if index else 0),SCALE_TABLE,U(c.limit-(2 if changed else 0)),c.scale,c.kind,0x12340000|c.identity,ACTOR,home+(0x98 if index else 0x7C),c.channel,c.context)
        self.should_call=bool(index or gate);self.protected={a:b for a,b in self.initial.items()if home+0x30<=a<home+frame+16 and a!=home+0x93}
    def record_call(self,t):
        if t==ENTRY:
            a=tuple(map(U,self.arguments(11)));assert a==self.expected_args,('Actual caller11word ABI',self.index,self.c,a,self.expected_args);self.root_parameters=a
            self.calls.append((t,a));self.events.append(('CALL',t,a));return
        return Machine.record_call(self,t)
    def hook(self,t):
        saved=self.calls;self.calls=saved[1:]
        try:Machine.hook(self,t)
        finally:self.calls=saved
    def verify(self):
        try:self.run()
        except WindowBoundary:pass
        else:raise AssertionError('Caller window did not reach its named boundary')
        assert self.current_pc!=WINDOWS[self.index][2],'WindowCode must stop before dispatching its ownership marker'
        assert bool(self.root_parameters)==self.should_call
        if self.should_call:
            expected,cc,obs=reference(self.initial,self.c,self.expected_args,STACK+self.c.phase)
            assert self.calls==[(ENTRY,self.expected_args)]+cc and self.packet_observations==obs
            assert public(self.memory)==public(expected)
        else:assert not self.calls and public(self.memory)==public(self.initial)
        assert all(self.memory[a]==b for a,b in self.protected.items())
        assert self.r[16:24]==self.before[16:24]and self.r[28:30]==self.before[28:30]and self.f[20:]==self.before_f[20:]
        return self

def main():
    dest=O/'connected-v24e.json';assert not dest.exists();ws=programs();provider_cases=0;provider_visits=set();copy_cases=0
    for kind in(0,1,13,19):
        for limit in(0,1,3,4,5):
            for allocated in(False,True):
                for seed in range(4):
                    c=Case(seed=seed,kind=kind,index=(0,3,4,255)[seed],limit=limit,level=60 if seed&1 else 59,enabled=255,channel=255,context=0xFEDCBA98,phase=(seed&1)*8)
                    mm=[Providers(w,c,allocated).run()for w in ws];assert state(mm[0])==state(mm[1])==state(mm[2]);assert mm[0].copies==mm[1].copies==mm[2].copies
                    for m in mm:
                        assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
                    provider_visits.update(mm[0].visits);copy_cases+=bool(mm[0].copies);provider_cases+=1
    caller_cases=0;caller_entries=0
    for index in(0,1):
        for kind in(0,1,4,13,19):
            for seed in range(16):
                c=Case(seed=seed,kind=kind,index=(0,3,4,255)[seed%4],limit=(0,1,0x80000000,0xFFFFFFFF)[seed%4],scale=FLOATS[seed%len(FLOATS)],enabled=(0,1,255)[seed%3],identity=(seed*17)&255,channel=(seed*31)&255,context=U(0x80000000+seed*0x1020304),mutation=seed&3,phase=(seed&1)*8)
                mm=[CallerWindow(w,c,index,seed&1,(seed>>1)&1,0x16 if seed&4 else 0x87).verify()for w in ws];assert state(mm[0])==state(mm[1])==state(mm[2]);caller_entries+=bool(mm[0].root_parameters);caller_cases+=1
    image=(B/'conker/build/conker.us.elf').read_bytes();from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
    command_blob=(O/'original-func_15133E3C.bin').read_bytes();at=elf_slot_offset(image,COMMAND,len(command_blob));assert image[at:at+len(command_blob)]==command_blob
    row=dict(passed=True,connected_provider_cases=provider_cases,connected_provider_runs=provider_cases*3,original_provider_words_pinned=324,original_provider_words_visited=sum(EMIT<=p<EMIT+1296 for p in provider_visits),original_command_words_pinned=18,original_command_words_visited=sum(COMMAND<=p<COMMAND+72 for p in provider_visits),nonempty_modifier_copy_cases=copy_cases,
        allocation_fail_zero_count_and_positive_particle_paths=True,all15_root_provider_arguments_and12byte_modifier_copy_checked=True,
        caller_window_cases=caller_cases,caller_window_runs=caller_cases*3,actual_root_entries=caller_entries,windows=[dict(name=n,start=hex(a),end=hex(b),words=(b-a)//4)for n,a,b,f in WINDOWS],
        complete_caller_bodies_frozen_but_only_named_setup_windows_executed=True,boundary_fetch_attempt_does_not_dispatch_marker=True,actual_complete_command_body_already_exact_and_unchanged=True,
        complete_provider_literal_body_connected_with_typed_external_contracts=True,complete_provider_C_or_graphics_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
