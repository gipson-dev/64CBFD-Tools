"""Independent word32 HUD contract and complete original/raw/padded execution."""
from pathlib import Path
from dataclasses import dataclass
import json,struct,sys
from tools.experiments import game_timed_hud_151ec1f0_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
ENTRY=0x151ec1f0;DRAW=0x151ed430;FINISH=0x15096934
SCENE=0x800be9f0;TIMER=0x800e0a90;COUNTER=0x800e0a74;LEVEL=0x800e0b97;FADE=0x800e0b96;STATE=0x800d2dab
BUFFERS=(0x30000,0x31000,0x32000);BASE=BUFFERS[0];IMAGES=(0x800917f8,0x80091804,0x80091810)
U=lambda v:v&0xffffffff
signed=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
@dataclass(frozen=True)
class Case:
    scene:int=0;timer:int=0;counter:int=0;level:int=0;fade:int=0;effects:int=0;alias:int=0;phase:int=0;seed:int=0
def fixture(c):
    m={STACK+c.phase+j:(j*17+c.seed*13+165)&255 for j in range(-1024,128)}
    for k,base in enumerate(BUFFERS):
        for j in range(256):put(m,base+4*j,0x5a000000|(k<<16)|j)
    for a,n in((SCENE,4),(TIMER,4),(COUNTER-4,16),(LEVEL-1,2),(STATE,1)):m.update({a+j:0xa5 for j in range(n)})
    put(m,SCENE,c.scene);put(m,TIMER,c.timer);put(m,COUNTER,c.counter);m[LEVEL]=c.level;m[FADE]=c.fade;m[STATE]=0x5a;return m
def public(m):return {a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}
def result(c,n,arg):
    if c.alias==0:return (BUFFERS[1],BUFFERS[2],BUFFERS[0]+256)[n-1]
    if c.alias==1:return BASE
    if c.alias==2:return U(arg-8)
    if c.alias==3:return BUFFERS[2]+32*n
    assert c.alias==4;return COUNTER-4
def effect(m,c,t,n):
    if t==DRAW and c.effects&1:
        m[LEVEL]=(m[LEVEL]+73*n)&255;put(m,TIMER,read(m,TIMER)^0x80000131);put(m,COUNTER,U(read(m,COUNTER)+19*n))
    if t==FINISH and c.effects&2:put(m,COUNTER,U((read(m,COUNTER)^0x800001eb)+1));m[LEVEL]^=0x5a
def reference(c,memory=None,cursor=BASE):
    m=fixture(c)if memory is None else dict(memory);calls=[];draws=0
    if read(m,SCENE)==0x21:return dict(memory=public(m),calls=calls,result=cursor,draws=0)
    def command(a,b):
        nonlocal cursor
        put(m,cursor,a);put(m,cursor+4,b);cursor=U(cursor+8)
    def draw(image,y,height):
        nonlocal cursor,draws
        draws+=1;calls.append((DRAW,(cursor,image,146,y,5,height,0x3f800000,0)));effect(m,c,DRAW,draws);cursor=result(c,draws,cursor)
    command(0xde000000,0x80090028);timer=read(m,TIMER)
    if signed(timer)>=301:alpha=max(0,signed(U((428-timer)*2)))
    else:alpha=min(signed(U(timer*8)),255)
    if alpha:
        command(0xfb000000,0xffffff00|(alpha&255));draw(IMAGES[0],99,6)
    command(0xfb000000,0xffffffff);draw(IMAGES[1],203,2);command(0xfcffd3ff,0xffa6ff7f);command(0xfb000000,0x20ff2000|m[LEVEL]);draw(IMAGES[2],203,2)
    calls.append((FINISH,(cursor,)));effect(m,c,FINISH,0);command(0xde000000,0x80087408);m[STATE]=0
    remaining=signed(U(490-read(m,COUNTER)))
    if remaining<0:remaining=0
    else:remaining=min(signed(U(remaining*16)),255)
    m[FADE]=(255-remaining)&255
    return dict(memory=public(m),calls=calls,result=cursor,draws=draws)
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,args=None):
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=p.SYMBOLS,arguments=(BASE,)if args is None else args,connected=connected)
        self.c=c;self.draws=0;self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def record_call(self,t):
        assert t in(DRAW,FINISH),hex(t);args=tuple(map(U,self.arguments(8 if t==DRAW else 1)));self.calls.append((t,args));self.events.append(('CALL',t,args))
    def hook(self,t):
        args=self.calls[-1][1]
        if t==DRAW:self.draws+=1;effect(self.memory,self.c,t,self.draws);value=result(self.c,self.draws,args[0]);n=8
        else:effect(self.memory,self.c,t,0);self.put(args[0],0xde000000,4);self.put(args[0]+4,0x80087408,4);self.put(STATE,0,1);value=args[0]+8;n=4
        for j in range(n):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
    def observable(self):return dict(memory=public(self.memory),calls=self.calls,result=U(self.r[2]),draws=self.draws)
    def preserved(self):return all(self.r[j]==self.initial_gpr[j]for j in(*range(16,24),26,27,28,29,30,31))and self.f[20:]==self.initial_fpr[20:]
def corpus(native=False):
    timers=(0,1,31,32,33,299,300,301,302,427,428,429,0x1fffffff,0x20000000,0x3fffffff,0x40000000,0x7fffffff,0x80000000,0x80000001,0xfffffffe,0xffffffff)
    counters=(0,1,473,474,475,489,490,491,0x7fffffff,0x80000000,0xffffffff)
    i=0
    for timer in timers:
        for counter in counters:
            for phase in(0,8):
                yield Case(0,timer,counter,(0,1,127,255)[i%4],(i*13)&255,i%4,(i//4)%4,phase,i);i+=1
    for scene in(0x21,0xffffffff,0x80000000):
        for j,timer in enumerate(timers):yield Case(scene,timer,counters[j%len(counters)],(j*71)&255,j,j%4,j%4,8*(j&1),j)
    for j in range(128):yield Case(0,U(j*0x9e3779b9),U(j*0x85ebca6b),j&255,255,j%4,j%4,8*(j&1),j)
    if not native:
        for j,timer in enumerate(timers):yield Case(0,timer,counters[j%len(counters)],j,255,j%4,4,8*(j&1),j)
def streams():
    original=struct.unpack('>126I',(p.O/'original-target.bin').read_bytes());out=[original]
    for name in('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/name,p.FN);out.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(out)
def main():
    programs=streams();coverage=[set(),set(),set()];count=0;controls=set()
    for c in corpus():
        wanted=reference(c);models=[Machine(w,c).run()for w in programs]
        for i,q in enumerate(models):assert q.observable()==wanted and q.preserved(),(c,i,q.calls,wanted['calls']);coverage[i]|=q.visits
        assert models[0].memory==models[2].memory and models[0].r==models[2].r and models[0].f==models[2].f and models[0].trace==models[2].trace
        count+=1
    assert [len(v)for v in coverage]==[126,125,126]
    row=dict(cases=count,executions=count*3,all_words_covered=[len(v)for v in coverage],word32_timer_wrap_and_both_saturation_stages=True,scene_skip_and_zero_optional_draw=True,callbacks_mutate_live_fields_and_return_overlapping_buffers=True,guest_counter_buffer_alias_cases=21,complete_public_memory_calls_result_and_preserved_registers_equal=True,normalized_all_physical_memory_registers_and_accesses_equal=True,image_and_finish_services_typed_opaque=True,hardware_or_full_original_helper_or_gameplay_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (p.O/'semantic-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
