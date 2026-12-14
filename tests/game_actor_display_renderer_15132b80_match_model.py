"""Independent render-cursor contract, complete memory and literal fault prefixes."""
from tools.tests.game_actor_display_renderer_15132b80_match_qualify import *
from dataclasses import dataclass,replace
from functools import lru_cache
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
U=lambda x:x&0xFFFFFFFF
H=lambda x:((x&65535)^32768)-32768
B8=lambda x:((x&255)^128)-128
ACTOR=0x80010000;OUTPUT=0x80020000;PAGE=0x800BE9C0;TABLE=0x800899A4;LINK0=0x80040000;LINK1=0x80041000;MARK=0x80060000
ENV,GEO,LIGHT=0x15142C10,0x15142B7C,0x151462C8
CALLBACKS=(0x15133E84,0x15133EB8,0x15133FD8)
SYNTHETIC={i:0x17000000+4*(i&255)for i in range(-128,128)if i not in(-1,0,1,2)}
COUNTS={ENV:6,GEO:3,LIGHT:9,**{t:3 for t in CALLBACKS},**{t:3 for t in SYNTHETIC.values()}}
@dataclass(frozen=True)
class Case:
    seed:int=0;flags:int=0x250800;alpha:int=128;selector:int=0;view:int=1;page:int=0;mode:int=0;alias:int=0;phase:int=0
def output(c):return PAGE if c.alias else OUTPUT
def arguments(c):return(output(c),ACTOR,U(c.view))
def fixture(c):
    m={STACK+c.phase+i:(17*i+13*c.seed+0xA5)&255 for i in range(-512,512)}
    for p,n in((ACTOR-16,0x1A0),(output(c)-16,0x440),(TABLE-512,1040),(LINK0-8,24),(LINK1-8,24),(MARK,32),(PAGE-8,20)):
        for i in range(n):m[p+i]=(29*i+7*c.seed+0x5A)&255
    put(m,ACTOR+0x60,c.flags);m[ACTOR+0x70]=c.alpha&255;m[ACTOR+0x79]=c.selector&255;m[ACTOR+0x7A]=(c.seed*17)&255;m[ACTOR+0x80]=(255-c.seed)&255
    put(m,ACTOR+0x7C,0x80050000);put(m,ACTOR+0x128,0x87654321^c.seed);put(m,ACTOR+0x8C,LINK0);put(m,LINK0,LINK1);put(m,LINK1,0x80401234+c.seed*8);m[PAGE]=c.page&255
    for i,t in SYNTHETIC.items():put(m,TABLE+4*i,t)
    for i,t in enumerate(CALLBACKS):put(m,TABLE+4*i,t)
    assert bytes(m[TABLE+i]for i in range(12))==(O/'original-callback-table.bin').read_bytes()
    return m
def public(m):return{a:b for a,b in m.items()if not STACK-1024<=a<STACK+1024}
def snapshot(m,c,sync=None):
    return(bytes(m[ACTOR+i]for i in range(0x180)),bytes(m[output(c)+i]for i in range(0x400)),m[PAGE],read(m,LINK0),read(m,LINK1),read(m,MARK),None if sync is None else m[sync])
def effect(m,c,t,args,home):
    p=args[0];n=1+(c.seed+(t>>2))%3
    for i in range(n):put(m,p+8*i,0xE1000000|(t&65535));put(m,p+8*i+4,U(c.seed*0x10203+t+i))
    put(m,MARK,read(m,MARK)^t^c.seed)
    if t in(*CALLBACKS,*SYNTHETIC.values())and c.mode&1:
        put(m,ACTOR+0x60,read(m,ACTOR+0x60)^0x1800);m[ACTOR+0x70]^=0x55;m[PAGE]=(c.seed+1)&255
    if t==ENV:
        assert len(args)==6 and m[args[5]]==1;m[args[5]]=0
        if c.mode&2:
            put(m,ACTOR+0x60,read(m,ACTOR+0x60)^0x1800);m[ACTOR+0x7A]^=0xA5;m[ACTOR+0x80]^=0x55;put(m,ACTOR+0x128,0xF1234567^c.seed)
    if t==GEO and c.mode&4:put(m,ACTOR+0x60,read(m,ACTOR+0x60)^0x1800);put(m,ACTOR+0x7C,0x80051000)
    if t==LIGHT and c.mode&8:m[PAGE]=(c.seed+1)&255;put(m,LINK1,0x80508000+c.seed*8)
    if c.mode&16:put(m,home+8,0xABCD8000|((c.seed*31+t)&65535))
    return U(p+8*n)
