"""Independent byte reference and actual emitted-code execution for sound updates."""
from tools.experiments.game_sequence_sound_callback_150238d8_match import *
from dataclasses import dataclass,replace
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x150238D8;FREE=0x10004074
RECORD=0x150000;STATE=0x160000;OUTPUT=0x170000;VALUES=0x180000;MARK=0x190000
STEP=0x800BE9E4;CURRENT=0x800C35B0;END=0x800C3640;GEN=0x800C35E8;TABLE=0x800C3958;FADE=0x800C3C88;RATE=FADE+1
REGIONS=((STEP-16,48),(0x800C3500,2048),(RECORD-16,80),(STATE-16,48),(OUTPUT-16,64),(VALUES-16,2*256*68+32),(MARK,16))
ROOT_LABEL='candidate-final-v22';U=lambda n:n&0xFFFFFFFF

@dataclass(frozen=True)
class Case:
    seed:int=0
    phase:int=0
    group:int=0
    channel:int=1
    stop:int=0
    current:int=5
    end:int=10
    flags:int=0
    generation:int=5
    table:int=1
    remaining:int=100
    duration:int=100
    fadein:int=0
    fadeout:int=0
    volume:int=32767
    step:int=1
    fading:int=0
    rate:int=30
    pattern:int=0
    alias:int=0

def arguments(c):
    vol={1:RECORD+12,2:RECORD+16,3:STATE+4,5:CURRENT+4*c.group,7:STEP,8:FADE}.get(c.alias,OUTPUT)
    sound=STATE+4 if c.alias==4 else vol if c.alias==6 else OUTPUT+4
    return(RECORD,OUTPUT+8,vol,OUTPUT+12,OUTPUT+16,OUTPUT+20,sound)

