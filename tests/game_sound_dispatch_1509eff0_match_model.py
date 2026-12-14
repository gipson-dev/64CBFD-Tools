"""Independent script-sound contract and literal original/raw/padded execution."""
from tools.tests.game_sound_dispatch_1509eff0_match_qualify import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
U=lambda v:v&0xFFFFFFFF
S=lambda v:((v&0xFFFFFFFF)^0x80000000)-0x80000000
RECORD=0x80010000;MODE=0x800D3840;TABLE=0x8009F480;MARK=0x80060000
_elf=(B/'conker/build/conker.us.elf').read_bytes();_at=elf_slot_offset(_elf,TABLE,20);FROZEN_TABLE_BYTES=_elf[_at:_at+20];del _elf
COUNTS={0x1509F6B0:4,0x1509F354:7,0x1509F47C:6,0x1509F4E8:5,0x1509F5A8:3,0x1509F5F4:6,0x1509F6E8:5,0x15103C14:5}
NARROW={0x1509F6B0,0x1509F4E8,0x1509F5A8,0x1509F6E8}
@dataclass(frozen=True)
class Case:
    seed:int=0;mode:int=0;command:int=0;flags:int=0;outcome:int=1;forced:int=0;mutation:int=0;alias:int=0;phase:int=0
def record(c):return MODE-4 if c.alias else RECORD
def arguments(c):return(U(0xFEDC0000+c.seed*0x10203),record(c))
def fixture(c):
    m={STACK+c.phase+i:(17*i+13*c.seed+0xA5)&255 for i in range(-256,256)}
    for a,n in ((RECORD-16,96),(MODE-20,80),(TABLE-4,32),(MARK,32)):
        m.update({a+i:(29*i+7*c.seed+0x5A)&255 for i in range(n)})
    values=(U(0xABCD0000+c.seed),U(c.command),U(0x12340000+17*c.seed),U(0xA5A58000+c.seed),U(0xBE008001-c.seed),U(c.flags|((c.seed*37)&4095)),U(c.forced),U(0xF1234567+c.seed))
    for i,v in enumerate(values):put(m,record(c)+4*i,v)
    put(m,MODE,c.mode)
    for i,v in enumerate(FROZEN_TABLE_BYTES):m[TABLE+i]=v
    return m
def public(m):return{a:b for a,b in m.items()if not STACK-256<=a<STACK+512}
def effect(m,c,t,home):
    put(m,MARK,U(read(m,MARK)^t^c.seed))
    if c.mutation&1:
        for i in range(8):put(m,record(c)+4*i,0xC5000000+i+c.seed)
        put(m,MODE,0x80000000^c.seed)
    if c.mutation&2:
        for i in range(4):put(m,home+4*i,0xD5000000+i+c.seed)
