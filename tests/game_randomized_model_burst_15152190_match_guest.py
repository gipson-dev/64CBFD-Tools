"""Independent burst protocol with live inputs, persistent packet and real homes."""
from tools.experiments.game_randomized_model_burst_15152190_match import *
from dataclasses import dataclass
from functools import lru_cache
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_view_fov_transfer import fp
ENTRY=0x15152190;INTEGER=0x150ada20;FLOAT=0x150ada68;HEADING=0x15143794;MODEL=0x15132a4c
INPUT=0x30000;RESOURCES=0x34000;SCALES=0x35000;HEAP=0x60000
U=lambda n:n&0xffffffff
signed16=lambda n:((n&65535)^32768)-32768
signed32=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
HOLES={*range(89,92),105,107,113,118,119,*range(120,124)}
@dataclass(frozen=True)
class Case:
    count:int=2
    count_range:int=2
    variants:int=5
    radius:int=0x42820000
    mode:int=0
    flags:int=255
    context:int=1
    sample:int=0
    mutate:int=0
    phase:int=0
    failure:int=0
    empty_arrays:int=0
def cases():
    import itertools
    for group,variants,mode,sample,mutation,phase in itertools.product(range(4),(1,3,7),(0,255),range(3),range(3),(0,8)):
        count,span=((0,0),(1,0),(2,2),(0,3))[group]
        yield Case(count,span,variants,(0,0x80000000,0x42820000)[sample],mode,(0,128,255)[sample],
            (0,0xffffffff,0x80000000)[sample],sample,mutation,phase,group%3)
    for byte in range(256):
        yield Case(1,0,5,(0x42820000,0x80000000,0xc1480000)[byte%3],byte,(byte*37)&255,
            (0xa5c3e187,0x7fffffff,0x80000000)[byte%3],byte%6,byte%3,8*(byte&1),byte%3)
    for mode,flags in((0xffffffff,0x12345680),(0x12340000,0xffffffff),(0x80000001,0),(0,255)):
        yield Case(0,0,0,0x80000000,mode,flags,0xdecafbad,5,0,8,1,1)
def packet_home(c,raw=False):return STACK+c.phase-(124 if raw else 128)
def root_arguments(c):return(INPUT,0 if c.empty_arrays else RESOURCES,0 if c.empty_arrays else SCALES,
    U(c.variants),c.radius,U(c.mode),U(c.flags),U(c.context))
def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.sample*31+165)&255 for i in range(-2048,256)}
    for base,size in((INPUT,128),(RESOURCES,64),(SCALES,64),(HEAP,0x1000)):
        m.update({base+i:(i*13+c.sample*29+90)&255 for i in range(size)})
    put(m,INPUT,U(c.count));put(m,INPUT+4,U(c.count_range))
    xyz=((0.,-0.,1.),(23.25,-19.5,6.125),(-256.,128.,-32.),(-0.,0.,-0.),(65536.,-65536.,.125),(-4.5,-29.75,3.5))[c.sample]
    for i,f in enumerate(xyz):put(m,INPUT+8+4*i,bits(f))
    vals=((20,(-32768,32767,-123,0,255,-1)[c.sample]),(22,(0,255,32767,1,7,31)[c.sample]),
        (24,(-40,0,32767,-32768,15,255)[c.sample]),(26,(0,20,1,32767,255,3)[c.sample]),
        (44,(-32768,32767,0,-1,12,255)[c.sample]),(46,(0,255,1,31,32767,7)[c.sample]))
    for off,value in vals:put(m,INPUT+off,value&65535,2)
    floats=((28,(11.,0.,-0.,-5.,.25,8192.)),(32,(8.,0.,-0.,16.,.125,2.)),
        (36,(.5,-0.,-1.,0.,1.25,-.25)),(40,(.125,0.,.5,-0.,.25,1.)),
        (48,(1.,-0.,.5,-1.,0.,2.)),(52,(.25,0.,-0.,.5,1.,-.125)),(56,(.25,-0.,0.,1.,2.,-.5)))
    for off,values in floats:put(m,INPUT+off,bits(values[c.sample]))
    resources=(17,0xffffffff,0x12348001,0x7fffffff,0x80000000,0xabcd0000,0xffff7fff)
    scales=(0.,-0.,.25,-1.,2.,.5,1.25)
    for i in range(16):put(m,RESOURCES+4*i,resources[i%7]);put(m,SCALES+4*i,bits(scales[i%7]))
    return m
def draw_integer(c,index):
    values=(0,1,0xffffffff,0x80000000,0x7fffffff,4,65535,65536,255,32768,32767)
    return values[(index*3+c.sample*2)%len(values)]
def draw_float(c,index):
    values=(0,0x80000000,0x3e800000,0x3f000000,0x3f7fffff,0x3f800000,0xbf000000)
    return values[(index*3+c.sample)%len(values)]
