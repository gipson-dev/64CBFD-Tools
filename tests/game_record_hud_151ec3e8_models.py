"""Independent selected-record HUD contract and full guest instruction streams."""
from pathlib import Path
from dataclasses import dataclass,replace
import json,struct,sys
from tools.experiments import game_record_hud_151ec3e8_match as p
from tools.tests import game_record_hud_151ec3e8_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=0x151ec3e8;RAW_ENTRY=0x151fc3e8;ALTERNATE=0x151ec648;STATUS=0x151ee184;DRAW=0x151ed430;ICON=0x151eebe8
MODE=0x800c35ea;RAMP=0x800900d4;STEP=0x800be9e4;SLOT=0x8008fdd4;SPECIAL=0x8008fef8;FADE=0x800e0a95;DESCRIPTOR=0x80090060;RESOURCES=0x800900bc;MENU=0x800be3f8
BUFFERS=(0x30000,0x31000,0x32000);RECORDS=(0x50000,0x51000);BASE=BUFFERS[0]
assert all(not STACK-2048<=a<STACK+512 for a in(*BUFFERS,*RECORDS))
U=lambda x:x&0xffffffff
signed=lambda x:((x&0xffffffff)^0x80000000)-0x80000000
signed8=lambda x:((x&255)^128)-128
@dataclass(frozen=True)
class Case:
    mode:int=0;state:int=0;style:int=0;special:int=0;ramp:int=0;step:int=1;fade:int=255;phase_value:int=0x3f800000;progress:int=0x3f800000;effects:int=0;alias:int=0;phase:int=0;fcsr:int=0;seed:int=0;pointer:int=BASE;sentinel:int=0
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-1024,128)}
    for k,base in enumerate(BUFFERS):
        for j in range(256):put(m,base+4*j,0x5a000000|(k<<16)|j)
    for base,n in((0x80090020,0x100),(MODE,1),(STEP,4),(SLOT-16,128),(SPECIAL,1),(FADE,1),(MENU,48)):
        m.update({base+j:(c.seed*11+j*29+90)&255 for j in range(n)})
    for k,record in enumerate((*RECORDS,0x80090028)):
        m.update({record+j:(j*13+k*19+90)&255 for j in range(128)});put(m,record,c.phase_value if k==0 else fp.bits(.25));put(m,record+8,c.progress if k==0 else fp.bits(1.));m[record+0x2c]=c.style if k==0 else 5;m[record+0x3e]=c.state if k==0 else 0
    for j in range(6):put(m,RESOURCES+4*j,0x7bc+13*j)
    for j in range(3):put(m,MENU+16*j+8,0xffffffff if c.sentinel>>j&1 else j+7);m[MENU+16*j+12]=(c.seed*7+j*73)&255
    m[MODE]=c.mode;m[RAMP]=c.ramp;put(m,STEP,c.step);put(m,SLOT,RECORDS[0]);m[SPECIAL]=c.special;m[FADE]=c.fade;return m
def public(m):return{a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}
def returned(c,t,arg):
    if c.alias==1:return arg
    if c.alias==2:return U(arg-8)
    return BUFFERS[2]+128 if t==ICON else BUFFERS[1]+64
def effect(m,c,csr,t):
    if c.effects&1:put(m,SLOT,RECORDS[1]);m[RECORDS[0]+0x2c]=2;put(m,RECORDS[0]+8,fp.bits(-1.));m[RAMP]^=0xa5;m[FADE]^=0x55
    if c.effects&2:
        slot=read(m,SLOT);m[slot+0x2c]=3+(c.seed%3);put(m,slot+8,fp.bits(.5)if c.seed&1 else fp.bits(.499));put(m,MENU+8,0);m[MENU+12]^=0x63
    if c.effects&4:csr=(csr&~3)|((csr+1)&3)|4
    return csr
