"""Independent five-word menu renderer contract and literal guest streams."""
from pathlib import Path
from dataclasses import dataclass,replace
import json,struct,sys
from tools.experiments import game_menu_resource_render_151edbdc_match as p
from tools.tests import game_menu_resource_render_151edbdc_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
U=lambda n:n&0xffffffff
ENTRY=p.ENTRY;IDENT=p.SYMBOLS['guMtxIdentF'];UPDATE=p.SYMBOLS['func_1503F4B0'];RANDOM=p.SYMBOLS['func_150ADA20'];ACQUIRE=p.SYMBOLS['func_1510D0EC'];ARITY={IDENT:1,UPDATE:1,RANDOM:0,ACQUIRE:4}
FX=p.SYMBOLS['D_8008FE1C'];FY=p.SYMBOLS['D_8008FE20'];PAGE=p.SYMBOLS['D_800BE9C0'];SELECT=p.SYMBOLS['D_80090058'];ALPHA=p.SYMBOLS['D_800E0C30'];OWNERS=(0x30000,0x32000);NODES=(0x70000,0x72000);BUFFERS=(0x50000,0x52000);SOURCES=(0x60000,0x61000)
REGIONS=((FX,4),(FY,4),(PAGE,1),(SELECT,4),(ALPHA,2),*((a,168)for a in OWNERS),*((a,1024)for a in NODES),*((a,512)for a in BUFFERS),*((a,256)for a in SOURCES));PUBLIC_BYTES=sum(n for _,n in REGIONS)
assert all(a+n<=STACK-2048 or a>=STACK+512 for a,n in REGIONS)
@dataclass(frozen=True)
class Case:
    selected:int=1;failure:int=0;count:int=0;countdown:int=1;page:int=0;effects:int=0;random:int=0xffffffff;alpha:int=255;x:int=0x41200000;y:int=0xc1200000;scale:int=0x3f800000;fx:int=0x3f800000;fy:int=0x3f000000;phase:int=0;fcsr:int=0;seed:int=0;pointer:int=BUFFERS[0]
def arguments(c):return(c.pointer,OWNERS[0],c.x,c.y,c.scale)
def fixture(c):
    m={STACK+c.phase+j:(j*17+c.seed*13+165)&255 for j in range(-1024,128)}
    for a,n in REGIONS:m.update({a+j:(j*29+c.seed*11+90)&255 for j in range(n)})
    for k,a in enumerate(OWNERS):
        put(m,a,SOURCES[k]);m[a+20]=c.count;m[a+21]=c.countdown
        for i in range(4):put(m,a+4+4*i,SOURCES[k]+32+8*i)
        put(m,a+28,SOURCES[k]);put(m,a+32,SOURCES[k]+128);put(m,a+36,NODES[k])
    for k,a in enumerate(NODES):put(m,a+0x3e8,SOURCES[0]);put(m,a+0x3ec,SOURCES[1])
    put(m,FX,c.fx);put(m,FY,c.fy);m[PAGE]=c.page;put(m,SELECT,OWNERS[0]if c.selected else OWNERS[1]);put(m,ALPHA,c.alpha,2)
    return m
def public(m):return{a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}
def encode(m):return b''.join(bytes(m[a+j]for j in range(n))for a,n in REGIONS)
def effect(m,c,t,args,csr):
    owner=OWNERS[0]
    if t==IDENT:
        for j in range(16):put(m,args[0]+4*j,fp.bits(1.)if j%5==0 else 0)
        if c.effects&1:m[PAGE]^=1
    if t==UPDATE:
        if c.effects&2:
            m[PAGE]^=1;put(m,owner+36,NODES[1]);put(m,owner+28,SOURCES[1]);m[owner+20]=(c.count+1)%5;put(m,ALPHA,c.alpha^0x80ff,2)
        if c.effects&4:put(m,SELECT,OWNERS[1]if c.selected else OWNERS[0])
    if t==RANDOM and c.effects&8:m[owner+20]=4;put(m,owner+4,SOURCES[1]+192)
    if t==ACQUIRE and c.effects&16:m[owner+20]=(c.count+2)%5;put(m,owner+4,SOURCES[1]+224)
    if c.effects&32 and t!=IDENT:csr=(csr&~3)|((csr+1)&3)|4
    return csr