class Services:
    def __init__(self,m,c,home):
        self.memory=m;self.c=c;self.home=home;self.calls=[];self.records=[];self.masks=[];self.outputs=[];self.headings=[]
        self.ints=self.floats=self.heading_count=self.model_count=0
    def invoke(self,target,args):
        m,c=self.memory,self.c;self.calls.append((target,tuple(args)));integer=0;floating_result=None
        if target==INTEGER:
            assert not args;index=self.ints;integer=draw_integer(c,index);self.ints+=1
            if c.mutate&1:
                if index==0:put(m,INPUT,U(read(m,INPUT)+1))
                else:
                    put(m,INPUT+20,(read(m,INPUT+20,2)+1)&65535,2)
                    put(m,INPUT+24,(read(m,INPUT+24,2)-1)&65535,2)
        elif target==FLOAT:
            assert not args;floating_result=draw_float(c,self.floats);self.floats+=1
            if c.mutate&2:
                put(m,INPUT+48,fp(read(m,INPUT+48),bits(.125),'add'))
                for j in range(max(c.variants,0)):
                    put(m,RESOURCES+4*j,read(m,RESOURCES+4*j)^0x00100010)
                    put(m,SCALES+4*j,fp(read(m,SCALES+4*j),bits(.125),'add'))
        elif target==HEADING:
            assert len(args)==4;angle,pitch,radius,out=args
            assert U(signed16(angle))==angle and U(signed16(pitch))==pitch
            expected=self.home+(0x34 if self.heading_count%2==0 else 0x28);assert out==expected
            x=fp(radius,bits(((angle&255)-128)/256.),'mul');y=fp(radius,bits(((pitch&255)-128)/256.),'mul')
            values=(x,y,fp(x,y,'sub'))
            for i,value in enumerate(values):put(m,out+4*i,value)
            self.headings.append((tuple(args),values));self.heading_count+=1
            if c.mutate&1:put(m,INPUT+8,fp(read(m,INPUT+8),bits(.5),'add'))
        elif target==MODEL:
            assert tuple(args)==(self.home,3,255,0,c.flags&255,U(c.context))
            data=bytes(m[self.home+i]for i in range(124));mask=bytearray(0 if i in HOLES else 1 for i in range(124))
            if self.model_count and c.mutate&1:
                for i in(105,120,121,122,123):mask[i]=1
            assert sum(mask)in(112,117);self.records.append(data);self.masks.append(bytes(mask))
            success=c.failure==0 or(c.failure==2 and self.model_count%2==0)
            if success:
                integer=HEAP+self.model_count*0x100
                for i,value in enumerate(data):m[integer+i]=value
                self.outputs.append((integer,data,bytes(mask)))
            self.model_count+=1
            if c.mutate&1:
                put(m,self.home,fp(read(m,self.home),bits(.25),'add'))
                put(m,self.home+0x44,fp(read(m,self.home+0x44),bits(.125),'add'))
                put(m,self.home+0x50,read(m,self.home+0x50)^0x400000)
                put(m,self.home+0x78,0x12340000+self.model_count);m[self.home+0x69]=0x80+self.model_count
                put(m,INPUT,0);put(m,INPUT+4,0)
        else:raise AssertionError(('Unbounded service',hex(target)))
        return integer,floating_result
def semantic(initial,c,raw=False):
    m=dict(initial);h=packet_home(c,raw);s=Services(m,c,h)
    for off in(0,4,0x1c,0x20,0x24):put(m,h+off,bits(1.))
    put(m,h+0x44,0);put(m,h+0x50,(0x100000 if c.mode&255 else 0)|0x29e8)
    for off,value in((0x58,0),(0x60,255),(0x61,8),(0x62,0),(0x63,0),(0x64,0),(0x65,0),(0x66,0),(0x67,0),(0x68,2),(0x6a,0),(0x70,0)):m[h+off]=value
    put(m,h+0x5c,0);put(m,h+0x6c,0);put(m,h+0x72,12,2);put(m,h+0x74,21,2)
    ri=lambda:s.invoke(INTEGER,())[0]
    rf=lambda:s.invoke(FLOAT,())[1]
    first=ri();remaining=U(first%U(read(m,INPUT+4)+1)+read(m,INPUT));assert remaining<=8
    while remaining:
        first=ri();angle=U(signed16(first%(read(m,INPUT+22,2)+1)+signed16(read(m,INPUT+20,2))))
        second=ri();pitch=U(signed16(second%(read(m,INPUT+26,2)+1)+signed16(read(m,INPUT+24,2))))
        for i in range(3):put(m,h+0x10+4*i,fp(rf(),bits(360.),'mul'))
        r=rf();magnitude=fp(fp(r,read(m,INPUT+32),'mul'),read(m,INPUT+28),'add')
        s.invoke(HEADING,(angle,pitch,magnitude,h+0x34))
        for off in(0x40,0x48):
            r=rf();spread=read(m,INPUT+56);put(m,h+off,fp(fp(r,fp(spread,spread,'add'),'mul'),spread,'sub'))
        r=rf();put(m,h+0x4c,fp(fp(r,read(m,INPUT+40),'mul'),read(m,INPUT+36),'add'))
        first=ri();put(m,h+0x54,(first%(read(m,INPUT+46,2)+1)+signed16(read(m,INPUT+44,2)))&65535,2)
        s.invoke(HEADING,(angle,pitch,c.radius,h+0x28))
        for i in range(3):put(m,h+0x28+4*i,fp(read(m,h+0x28+4*i),read(m,INPUT+8+4*i),'add'))
        first=ri();selected=first%c.variants;put(m,h+0x56,read(m,RESOURCES+4*selected)&65535,2)
        r=rf();scale=fp(read(m,SCALES+4*selected),fp(read(m,INPUT+48),fp(r,read(m,INPUT+52),'mul'),'add'),'mul')
        put(m,h+12,scale);put(m,h+8,read(m,h+12));s.invoke(MODEL,(h,3,255,0,c.flags&255,U(c.context)));remaining-=1
    return s