def reference(c,memory=None,cursor=None,initial_csr=None,extra_effect=None):
    m=fixture(c)if memory is None else dict(memory);cursor=c.pointer if cursor is None else cursor;csr=c.fcsr if initial_csr is None else initial_csr;calls=[];observations=[]
    def command(a,b):
        nonlocal cursor
        put(m,cursor,a);put(m,cursor+4,b);cursor=U(cursor+8)
    def call(t,args):
        nonlocal cursor,csr
        calls.append((t,tuple(map(U,args))));observations.append((csr,read(m,SLOT),read(m,DESCRIPTOR)));csr=effect(m,c,csr,t)
        if extra_effect is not None:extra_effect(m,c,t)
        cursor=returned(c,t,args[0])
    if m[MODE]==1:m[RAMP]=0;return dict(memory=public(m),calls=calls,result=cursor,observations=observations,fcsr=csr)
    ramp=signed(U(m[RAMP]+U(read(m,STEP)<<2)));m[RAMP]=(255 if ramp>=256 else ramp)&255;command(0xde000000,0x80090028);record=read(m,SLOT);state=signed8(m[record+0x3e])
    if state==1:call(ALTERNATE,(cursor,))
    elif state==0:
        style=signed8(m[record+0x2c])
        if style==1 and signed8(m[SPECIAL])!=0:call(STATUS,(cursor,))
        else:
            value,csr=fp.calc(1,read(m,record),fp.bits(.5),csr);value,csr=fp.calc(2,value,fp.bits(512.),csr);value,csr=fp.calc(13,value,0,csr);alpha=signed(value)
            if alpha<0:alpha=signed(U(-alpha))
            if alpha>=256:alpha=255
            alpha=min(alpha,m[RAMP])
            if style==1:
                alpha=signed(U(m[FADE]*U(alpha)))>>8
                if alpha>=254:alpha=255
            command(0xfb000000,0xffffff00|(alpha&255));command(0xef002c3f,0x00504244);index=signed8(m[read(m,SLOT)+0x2c]);put(m,DESCRIPTOR,read(m,U(RESOURCES+4*index)));call(DRAW,(cursor,DESCRIPTOR,148,30,3,1,fp.bits(1.),0))
        record=read(m,SLOT);accepted,csr=fp.calc(62,fp.bits(.5),read(m,record+8),csr)
        if accepted:
            style=signed8(m[record+0x2c])
            if style>=3:
                selection=U(MENU+16*(style-3));value=read(m,selection+8)
                if value!=0xffffffff:call(ICON,(cursor,m[selection+12]))
    return dict(memory=public(m),calls=calls,result=cursor,observations=observations,fcsr=csr)
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,args=None):
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=p.SYMBOLS,arguments=(c.pointer,)if args is None else args,connected=connected);self.c=c;self.fcsr=c.fcsr;self.condition=bool(c.fcsr&0x800000);self.fp_events=[];self.observations=[];self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(1,2,13,62):
            a=self.f[fs];b=0 if fn==13 else self.f[ft];value,self.fcsr=fp.calc(fn,a,b,self.fcsr);self.fp_events.append((fn,a,b))
            if fn==62:self.condition=bool(value)
            else:self.f[fd]=value
            self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        assert t in(ALTERNATE,STATUS,DRAW,ICON),hex(t);n=8 if t==DRAW else 2 if t==ICON else 1;args=tuple(map(U,self.arguments(n)));self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append((self.fcsr,read(self.memory,SLOT),read(self.memory,DESCRIPTOR)))
    def hook(self,t):
        args=self.calls[-1][1];self.fcsr=effect(self.memory,self.c,self.fcsr,t);self.condition=bool(self.fcsr&0x800000);value=returned(self.c,t,args[0]);n=8 if t==DRAW else 4
        for j in range(n):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
    def observable(self):return dict(memory=public(self.memory),calls=self.calls,result=U(self.r[2]),observations=self.observations,fcsr=self.fcsr)
    def preserved(self):return all(self.r[j]==self.initial_gpr[j]for j in(*range(16,24),26,27,28,29,30,31))and self.f[20:]==self.initial_fpr[20:]