def reference(c,memory=None,args=None):
    m=fixture(c)if memory is None else dict(memory);cursor,owner,x,y,scale=arguments(c)if args is None else args;original=cursor;csr=c.fcsr;calls=[];observations=[];fps=[]
    def calc(fn,a,b):
        nonlocal csr
        value,csr=fp.calc(fn,a,b,csr);fps.append((fn,a,b));return value
    def call(t,args):
        nonlocal csr
        args=tuple(map(U,args));calls.append((t,args));observations.append((csr,encode(m)));csr=effect(m,c,t,args,csr)
        return c.random if t==RANDOM else(0x80000000 if c.failure else SOURCES[1]+96)if t==ACQUIRE else 0xa5000002
    if not calc(50,fp.bits(1.),read(m,FX)):
        x=calc(2,x,read(m,FX));y=calc(2,y,read(m,FY));scale=calc(2,scale,read(m,FX))
    call(IDENT,(owner+40+64*m[PAGE],))
    for offset,value in((48,x),(52,y),(56,fp.bits(-100.)),(0,scale),(20,scale),(40,scale)):put(m,owner+40+64*m[PAGE]+offset,value)
    call(UPDATE,(read(m,owner+36),))
    def command(a,b):
        nonlocal cursor
        put(m,cursor,a);put(m,cursor+4,b);cursor=U(cursor+8)
    for a,b in((0xda380003,p.SYMBOLS['D_80089470']),(0xda380007,p.SYMBOLS['D_800E0C38']),(0xde000000,p.SYMBOLS['D_80090110']),(0xfc12fe25,0xfffffbfd),(0xd9000000,0),(0xd9ffffff,0x00200404),(0xfa000000,0xffffffff)):command(a,b)
    command(0xfb000000,0xffffff00|(read(m,ALPHA,2)&255));command(0xf8000000,255)
    # Segment 3's opcode is committed before the live page/resource read.
    put(m,cursor,0xdb06000c);put(m,cursor+4,read(m,read(m,owner+36)+0x3e8+4*m[PAGE]));cursor=U(cursor+8)
    put(m,cursor,0xdb060004);put(m,cursor+4,read(m,owner+28));cursor=U(cursor+8)
    if owner==read(m,SELECT):
        countdown=(m[owner+21]-1)&255;m[owner+21]=countdown
        if countdown==0:countdown=(call(RANDOM,())&127)+15;m[owner+21]=countdown
        texture=call(ACQUIRE,(0x507 if countdown<7 else 0x508,0,3,0))
        if texture==0x80000000:return dict(memory=public(m),calls=calls,result=original,observations=observations,fcsr=csr,fp_events=fps)
        command(0xdb060018,texture);command(0xdb06001c,texture)
    index=0
    while index<m[owner+20]:
        put(m,cursor,0xde000000);put(m,cursor+4,read(m,owner+4+4*index));cursor=U(cursor+8);index+=1
    command(0xde000000,p.SYMBOLS['D_80090128'])
    return dict(memory=public(m),calls=calls,result=cursor,observations=observations,fcsr=csr,fp_events=fps)
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,args=None):
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=p.SYMBOLS,arguments=arguments(c)if args is None else args,connected=connected);self.c=c;self.fcsr=c.fcsr;self.condition=bool(c.fcsr&0x800000);self.fp_events=[];self.observations=[];self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(2,50):
            a,b=self.f[fs],self.f[ft];value,self.fcsr=fp.calc(fn,a,b,self.fcsr);self.fp_events.append((fn,a,b))
            if fn==50:self.condition=bool(value)
            else:self.f[fd]=value
            self.r[0]=0
        elif op==33:
            self.own_instruction=True
            try:v=self.get(U(self.r[fmt]+((w&65535)^32768)-32768),2);self.r[ft]=U((v^32768)-32768);self.r[0]=0
            finally:self.own_instruction=False
        else:super().execute(w)
    def record_call(self,t):
        assert t in ARITY,hex(t);args=tuple(map(U,self.arguments(ARITY[t])));self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append((self.fcsr,encode(self.memory)))
    def hook(self,t):
        args=self.calls[-1][1];self.fcsr=effect(self.memory,self.c,t,args,self.fcsr);self.condition=bool(self.fcsr&0x800000);value=self.c.random if t==RANDOM else(0x80000000 if self.c.failure else SOURCES[1]+96)if t==ACQUIRE else 0xa5000002
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
    def observable(self):return dict(memory=public(self.memory),calls=self.calls,result=U(self.r[2]),observations=self.observations,fcsr=self.fcsr,fp_events=self.fp_events)
    def preserved(self):return all(self.r[j]==self.initial_gpr[j]for j in(*range(16,24),26,27,28,29,30,31))and self.f[20:]==self.initial_fpr[20:]
