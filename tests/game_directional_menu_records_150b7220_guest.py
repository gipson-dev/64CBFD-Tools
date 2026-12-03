"""Independent descriptor semantic screen; not full matching/FP/fault acceptance."""
import itertools,json,struct
from dataclasses import dataclass
from tools.experiments import game_directional_menu_records_150b7220_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x150B7220;CREATE=0x15169900;OUTPUT=0x70000
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
bits=lambda n:struct.unpack('>I',struct.pack('>f',float(S(n))))[0]
data=lambda m,a,n:bytes(m[a+i] for i in range(n))
syms={n:r[1] for _,n,r,_ in symbol_rows((p.B/'conker/build/conker.us.elf').read_bytes()) if n}
WIDTH=syms['D_800BE638'];ASSET=syms['D_80091924']
@dataclass(frozen=True)
class Case:
    x:int=100;y:int=80;size:int=0x12348001;priority:int=0xabcd00ff;width:int=320;mutation:int=0;phase:int=0;seed:int=0;homes:bool=False
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-1024,1024)}
    m.update({OUTPUT+i:0x5a for i in range(4*256)});put(m,WIDTH,U(c.width));return m
def provider(m,c,packet,home,ordinal):
    if c.mutation:
        for i in range(60):m[packet+i]=(m[packet+i]+i*13+ordinal*17)&255
        put(m,WIDTH,0xa0000000+ordinal)
    if c.homes:
        for i in range(4):put(m,home+4*i,0xb1000000+ordinal*0x100+i)
    return 0x90000+ordinal*256
def reference(initial,c):
    m=dict(initial);packet=STACK+c.phase-128+68;home=STACK+c.phase;calls=[]
    x,y=U(c.x),U(c.y);width=read(m,WIDTH);extent=U(width-x) if S(x)<S(width)>>1 else x
    fields=[(0,ASSET,4),(8,U(x<<16)|(y&65535),4),(12,c.size,4),(20,c.size,2),(24,0,2),(36,0,2),(38,0,2),(40,4096,2),(42,4096,2),(44,16,2),(46,16,2),(48,7,1),(49,2,1),(50,255,1),(51,0,1),(52,0,1),(53,255,1),(54,7,1),(55,17,1)]
    for off,value,width in fields:put(m,packet+off,U(value),width)
    # Priority is the only incoming argument retail explicitly homes.
    put(m,home+12,U(c.priority))
    for ordinal in range(4):
        if ordinal==0:
            yy=U(y-extent);fields=[(16,U(x<<16)|(yy&65535),4),(57,0,1),(22,0,2),(28,bits(x),4),(32,bits(yy),4)]
        elif ordinal==1:
            yy=U(y+extent);fields=[(16,U(x<<16)|(yy&65535),4),(57,8,1),(32,bits(yy),4)]
        elif ordinal==2:
            xx=U(x-extent);fields=[(28,bits(xx),4),(16,U(xx<<16)|(y&65535),4),(57,4,1),(22,256,2),(32,bits(y),4)]
        else:
            xx=U(x+extent);fields=[(16,U(xx<<16)|(y&65535),4),(57,0,1),(28,bits(xx),4)]
        for off,value,width in fields:put(m,packet+off,U(value),width)
        priority=read(m,home+12);blob=data(m,packet,60);calls.append((CREATE,packet,priority,blob))
        for i,value in enumerate(blob):m[OUTPUT+ordinal*256+i]=value
        provider(m,c,packet,home,ordinal)
    return m,calls
class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;super().__init__(words,fixture(c),c,entry=ENTRY,s=syms,arguments=tuple(map(U,(c.x,c.y,c.size,c.priority))))
        self.initial=dict(self.memory);self.saved=tuple(self.r[16:24])+tuple(self.r[28:]);self.saved_fp=tuple(self.f[20:])
    def execute(self,w):
        if w>>26==17 and w>>21&31==20 and w&63==32:self.f[w>>6&31]=bits(self.f[w>>11&31]);self.r[0]=0
        else:super().execute(w)
    def record_call(self,target):
        assert target==CREATE;packet,priority=map(U,self.arguments(2));self.calls.append((target,packet,priority,data(self.memory,packet,60)))
    def hook(self,target):
        ordinal=len(self.calls)-1;packet=self.calls[-1][1];blob=self.calls[-1][3]
        for i,value in enumerate(blob):self.memory[OUTPUT+ordinal*256+i]=value
        result=provider(self.memory,self.c,packet,STACK+self.c.phase,ordinal)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi=self.lo=0xdeadbeef;self.r[2]=result
def verify(words,c):
    m=Machine(words,c).run();expected,calls=reference(m.initial,c)
    assert m.calls==calls,('descriptor observations',c)
    public=lambda memory:{a:b for a,b in memory.items() if not STACK-1024<=a<STACK+1024}
    assert public(m.memory)==public(expected),('public memory',c)
    assert tuple(m.r[16:24])+tuple(m.r[28:])==m.saved and tuple(m.f[20:])==m.saved_fp
    return m
def main():
    streams=[bound_blob(*p.payload(p.O/name,p.FN),syms) for name in ('original-target.o','candidate52.o')]
    assert struct.pack('>116I',*streams[0])==(p.O/'original-target.bin').read_bytes()
    count=0;coverage=[set(),set()]
    values=(0,1,-1,159,160,320,0x7fffffff,0x80000000)
    for x,y,width,mutation in itertools.product(values,values,(0,1,320,-1,0x7fffffff,0x80000000),(0,1)):
        c=Case(x=x,y=y,width=width,mutation=mutation,phase=(count&1)*8,seed=count%5,size=(0,1,-1,0x12348001,0x7fffffff,0x80000000)[count%6],priority=(255,0xffffffff,0xabcd1234,0x80000000)[count%4])
        for i,words in enumerate(streams):coverage[i].update(verify(words,c).visits)
        count+=1
    wrong=streams[0][:];index=wrong.index(0x240d0008);wrong[index]^=1
    try:verify(wrong,Case())
    except AssertionError:control=True
    else:raise AssertionError('Ineffective flag negative')
    c=Case(homes=True);original=verify(streams[0],c)
    raw=Machine(streams[1],c).run();assert original.calls!=raw.calls
    report=dict(function=p.FN,cases=count,executions=count*2,streams=['original','candidate52'],all_four_full60_byte_descriptor_observations_equal=True,public_memory_and_saved_ABI_equal=True,provider_mutates_all_descriptor_bytes_and_width=True,effective_flag_control=control,effective_incoming_y_home_counterexample=True,coverage=[len(v&set(range(ENTRY,ENTRY+464,4))) for v in coverage],candidate_source_sha256=p.sha(p.O/'candidate52-source.c'),limitations='Nearest-even integer-to-single bits only; no FCSR, fault-prefix, native32, full caller, allocator implementation, padding, rebases or image qualification. Incoming y-home writes distinguish current raw C from retail; candidate is not installable.',source_installed=False,matching_credit=0)
    (p.O/'guest-screen.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