def reference(initial,c):
    m=dict(initial);cursor=output(c);home=STACK+c.phase;sync=home-5;calls=[];observations=[]
    put(m,home+8,c.view)
    def call(t,args):
        args=tuple(map(U,args));calls.append((t,args));observations.append(snapshot(m,c,args[5]if t==ENV else None));return effect(m,c,t,args,home)
    def emit(a,b):
        nonlocal cursor
        put(m,cursor,a);put(m,cursor+4,b);cursor=U(cursor+8)
    flags=read(m,ACTOR+0x60)
    if not flags&0x200000 or flags&0x20000 or not flags&0x40000:return m,calls,observations,cursor
    m[sync]=1
    emit(0xDB060020,0x80083740 if m[ACTOR+0x70]<255 else 0x800838C0)
    if read(m,ACTOR+0x60)&0x10000 and B8(m[ACTOR+0x79])!=-1:
        t=read(m,TABLE+4*B8(m[ACTOR+0x79]));cursor=call(t,(cursor,ACTOR,U(H(read(m,home+10,2)))))
    cursor=call(ENV,(cursor,0,0,0,m[ACTOR+0x70],sync))
    flags=read(m,ACTOR+0x60);setmode=0x200005|(0x20000 if flags&0x800 else 0)|(0x400000 if flags&0x1000 else 0);clearmode=0xD0600|(0 if flags&0x800 else 0x20000)|(0 if flags&0x1000 else 0x400000)
    cursor=call(GEO,(cursor,setmode,clearmode));flags=read(m,ACTOR+0x60)
    if flags&0x800:cursor=call(LIGHT,(cursor,ACTOR+0x14C,m[ACTOR+0x7A],read(m,ACTOR+0x7C),m[ACTOR+0x80],U(H(read(m,home+10,2))),ACTOR+0x38,1 if flags&0x1000 else 0,read(m,ACTOR+0x128)))
    emit(0xDA380003,U(ACTOR+0x90+64*m[PAGE]));emit(0xDE000000,read(m,read(m,read(m,ACTOR+0x8C))))
    return m,calls,observations,cursor
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,args=None,connected=None):
        self.c=c;super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,arguments=arguments(c)if args is None else args,s=SYMBOLS,connected=connected);self.initial=dict(self.memory);self.before_f=self.f[:];self.observations=[]
    def record_call(self,t):
        assert t in COUNTS,hex(t);args=tuple(map(U,self.arguments(COUNTS[t])));self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append(snapshot(self.memory,self.c,args[5]if t==ENV else None))
    def hook(self,t):
        result=effect(self.memory,self.c,t,self.calls[-1][1],STACK+self.c.phase)
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=result
@lru_cache(None)
def programs():
    raw=tuple(bound_blob(*payload(RAW,FN),SYMBOLS));original=struct.unpack('>151I',(O/'original-target.bin').read_bytes());padded=tuple(bound_blob(*payload(O/'selected-v17-generated.o',FN),SYMBOLS));assert padded==original and normalized(tuple(struct.unpack('>151I',payload(RAW,FN)[0])))==struct.unpack('>151I',payload(O/'original-v17.o',FN)[0]);return raw,original,padded
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.observations,m.trace,m.current_pc,m.delay_of)
def check(words,c):
    m=Machine(words,c).run();expected,calls,observations,result=reference(m.initial,c)
    assert m.calls==calls,(c,'physical arguments',m.calls,calls)
    assert m.observations==observations,(c,'actor/output/helper boundary')
    assert m.r[2]==result and public(m.memory)==public(expected),(c,'final complete public memory/cursor')
    assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
    return m