def corpus(native=False):
    seed=0
    for selected in(0,1):
        for failure in(0,1):
            for countdown in(0,1,2,6,7,8,255):
                for page in(0,1):
                    for effects in(0,3,28,63):
                        yield Case(selected,failure,seed%5,countdown,page,effects,(0,127,128,0xffffffff)[seed%4],(0,1,255,256,0x8001,0xffff)[seed%6],fx=fp.bits(1.)if seed&1 else fp.bits(.625),phase=8*(seed&1),fcsr=seed%4,seed=seed);seed+=1
    values=(0,0x80000000,1,0x80000001,0x7f7fffff,0xff7fffff,fp.bits(1.0000001),fp.bits(-3.1415927))
    if not native:values+= (0x7f800000,0xff800000,0x7fc12345,0x7f812345)
    for value in values:
        for rm in range(4):
            for factor in(fp.bits(1.),fp.bits(.5),fp.bits(2.),fp.bits(-1.)):
                yield Case(x=value,y=value,scale=value,fx=factor,fy=factor,count=4,countdown=1,effects=3,fcsr=rm,seed=seed);seed+=1
def streams():
    out=[struct.unpack('>220I',(p.O/'original-target.bin').read_bytes())]
    for file in('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/file,p.FN);out.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(out)
def main():
    fp.main();programs=streams();seen=[set(),set(),set()];count=0
    for c in corpus():
        want=reference(c);ms=[Machine(w,c).run()for w in programs]
        for i,q in enumerate(ms):
            got=q.observable();keys=[k for k,v in got.items()if v!=want[k]];detail={k:(v,want[k])for k,v in got.items()if k not in('memory','observations')and v!=want[k]};delta=[(hex(a),v,want['memory'].get(a))for a,v in got['memory'].items()if v!=want['memory'].get(a)][:10]
            assert not keys and q.preserved(),(c,i,keys,detail,delta);seen[i]|={a for a in q.visits if ENTRY<=a<ENTRY+880}
        a,b=ms[0],ms[2];assert(a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.condition,a.trace,a.fp_events,a.calls,a.observations)==(b.memory,b.r,b.f,b.hi,b.lo,b.fcsr,b.condition,b.trace,b.fp_events,b.calls,b.observations);count+=1
    assert[len(v)for v in seen]==[220]*3,[len(v)for v in seen]
    row=dict(cases=count,executions=count*3,all_220_words_in_all_streams=True,five_o32_argument_words_including_stack_float=True,rounding_modes=4,normal_selected_failure_countdown_wrap_and_live_count_branches=True,live_page_resource_source_count_selection_alpha_and_helper_FP_effects=True,all_public_bytes_call_words_snapshots_result_and_preserved_registers_equal=True,normalized_every_physical_state_and_access_equal=True,FP_scope='masked SSE concrete cases; parametric whole-function proof separately covers arbitrary ordered FP outcomes',all_four_services_typed_opaque=True,hardware_exception_or_gameplay_acceptance_claimed=False,source_installed=False,matching_credit=0);(p.O/'semantic-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
