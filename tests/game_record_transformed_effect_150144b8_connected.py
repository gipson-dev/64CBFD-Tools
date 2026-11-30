"""Original dispatcher, rotation/point/direction, factory and memcpy instructions."""
from tools.experiments import game_record_transformed_effect_150144b8_packet as target_packet
from dataclasses import replace
from unittest.mock import patch
import itertools,json,math,struct
from tools.tests import game_record_transformed_effect_150144b8_reference as g
from tools.experiments.game_actor_classifier_candidates import sections
CALLER=0x15013000;TABLE=0x80082e30;COUNT=0x800d3094;BASE=0x800d3098;ACCUM=0x800dcdc4;SUM=0x800dcd90
SIN=0x150ad780;COS=0x150ad78c;ALLOC=0x15167a68;ZERO=0x100226f0
def coefficients():
    address,data=sections(g.O/'baseline/conker/build/conker.us.elf')['.game_data'];rom=(g.R/'conker/conker.us.bin').read_bytes();out=[]
    for p in(0x8009f6c0,0x800a56bc,0x800a56c0):
        raw=data[p-address:p-address+4];off=0x2275e0+p-0x80082b20;assert raw==rom[off:off+4];out.append(g.floating(int.from_bytes(raw,'big')))
    return out
COEFS=coefficients()
def trig(t,bits):
    x=g.floating(bits);return g.bits(math.sin(x)if t==SIN else math.cos(x))
def angle(x,y):return g.bits(g.rounded(g.floating(x)*0.25)-g.rounded(g.floating(y)*0.5))
def rotation(c):
    r=g.rounded;angles=[r(g.floating(v)*COEFS[0])for v in(c.rx,c.ry,0)];pairs=[(g.floating(trig(SIN,g.bits(x))),g.floating(trig(COS,g.bits(x))))for x in angles];(sx,cx),(sy,cy),(sz,cz)=pairs
    # Every product/add follows the original single-precision expression tree.
    values=[r(sy*sz),r(sy*cz),-cy,0,r(r(r(cx*cy)*sz)-r(sx*cz)),r(r(r(cx*cy)*cz)+r(sx*sz)),r(cx*sy),0,r(r(r(sx*cy)*sz)+r(cx*cz)),r(r(r(sx*cy)*cz)-r(cx*sz)),r(sx*sy),0,0,0,0,1]
    return list(map(g.bits,values))
def direction(point):
    r=g.rounded;x,y,z=map(g.floating,point);length=g.bits(math.sqrt(r(r(x*x)+r(z*z))))
    a=angle(point[0],point[2]);b=angle(length,point[1]);yaw=g.bits(g.floating(a)*COEFS[1]);pitch=g.bits(r(g.floating(b)*COEFS[2])-90.0)
    return yaw,pitch,[(g.ATAN,(point[0],point[2])),(g.ATAN,(length,point[1]))]