def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-256,512)}
    for p,n in REGIONS:m.update({p+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    put(m,RECORD,0x1020,2)
    for off,v in((2,-300),(4,251),(6,-100)):put(m,RECORD+off,v,2)
    put(m,RECORD+12,0x13579BDF);put(m,RECORD+16,c.flags);put(m,RECORD+24,STATE)
    m[STATE]=c.group;m[STATE+1]=c.channel;m[STATE+2]=c.stop;m[STATE+14]=c.generation
    for off,v in((4,c.remaining),(6,c.duration),(8,c.fadein),(10,c.fadeout),(12,c.volume)):put(m,STATE+off,v,2)
    for g in range(2):
        put(m,CURRENT+4*g,c.current);put(m,END+4*g,c.end);m[GEN+g]=5;put(m,TABLE+4*g,VALUES+g*256*68 if c.table else 0)
        for j in range(256):
            p=VALUES+(g*256+j)*68
            fs=((-32767.75,32767.,-8192.5,0.125),(-0.,0.,-0.,-0.),(19.75,-2.875,53.5,1.125),(65535.5,-65536.25,32768.75,-0.5))[c.pattern%4]
            for off,v in zip((0,4,8,56),fs):put(m,p+off,bits(v+(j%3 if c.pattern!=1 else 0.)))
    put(m,STEP,c.step);m[FADE]=c.fading;m[RATE]=c.rate
    return m

def public(m):return{p:v for p,v in m.items()if not STACK-256<=p<STACK+512}
def wire(m):return b''.join(bytes(m[p+i]for i in range(n))for p,n in REGIONS)
def release_effect(m):put(m,MARK,0x13579BDF);m[STATE+15]^=0x55
def reference(initial,c):
    m=dict(initial);writes=[];calls=[];record,_,volume,_,_,_,sound=arguments(c);state=read(m,record+24)
    def store(p,v,n=4):put(m,p,U(v),n);writes.append(('W',p,n,v&((1<<(8*n))-1)))
    def release():
        store(volume,0);store(sound,0,2);calls.append((FREE,(state,)));release_effect(m);return m,calls,1,writes
    group=m[state]
    if m[state+2] and signed(read(m,CURRENT+4*group))>=signed(read(m,END+4*group)):return release()
    if read(m,record+16)&128:return release()
    if m[state+14]==m[GEN+group] and read(m,TABLE+4*group):
        def value():return read(m,TABLE+4*m[state])+68*m[state+1]
        store(record+2,math.trunc(floating(read(m,value()))),2)
        p=value();v=bits(floating(read(m,p+56))+floating(read(m,p+4)));store(record+4,math.trunc(floating(v)),2)
        store(record+6,math.trunc(floating(read(m,value()+8))),2)
    remaining=read(m,state+4,2)
    if remaining!=65535:
        step=signed(read(m,STEP))
        if step<remaining:store(state+4,U(remaining-step),2)
        else:return release()
    base=read(m,state+12,2);store(volume,base)
    fade=read(m,state+10,2);remaining=read(m,state+4,2)
    if remaining<fade:
        if remaining:store(volume,U(base*remaining)//fade)
    else:
        fade=read(m,state+8,2)
        if fade:
            duration=read(m,state+6,2)
            if duration-fade<remaining:store(volume,U(read(m,volume)*U(duration-remaining))//fade)
    if read(m,state+4,2)!=65535 and m[FADE]:
        store(volume,U(read(m,volume)*m[RATE])//30)
        if signed(read(m,STEP))>=m[RATE]:return release()
    return m,calls,0,writes

class Oracle(FactoryOracle):
    def __init__(self,words,c,initial=None,entry=ENTRY,connected=None,args=None):
        super().__init__(words,fixture(c)if initial is None else initial,c,entry=entry,s={},arguments=arguments(c)if args is None else args,connected=connected);self.before=self.r[:];self.before_f=self.f[:]
    def record_call(self,t):
        assert t==FREE,hex(t);a=tuple(map(U,self.arguments(1)));self.calls.append((t,a));self.events.append(('CALL',t,a));assert a==(STATE,)
    def hook(self,t):
        assert t==FREE;release_effect(self.memory)
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.r[2]=0xDEADBEEF;self.hi=0xA5000010;self.lo=0xA5000011

def compare(words,c,initial=None):
    initial=fixture(c)if initial is None else initial;want,calls,result,writes=reference(initial,c);m=Oracle(words,c,initial);m.run()
    a,b=public(m.memory),public(want);assert a==b,(c,'public',[(hex(p),a.get(p),b.get(p))for p in sorted(a.keys()|b.keys())if a.get(p)!=b.get(p)][:8])
    assert m.calls==calls and m.r[2]==result,(c,'calls/return',m.calls,calls,m.r[2],result)
    actual=[e for e in m.trace if e[0]=='W'and not STACK-256<=e[1]<STACK+512];assert actual==writes,(c,'ordered writes',actual,writes)
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:],(c,'saved ABI')
    return m

def cases():
    rows=[Case(stop=s,current=a,end=b,flags=f,generation=g,table=t)for s,a,b,f,g,t in itertools.product((0,1,128,255),(-2147483648,-1,5,2147483647),(-2147483648,5,10,2147483647),(0,128,0x80000000,0xFFFFFFFF),(4,5),(0,1))if(s+a+b+f+g+t)%31==0]
    rows +=[Case(remaining=r,step=t,fadein=i,fadeout=o,duration=d,fading=f,rate=z,volume=v)for r,t,i,o,d,f,z,v in itertools.product((0,1,29,30,31,65534,65535),(-2147483648,-65537,-65536,-1,0,1,29,30,31,65535,2147483647),(0,1,30,65535),(0,1,30,65535),(0,100,65535),(0,1),(0,1,30,128,255),(0,32767,65535))if(r*3+t*5+i*7+o*11+d*13+f*17+z*19+v*23)%997==0]
    rows +=[Case(channel=j,generation=g,table=t,pattern=p,alias=a,remaining=r,fadein=30,fadeout=15,fading=1,rate=z)for j,g,t,p,a,r,z in itertools.product((0,1,127,128,255),(4,5),(0,1),range(4),range(9),(1,17,99,65535),(0,1,30,255))if(j+g+t+p+a+r+z)%173==0]
    rows +=[Case(remaining=r,step=t,fadein=i,fadeout=o,rate=z,fading=f,alias=a,pattern=p)for r,t,i,o,z,f,a,p in((0,-1,0,65535,30,0,0,0),(0,-65536,0,30,30,0,0,0),(100,1,30,0,30,0,0,0),(100,1,30,15,30,1,0,0),(5,1,30,15,1,1,0,0),(65535,1,30,0,0,1,0,1),(100,1,0,0,30,1,8,2))]
    return[replace(c,seed=j,group=j%2,phase=8 if j&1 else 0,pattern=c.pattern if c.pattern else j%4)for j,c in enumerate(rows)]

def main():
    dest=O/'model-v7.json';assert not dest.exists();truth=struct.unpack('>182I',(O/'original-target.bin').read_bytes());raw=bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),SYMBOLS);vis=set();rows=cases()
    for j,c in enumerate(rows):
        for label,words in(('retail',truth),('raw',raw)):
            m=compare(words,c)
            if label=='retail':vis.update(m.visits)
        if j%100==0:print('CASES',j,flush=True)
    (O/'cases-v7.json').write_text(json.dumps([c.__dict__ for c in rows],indent=2)+'\n')
    row=dict(passed=True,cases=len(rows),runs=2*len(rows),wire_bytes=sum(n for _,n in REGIONS),raw_words=len(raw),retail_words=182,frame=24,all_public_bytes_ordered_stores_void_release_arguments_return_saved_ABI_equal=True,finite_float_position_domain=True,integer_wrap_extreme_signed_frame_steps=True,unsigned_channels_generation_and_timer_widths=True,output_aliases=list(range(9)),cross_type_aliases_guest_only=[3,6,8],retail_words_visited=sum(ENTRY<=p<ENTRY+728 for p in vis),unvisited_retail_indices=[j for j in range(182)if ENTRY+4*j not in vis],source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
