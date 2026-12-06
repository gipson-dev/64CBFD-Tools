"""Independent activity/tile contract, typed opaque providers and complete guest runs."""
from pathlib import Path
from dataclasses import dataclass
import itertools,json,struct,sys
from tools.experiments import game_activity_tile_origin_150df920_match as p;from tools.tests import game_activity_tile_origin_150df920_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=p.ENTRY;U=lambda n:n&0xffffffff;S16=lambda n:((n&65535)^32768)-32768
TIMER,LOOKUP,GATE,POSITION,ACTIVITY=tuple(p.SYMBOLS[n] for n in ('func_151749A0','func_15083E90','func_150A2864','func_150A3444','func_150DF8C0'))
LIST,FADE,DELTA=tuple(p.SYMBOLS[n] for n in ('D_800B0E00','D_800D9950','D_800BE9E4'))
ACTORS=(0x30000,0x31000);COMMANDS,ALT,MARK=0x50000,0x51000,0x70000
ARITY={TIMER:2,LOOKUP:1,GATE:2,POSITION:4,ACTIVITY:1}
@dataclass(frozen=True)
class Case:
    view:int=0;actors:int=3;active:tuple=(1,0,1);fade:tuple=(0,95,96);delta:int=1
    coords:tuple=(0x3fa00000,0xc0200000,0x40700000,0xc1180000,0x41080000,0xc0b80000)
    layout:int=0;seed:int=0;phase:int=0;mutation:int=0;rm:int=0;entry_csr:object=None
def home(c):return STACK+c.phase
def initial_csr(c):return c.entry_csr if c.entry_csr is not None else c.rm|((c.seed&3)<<2)|((c.seed&4)<<10)|((c.seed&8)<<20)
def public(m,c):return {a:b for a,b in m.items() if not home(c)-1024<=a<home(c)+256}
def data(m,a,n):return bytes(m[a+j] for j in range(n))
def command_words(c):
    rows=[]
    if c.layout%4==2:return [(0xdf000000,0xaabbccdd)]
    if c.layout%4==1:rows.extend(((0xe7000000,17),(0xfd000001,0x09000000),(0xe6000000,18)))
    for i in range(1 if c.layout%4==3 else 3):
        rows.append((0xfd000000|((c.seed*31+i)&0xffffff),0x02000000+(i<<24)))
        if c.layout%4==1:rows.extend(((0xe7000000,0x12345678),(0xe6000000,0x87654321)))
        rows.append((0xf2000000|(((c.seed*47+i*89)&4095)<<12)|((c.seed*83+i*31)&4095),0xa5000000+i))
    rows.append((0xdf000000,0x01234567));return rows
def fixture(c):
    m={home(c)+j:(j*17+c.seed*13+165)&255 for j in range(-1024,256)}
    regions=(*[(a-16,96) for a in ACTORS],(COMMANDS-16,288),(ALT-16,288),(MARK,16),(LIST-4,16),(FADE-4,12),(DELTA-4,12))
    assert all(a+n<=home(c)-1024 or a>=home(c)+256 for a,n in regions)
    assert all(a+n<=b or b+k<=a for i,(a,n) in enumerate(regions) for b,k in regions[i+1:])
    for a,n in regions:m.update({a+j:(j*29+c.seed*11+90)&255 for j in range(n)})
    for a in ACTORS:
        for j in range(3):put(m,a+20+4*j,c.coords[(ACTORS.index(a)*3)+j])
    for base in (COMMANDS,ALT):
        for i,(w0,w1) in enumerate(command_words(c)):put(m,base+8*i,w0);put(m,base+8*i+4,w1)
    put(m,LIST,COMMANDS);put(m,LIST+4,COMMANDS+8*len(command_words(c)));put(m,DELTA,c.delta);put(m,MARK,0)
    for i,v in enumerate(c.fade):m[FADE+i]=v&255
    return m