def corpus(native=False):
    i=0
    for mode in(0,1,2):
        for state in(0,1,2,255):
            for style in range(6):
                for special in(0,255):
                    yield Case(mode,state,style,special,(i*71)&255,(0,1,64,0x7fffffff,0x80000000,0xffffffff)[i%6],(i*37)&255,fp.bits((i%9-4)/8),fp.bits((i%3)/2),i%8,i%3,8*(i&1),i%4,i,sentinel=i%8);i+=1
    values=(0,0x80000000,1,0x80000001,0x3effffff,0x3f000000,0x3f000001,fp.bits(1.),fp.bits(-1.),fp.bits(4194303.),fp.bits(-4194303.5),fp.bits(3.1415927))
    for value in values:
        for progress in(fp.bits(.49999997),fp.bits(.5),fp.bits(.50000006),fp.bits(1.)):
            for style in(0,1,5):
                for rm in range(4):
                    yield Case(style=style,ramp=(0,1,254,255)[i%4],step=(0,1,64,0xffffffff)[i//4%4],fade=(0,1,254,255)[i//16%4],phase_value=value,progress=progress,effects=i%8,alias=i%3,phase=8*(i&1),fcsr=rm,seed=i,sentinel=i%8);i+=1
    for j in range(128):yield Case(style=j%6,ramp=(j*19)&255,step=U(j*0x9e3779b9),fade=j&255,phase_value=fp.bits((j-64)/17),progress=fp.bits((j%5)/4),effects=j%8,alias=j%3,phase=8*(j&1),fcsr=j%4,seed=j,sentinel=j%8)
    if not native:
        for pointer in(RECORDS[0]+0x38,RAMP-4,SLOT-4,DESCRIPTOR):
            for style in(0,1,3,5):yield Case(style=style,ramp=255,phase_value=fp.bits(.625),effects=7,phase=8,pointer=pointer,seed=style)
def streams():
    out=[struct.unpack('>152I',(p.O/'original-target.bin').read_bytes())]
    for file in('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/file,p.FN);out.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(out)
def main():
    fp.main();programs=streams();seen=[set(),set(),set()];count=0
    for c in corpus():
        expected=reference(c);ms=[]
        for i,w in enumerate(programs):
            try:ms.append(Machine(w,c,entry=RAW_ENTRY if i==1 else ENTRY).run())
            except Exception as ex:raise AssertionError((c,i,'guest execution',repr(ex)))from ex
        for i,q in enumerate(ms):
            got=q.observable();different=[k for k,v in got.items()if v!=expected[k]];detail={k:(v,expected[k])for k,v in got.items()if k!='memory'and v!=expected[k]};memory_delta=[(hex(a),v,expected['memory'].get(a))for a,v in got['memory'].items()if v!=expected['memory'].get(a)][:16]
            assert not different and q.preserved(),(c,i,different,detail,memory_delta,q.fp_events);seen[i]|=q.visits
        a,b=ms[0],ms[2];assert(a.memory,a.r,a.f,a.fcsr,a.condition,a.hi,a.lo,a.trace,a.fp_events)==(b.memory,b.r,b.f,b.fcsr,b.condition,b.hi,b.lo,b.trace,b.fp_events);count+=1
    assert[len(v)for v in seen]==[152,153,152],[len(v)for v in seen]
    row=dict(cases=count,executions=count*3,all_words_covered=[len(v)for v in seen],rounding_modes=4,integer_wrap_FP_boundaries_and_INT_MIN_absolute_value=True,all_mode_state_and_render_branches=True,helper_mutates_live_record_globals_and_FP_environment=True,guest_only_public_buffer_record_and_global_alias_cases=16,complete_public_memory_calls_result_observations_and_preserved_registers_equal=True,normalized_every_physical_state_and_access_equal=True,all_four_render_services_typed_opaque=True,hardware_NaN_payload_trap_or_gameplay_acceptance_claimed=False,source_installed=False,matching_credit=0);(p.O/'semantic-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