def response(c,t):return U(c.outcome)&(65535 if t in NARROW else 0xFFFFFFFF)
def reference(initial,c,sound=None,home=None):
    m=dict(initial);sound=arguments(c)[0]if sound is None else U(sound);home=STACK+c.phase-48 if home is None else home
    mode=S(read(m,MODE));p=record(c);v=lambda i:read(m,p+4*i);command=v(1);tag=True
    if mode==1:t=0x1509F6B0;a=(sound,32767,0,64)
    elif command==0:
        kind=v(5)&0xF000
        if kind==0x2000:t=0x1509F354;a=(sound,v(2)&4095,v(3),v(4),v(5)&4095,v(6),v(7));tag=False
        elif kind==0x3000:t=0x1509F47C;a=(sound,v(2)&4095,v(4),v(5)&4095,v(6),v(7));tag=False
        elif kind==0x4000:t=0x1509F4E8;a=(sound,v(2)&4095,v(4),v(5)&4095,v(6));tag=False
        else:t=0x1509F5A8;a=(sound,v(2)&4095,v(4))
    elif command==1:t=0x1509F6B0;a=(sound,v(2),v(3)if mode>=4 else 0,v(4)if mode==5 else 64)
    elif command==2:t=0x1509F5F4;a=(sound&4095,v(2),v(3)&4095,v(4),v(5),int(mode>=7 and v(6)!=0))
    elif command in(3,4):t=0x1509F6E8 if command==3 else 0x15103C14;a=(sound,v(3)&4095,v(2),v(4),v(5))
    else:return m,[],0
    a=tuple(map(U,a));effect(m,c,t,home);result=response(c,t)
    if t in(0x1509F47C,0x1509F5F4):result=0
    elif t==0x15103C14:result=0x7000;tag=False
    if tag and result:result=U((result<<16)|0x7000)
    return m,[(t,a)],result
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,args=None,connected=None):
        self.c=c;super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,arguments=arguments(c)if args is None else args,s=SYMBOLS,connected=connected)
        self.initial=dict(self.memory);self.before_f=self.f[:]
    def record_call(self,t):
        assert t in COUNTS,hex(t);a=tuple(map(U,self.arguments(COUNTS[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
    def hook(self,t):
        effect(self.memory,self.c,t,self.r[29])
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=response(self.c,t)
def cases():
    modes=(0x80000000,-1,0,1,2,3,4,5,6,7,8,0x7FFFFFFF)
    results=(0,1,0x7FFF,0x8000,0xFFFF,0x80000000,0xFFFFFFFF)
    for seed in range(256):
        for command in(0,1,2,3,4,5,0xFFFFFFFF):
            yield Case(seed,modes[seed%len(modes)],command,(seed&15)<<12,results[seed%len(results)],U(seed*0x10001),seed&3,0,(seed&1)*8)
    for mode in modes:
        for flags in(0,0x2000,0x3000,0x4000,0xF000):
            for result in results:
                for forced in(0,0x80000000):yield Case(1001,mode,0,flags,result,forced,3)
        for command in(1,2,3,4,0x80000000):yield Case(2002,mode,command,0,0xFFFF,0,1)
    for command in(0,1,2,3,4,5,0xFFFFFFFF):yield Case(3003,command,0,0x2000,0xFFFFFFFF,0,3,1,8)
def programs():
    raw=tuple(bound_blob(*payload(RAW,FN),SYMBOLS));truth=struct.unpack('>150I',(O/'original-target.bin').read_bytes());fitted=tuple(bound_blob(*payload(O/'selected-v10-generated.o',FN),SYMBOLS));assert raw==truth==fitted;return raw,truth,fitted
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.trace,m.current_pc,m.delay_of)
def check(words,c):
    m=Machine(words,c).run();expected,calls,result=reference(m.initial,c)
    assert m.calls==calls,(c,'full physical provider arguments',m.calls,calls)
    assert m.r[2]==result,(c,'result',hex(m.r[2]),hex(result))
    assert public(m.memory)==public(expected),(c,'public memory')
    assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
    return m
def main():
    dest=O/'model-v11.json';assert not dest.exists();assert json.loads((O/'qualification-v10.json').read_bytes())['passed'];ws=programs();seen=set();count=0;cuts=0
    for c in cases():
        mm=[check(w,c)for w in ws];assert state(mm[0])==state(mm[1])==state(mm[2]);seen.update(mm[0].visits);count+=1
    for c in list(cases())[0:126:7]:
        complete=check(ws[0],c)
        for cut in range(complete.all_accesses):
            mm=[]
            for w in ws:
                m=Machine(w,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError(('inactive access boundary',cut))
                mm.append(m)
            assert state(mm[0])==state(mm[1])==state(mm[2]);cuts+=1
    missing=[i for i in range(150)if ENTRY+4*i not in seen];assert missing==[88],missing
    report=dict(passed=True,cases=count,runs=count*3,reachable_words=149,unreachable_retained_word=88,all150words_literal_exact=True,full_physical_provider_arguments_and_results=True,original_raw_padded_full_machine_state_equal=True,independent_reference=True,mutable_providers=True,all256lowbyte_values=True,signed_mode_boundaries=True,all_command_routes=True,public_mode_record_alias=True,guest_incoming_home_mutations=True,access_cutsets=cuts,access_cut_runs=cuts*3,portable_C_fault_semantics_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