def public(m,c):
    h=STACK+c.phase;return{a:b for a,b in m.items()if not h-2048<=a<h+256}
class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False):
        self.c=c;self.raw=raw
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=root_arguments(c))
        self.initial=dict(self.memory);self.before_f=self.f[:];self.services=Services(self.memory,c,packet_home(c,raw))
    def record_call(self,target):
        counts={INTEGER:0,FLOAT:0,HEADING:4,MODEL:6};assert target in counts,hex(target)
        a=tuple(self.arguments(counts[target]));self.calls.append((target,a));self.events.append(('CALL',target,a))
    def hook(self,target):
        integer,flt=self.services.invoke(target,self.calls[-1][1])
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=integer
        if flt is not None:self.f[0]=flt
    def verify(self):
        ref=semantic(self.initial,self.c,self.raw);s=self.services
        assert self.calls==ref.calls and s.records==ref.records and s.masks==ref.masks and s.headings==ref.headings,(self.c,'protocol')
        assert public(self.memory,self.c)==public(ref.memory,self.c),(self.c,'public memory')
        assert all(self.r[r]==self.before[r]for r in(*range(16,24),28,29,30))and self.f[20:]==self.before_f[20:]
        assert(s.ints,s.floats,s.heading_count)==(1+4*s.model_count,8*s.model_count,2*s.model_count)
        return self
@lru_cache(maxsize=1)
def streams():
    truth=struct.unpack('>228I',(O/'original-target.bin').read_bytes())
    raw=tuple(bound_blob(*payload(O/'candidate-v10-owner.o',FN),SYMBOLS))
    normal=tuple(bound_blob(*payload(O/'selected-v11-generated.o',FN),SYMBOLS));assert truth==normal
    return truth,raw,normal
def state(m):
    s=m.services;return(m.memory,m.r,m.f,m.hi,m.lo,m.calls,s.records,s.masks,s.headings,s.outputs,m.condition)
def comparable(m):
    s=m.services;home=packet_home(m.c,m.raw)
    calls=[(t,tuple(('packet+'+hex(a-home))if(t==MODEL and i==0)or(t==HEADING and i==3)else a for i,a in enumerate(args)))for t,args in m.calls]
    records=[bytes(b for b,keep in zip(data,mask)if keep)for data,mask in zip(s.records,s.masks)]
    mem=public(m.memory,m.c)
    for address,data,mask in s.outputs:
        for i,keep in enumerate(mask):
            if not keep:mem.pop(address+i)
    return mem,calls,records,s.masks
def main():
    dest=O/'guest-v12.json';assert not dest.exists();count=records=0;seen=set();largest=0
    for c in cases():
        words=streams();m=[Machine(words[0],c).run().verify(),Machine(words[1],c,True).run().verify(),Machine(words[2],c).run().verify()]
        assert state(m[0])==state(m[2])and m[0].trace==m[2].trace,(c,'original/normalized full state and traces')
        assert comparable(m[0])==comparable(m[1]),(c,'raw defined values and mapped homes')
        seen.update(m[0].visits);count+=1;records+=m[0].services.model_count*3;largest=max(largest,m[0].services.model_count)
    visited=sum(ENTRY+4*i in seen for i in range(228))
    unreachable=[i for i,w in enumerate(streams()[0])if ENTRY+4*i not in seen]
    assert all(streams()[0][i]==0x0007000d for i in unreachable),unreachable
    result=dict(passed=True,cases=count,executions=count*3,model_records=records,maximum_models_per_case=largest,
        original_words_visited=visited,unreachable_preserved_BREAK7_indices=unreachable,
        original_normalized_complete_returned_states_and_access_traces_equal=True,
        raw_defined_public_and_packet_values_equal_with_real_frame_home_mapping=True,
        raw_copied_unwritten_packet_residue_not_asserted=True,all_saved_GPR_FPR_lifetimes_preserved=True,
        all256_mode_and_priority_bytes_full_contexts_and_full_word_RNG_values_checked=True,
        zero_count_NULL_arrays_valid_empty_case_live_inputs_tables_and_persistent_packet_mutations_checked=True,
        four_services_bounded_here=True,portable_fault_FCSR_and_hardware_behavior_not_claimed=True,
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