def provider_csr(c,ordinal):return (initial_csr(c)&0x800000)|((c.rm+ordinal)&3)|((ordinal&31)<<2)
def effect(m,c,t,args,ordinal):
    put(m,MARK,read(m,MARK)+1)
    if t==GATE and c.mutation&1:
        actor=ACTORS[args[0]-3]
        for j in range(3):put(m,actor+20+4*j,fp.bits((ordinal*3+j-9)/4))
    if t==ACTIVITY:
        index=args[0]
        if c.mutation&2:put(m,LIST,ALT);put(m,LIST+4,ALT+8*len(command_words(c)))
        if c.mutation&4:
            put(m,DELTA,U(c.delta+index*17-1));m[FADE+index]=(c.fade[index]+index*13)&255
        if c.mutation&8:
            # A later service may alter an earlier tile; the cached base remains live.
            put(m,COMMANDS+4,U(read(m,COMMANDS+4)))
        return U(c.active[index])
    if t==LOOKUP:
        index=args[0]-6;assert index in (0,1);return ACTORS[index] if c.actors&(1<<index) else 0
    return 0xa5000002
def reference(initial,c):
    m=dict(initial);calls=[];obs=[];events=[];csr=initial_csr(c)
    def call(t,args):
        nonlocal csr
        args=tuple(map(U,args));calls.append((t,args));obs.append((public(m,c),csr));value=effect(m,c,t,args,len(calls));csr=provider_csr(c,len(calls));return value
    def calc(fn,a,b=0):
        nonlocal csr
        events.append((fn,a,b,csr&3));value,csr=fp.calc(fn,a,b,csr);return value
    if c.view:return m,calls,obs,events,csr
    call(TIMER,(5,4))
    for i in range(2):
        actor=call(LOOKUP,(i+6,));slot=i+3
        if actor:
            call(GATE,(slot,0));y=calc(0,read(m,actor+24),0x43480000);x=read(m,actor+20);z=read(m,actor+28)
            ix,iy,iz=calc(13,x),calc(13,y),calc(13,z);call(POSITION,(slot,S16(ix),S16(iy),S16(iz)))
        else:call(GATE,(slot,1))
    commands=read(m,LIST)
    for i in range(3):
        enabled=call(ACTIVITY,(i,));fade=FADE+i
        if enabled:
            if m[fade]<96:
                m[fade]=(m[fade]+read(m,DELTA))&255
                if m[fade]>96:m[fade]=96
        else:m[fade]=0
        cursor=-1;steps=0
        while True:
            cursor+=1;opcode=m[commands+8*cursor]
            while opcode not in (0xfd,0xdf):
                cursor+=1;opcode=m[commands+8*cursor];steps+=1;assert steps<128
            if opcode==0xdf:cursor=-1;break
            if read(m,commands+8*cursor+4)==0x02000000+(i<<24):break
        if cursor!=-1:
            while m[commands+8*cursor]!=0xf2:cursor+=1;steps+=1;assert steps<128
            at=commands+8*cursor
            if enabled:
                fade_value=m[fade];delta=read(m,DELTA);word=read(m,at);upper=(word>>12)&4095;lower=U((word&4095)+(fade_value//16)*delta)
            else:upper=lower=2
            put(m,at,0xf2000000|((upper&4095)<<12)|(lower&4095))
    return m,calls,obs,events,csr
class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False,memory=None,entry=ENTRY,args=None,connected=None):
        super().__init__(words,fixture(c) if memory is None else memory,c,entry=entry,s=p.SYMBOLS,arguments=(U(c.view),) if args is None else args,connected=connected)
        self.c=c;self.raw=raw;self.fcsr=initial_csr(c);self.condition=bool(self.fcsr&0x800000);self.fp_events=[];self.observations=[];self.initial=dict(self.memory);self.before_f=self.f[:];self.provider_count=0
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in (0,13):
            a,b=self.f[fs],self.f[ft] if fn==0 else 0;self.fp_events.append((fn,a,b,self.fcsr&3));self.f[fd],self.fcsr=fp.calc(fn,a,b,self.fcsr)
        else:super().execute(w)
        self.r[0]=0
    def record_call(self,t):
        assert t in ARITY,hex(t);args=tuple(map(U,self.arguments(ARITY[t])));self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append((public(self.memory,self.c),self.fcsr));self.provider_count+=1
    def hook(self,t):
        value=effect(self.memory,self.c,t,self.calls[-1][1],self.provider_count)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in (1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value);self.fcsr=provider_csr(self.c,self.provider_count);self.condition=bool(self.fcsr&0x800000)
    def verify(self):
        expected,calls,obs,events,csr=reference(self.initial,self.c)
        assert self.calls==calls,(self.c,'calls',self.calls,calls)
        assert self.observations==obs,(self.c,'call observations')
        assert public(self.memory,self.c)==public(expected,self.c) and self.fp_events==events and self.fcsr==csr,(self.c,'state/FP')
        assert self.r[29]==home(self.c) and self.r[16:24]==self.before[16:24] and self.r[28:]==self.before[28:] and self.f[20:]==self.before_f[20:],(self.c,'ABI')
def streams():
    result=[struct.unpack('>172I',(p.O/'original-target.bin').read_bytes())]
    for name in ('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/name,p.FN);result.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(result)
def corpus():
    values=(0,1,15,16,95,96,97,127,128,255);deltas=(0,1,2,15,16,97,255,256,0xffffffff,0x7fffffff,0x80000000)
    for i in range(256):yield Case(actors=i%4,active=((0,1,-1,0x80000000)[i%4],(i//3)%2,(i//7)%2),fade=tuple(values[(i//(j+1))%10] for j in range(3)),delta=deltas[i%11],layout=i%4,seed=i,phase=(i&1)*8,mutation=(i//4)%16,rm=(i//11)%4)
    for value,rm in itertools.product((0,0x80000000,1,0x80000001,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc12345,0x4f000000,0xcf000000),range(4)):yield Case(coords=(value,)*6,rm=rm,seed=rm)
    for view in (1,-1,2,0x80000000,0xffffffff):yield Case(view=view,actors=0,rm=3)
def main():
    fp.main();programs=streams();seen=[set(),set(),set()];count=0
    for c in corpus():
        states=[]
        for side,words in enumerate(programs):q=Machine(words,c,raw=side==1).run();q.verify();seen[side]|=q.visits&set(range(ENTRY,ENTRY+688,4));states.append(q)
        a,b,n=states;assert (a.memory,a.r,a.f,a.fcsr,a.condition,a.trace,a.calls)==(n.memory,n.r,n.f,n.fcsr,n.condition,n.trace,n.calls)
        assert public(a.memory,c)==public(b.memory,c) and (a.calls,a.fp_events,a.fcsr)==(b.calls,b.fp_events,b.fcsr);count+=1
    assert all(s==set(range(ENTRY,ENTRY+688,4))-{ENTRY+142*4,ENTRY+143*4} for s in seen),[[hex(i) for i in set(range(ENTRY,ENTRY+688,4))-s] for s in seen]
    row=dict(cases=count,executions=count*3,original_and_raw_words_reached=170,unreachable_signed_division_correction_words=[142,143],all_four_rounding_modes=True,all_three_activity_slots_and_two_actor_effect_slots=True,byte_wrap_before_clamp_and_unsigned_product_boundaries=True,missing_actors_and_missing_or_delayed_commands=True,live_provider_coordinate_delta_fade_and_cached_list_mutations=True,full_public_state_and_FP_order_status_at_every_helper=True,raw_private_frame_layout_qualified_symbolically=True,normalized_literal_all_state_and_accesses_equal=True,masked_SSE_reference_only=True,hardware_traps_or_gameplay_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (p.O/'semantic-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