def cases():
    seed=0
    for gate in range(8):
        for mask in range(8):
            for selector in(-1,0,1,2):
                for mode in(0,31):
                    flags=(0x200000 if gate&1 else 0)|(0x20000 if gate&2 else 0)|(0x40000 if gate&4 else 0)|(0x800 if mask&1 else 0)|(0x1000 if mask&2 else 0)|(0x10000 if mask&4 else 0)
                    yield Case(seed,flags,255 if seed&1 else 0,selector,(0,0xFFFF8000,0x7FFF,0xABCDFFFF)[seed%4],seed&255,mode,0,(seed&1)*8);seed+=1
    for seed in range(256):yield Case(seed,0x240000|((seed&7)<<11)|(0x10000 if seed&8 else 0),seed,(-1,0,1,2)[seed%4],(0,1,-1,-32768,32767,0x7FFFFFFF,0x80000000,0xFFFF0000)[seed%8],seed,seed&31,0,(seed&1)*8)
    for selector in range(-128,128):yield Case(1000+selector,0x250800,128,selector,0xFEDC8001,selector&255,15)
    for page in range(256):yield Case(page,0x250800,255,2,0xABCD7FFF,page,0)
    for seed in range(8):yield Case(seed,0x251800,seed,seed%3,0xFFFF8000,seed,seed*4,1,(seed&1)*8)
def main():
    dest=O/'model-v18.json';assert not dest.exists()and json.loads((O/'qualification-v17.json').read_bytes())['passed'];ws=programs();count=0;seen=set();cuts=0
    for c in cases():
        mm=[check(w,c)for w in ws];assert state(mm[1])==state(mm[2]);assert mm[0].memory==mm[1].memory and mm[0].trace==mm[1].trace and mm[0].calls==mm[1].calls;seen.update(mm[1].visits);count+=1
    for c in(Case(flags=0),Case(flags=0x250800,mode=31),Case(flags=0x251800,selector=-1,mode=4),Case(flags=0x250800,selector=-128,page=255),Case(alias=1,mode=15)):
        complete=check(ws[1],c)
        for cut in range(complete.all_accesses):
            mm=[]
            for w in ws:
                m=Machine(w,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Inactive access cut')
                mm.append(m)
            assert state(mm[1])==state(mm[2]);assert (mm[0].memory,mm[0].trace,mm[0].calls,mm[0].observations,mm[0].current_pc,mm[0].delay_of,mm[0].r[29])==(mm[1].memory,mm[1].trace,mm[1].calls,mm[1].observations,mm[1].current_pc,mm[1].delay_of,mm[1].r[29]);cuts+=1
    missing=[i for i in range(151)if ENTRY+4*i not in seen];assert not missing,missing
    row=dict(passed=True,cases=count,runs=count*3,all151_words_visited=True,independent_reference=True,original_padded_literal_full_state_equal=True,raw_original_complete_memory_traces_and_physical_calls_equal=True,raw_caller_clobbered_GPRs_not_claimed_literal_equal=True,access_cutsets=cuts,access_cut_runs=cuts*3,raw_fault_memory_trace_PC_SP_equal=True,original_padded_fault_full_state_equal=True,all256_alpha_and_signed_callback_byte_values=True,invalid_callback_indices_only_virtual_guest_bank=True,all256_matrix_indices_guest_only=True,mutable_providers_and_late_actor_page_resource_reads=True,guest_global_output_alias_and_incoming_view_home_mutations=True,complete_actor_and_output_canaries=True,portable_C_fault_or_invalid_index_semantics_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