class Connected(g.Oracle):
    def __init__(self,words,c,empty=False,null=False):
        super().__init__(words,c);self.entry=CALLER;self.current_pc=CALLER
        for name,entry in(('func_15013000',CALLER),('func_150A8050',g.MATRIX),('func_150A7960',g.VECTOR),('func_15145974',g.ANGLES),('func_15149130',g.FACTORY),('memcpy',g.COPY)):
            b=(g.O/(name+'-original.bin')).read_bytes();self.code.update(zip(range(entry,entry+len(b),4),struct.unpack('>%dI'%(len(b)//4),b)))
        for p,n in((COUNT-16,48),(BASE-16,48),(ACCUM-16,48),(SUM-16,48),(TABLE-16,160),(0x8009f6c0-16,48),(0x800a56bc-16,48)):
            self.memory.update({p+i:(i*29+90)&255 for i in range(n)})
        for p,v in((COUNT,0 if empty else 1),(BASE,c.record),(ACCUM,0x87654321),(SUM,0x421c0000),(TABLE+80,0 if null else g.ENTRY)):
            g.put(self.memory,p,v)
        for p,v in zip((0x8009f6c0,0x800a56bc,0x800a56c0),COEFS):g.put(self.memory,p,g.bits(v))
        self.initial=dict(self.memory);self.r[4]=0xabcdef01
    def record_call(self,t):
        if t in(SIN,COS):a=(self.f[12],)
        elif t in(CALLER,g.ENTRY,ALLOC,ZERO):a=tuple(map(g.u32,self.arguments({CALLER:0,g.ENTRY:1,ALLOC:6,ZERO:2}[t])))
        else:return super().record_call(t)
        self.calls.append((t,a));self.events.append(('CALL',t,a))
    def hook(self,t):
        if t not in(SIN,COS,g.ATAN,ALLOC,ZERO):return super().hook(t)
        a=self.calls[-1][1];value=0xa5000002;float_result=None
        if t in(SIN,COS):float_result=trig(t,a[0])
        elif t==g.ATAN:float_result=angle(*a)
        elif t==ALLOC:value=self.c.output if self.c.outcome else 0
        else:
            assert a[1]==16
            for i in range(16):g.store(self.memory,a[0]+i,0,1)
        # The handwritten rotation kernel keeps A0 in the unused third home.
        # Its one-float trig callees may spill only their declared argument.
        homes=1 if t in(SIN,COS)else 2 if t in(g.ATAN,ZERO)else 4
        for i in range(homes):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=g.u32(value);self.hi,self.lo=0xa5000010,0xa5000011
        if float_result is not None:self.f[0]=float_result
def expected(c,initial,raw=False,empty=False,null=False):
    memory=dict(initial);g.put(memory,ACCUM,0);g.put(memory,SUM,0)
    if empty or null:return g.public(memory),[],[]
    # Model helper values from independent float expressions, not guest output.
    p=0x18000;temp={p+i:0 for i in range(64)}
    for i,v in enumerate(rotation(c)):g.put(temp,p+i*4,v)
    point=g.transform(temp,p,(0,g.bits(100.0),0));yaw,pitch,angle_calls=direction(point)
    cm=replace(c,phase=c.phase-40,yaw=yaw,pitch=pitch,atan=angle(g.bits(float(c.h0)),g.bits(float(c.h1))))
    model=g.Semantics(cm,initial=memory,raw=raw)
    with patch.object(g,'matrix_values',rotation):model.run()
    calls=[(g.ENTRY,(c.record,))]
    for t,args in model.calls:
        calls.append((t,args))
        if t==g.MATRIX:
            for value in(c.rx,c.ry,0):
                v=g.bits(g.floating(value)*COEFS[0]);calls.extend([(SIN,(v,)),(COS,(v,))])
        elif t==g.ANGLES:calls+=angle_calls
        elif t==g.FACTORY:
            calls.append((ALLOC,(35,0,96,1,255,1)))
            if c.outcome:calls.append((ZERO,(c.output+20,16)))
    return g.public(model.m),calls,model.observed
def main():
    target_packet.prepare()
    streams=g.streams();visits=[set()for _ in streams];count=0
    for rx,ry,dims,mode,flag,outcome,phase,random in itertools.product((0,20,-90),(0,45),((23,-17),(-32768,32767)),(0,2),(0,4),(0,1),(0,8),(0,0xffffffff)):
        c=g.Case(rx=g.bits(float(rx)),ry=g.bits(float(ry)),h0=dims[0],h1=dims[1],mode=mode,flag=flag,outcome=outcome,phase=phase,random=random);machines=[]
        for i,w in enumerate(streams):
            m=Connected(w,c);wanted=expected(c,m.initial,raw=i==1);failure=g.finish(m);assert failure is None,(i,c,failure,m.calls)
            assert(g.public(m.memory),m.calls,m.observed)==wanted,(i,c,'connected effects/calls',m.calls,wanted[1])
            assert all(m.r[j]==m.initial_gpr[j]for j in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
            visits[i].update(m.visits);machines.append(m)
        assert g.state(machines[0])==g.state(machines[2]);count+=1
    for empty,null in((True,False),(False,True)):
        for i,w in enumerate(streams):
            c=g.Case();m=Connected(w,c,empty=empty,null=null);assert g.finish(m)is None;assert(g.public(m.memory),m.calls,m.observed)==expected(c,m.initial,empty=empty,null=null)
            visits[i].update(m.visits)
    regions={'caller':(CALLER,45),'target':(g.ENTRY,165),'rotation':(g.MATRIX,84),'point':(g.VECTOR,40),'direction':(g.ANGLES,38),'factory':(g.FACTORY,49),'copy':(g.COPY,11)}
    reached={n:len({p for p in visits[0]if a<=p<a+4*k})for n,(a,k)in regions.items()};assert reached['caller']==45 and reached['target']==151 and reached['rotation']==83 and reached['point']==40,reached
    q=dict(cases=count,executions=3*count,empty_or_null_callback_executions=6,original_words_present={n:k for n,(_,k)in regions.items()},original_words_reached=reached,actual_original_caller_rotation_point_direction_factory_memcpy_executed=True,external_trig_atan_PRNG_allocator_zero_hooks_explicit=True,independent_matrix_direction_packet_float_model_equal=True,original_guarded_complete_machine_and_trace_equal=True,full_provider_path_or_retail_trigonometric_accuracy_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
    (g.O/'replay-connected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
