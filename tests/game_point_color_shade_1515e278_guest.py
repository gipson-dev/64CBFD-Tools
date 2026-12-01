from tools.experiments import game_point_color_shade_1515e278_packet as target_packet
"""Full target, real color helper, optional real lookup and both original callers."""
from dataclasses import dataclass,replace
import hashlib,itertools,json,struct
from tools.experiments import game_point_color_shade_1515e278_compile as r
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_effect_position_payload import complete
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ENTRY,QUERY,COLOR,PRED=0x1515E278,0x1515EB84,0x1515E43C,0x150A1DA0
R0,R1,N0,N1,OUT,ALT,ALT2=0x20000,0x21000,0x30000,0x30100,0x50000,0x50100,0x50200
PALETTE=(0,0xFFFFFFFF,0x00010203,0x80FF00FF,0x7F010500,0x010080FE)
u32=lambda x:x&0xFFFFFFFF
signed=lambda x:((x&0xFFFFFFFF)^0x80000000)-0x80000000
def put(m,p,v,n=4,written=None):
    for i,b in enumerate((v&((1<<(8*n))-1)).to_bytes(n,'big')):
        m[p+i]=b
        if written is not None:written.add(p+i)
def get(m,p,n=4):return int.from_bytes(bytes(m[p+i]for i in range(n)),'big')
def byte(m,p,v,written=None):put(m,p,v,1,written)
def public(m):return{p:v for p,v in m.items()if not STACK-2048<=p<STACK+2048}
@dataclass(frozen=True)
class Case:
    coords:tuple=(0x80000000,0x7FFFFFFF,0xFEDCBA98)
    mask:int=0x80
    output:int=OUT
    shade:int=0xDEAD0020
    options:int=0x80000010
    answer0:int=R0
    answer1:int=R1
    mutation0:int=0
    mutation1:int=0
    phase:int=0
    seed:int=0
    scenario:int=1
    colors:tuple=()
def symbols():
    return dict(D_800DCD20=0x800DCD20,D_800DCD23=0x800DCD23,D_800DCD24=0x800DCD24,D_800DCD28=0x800DCD28,D_800DCD3C=0x800DCD3C,D_800DCD3D=0x800DCD3D,D_800DCD80=0x800DCD80,D_800DCD84=0x800DCD84,func_1515EB84=QUERY,func_1515E43C=COLOR,func_150A1DA0=PRED)
def fixture(c,s=None):
    s=s or symbols();h=STACK+c.phase;m={STACK+i:(i*17+c.seed*11+165)&255 for i in range(-2048,2048)}
    for base,n in((R0,64),(R1,64),(N0,64),(N1,64),(OUT,64),(ALT,64),(ALT2,64),(s['D_800DCD20']-16,160)):
        m.update({base+i:(i*29+c.seed*37+91)&255 for i in range(n)})
    colors=c.colors or(PALETTE[c.seed%6],PALETTE[(c.seed+2)%6],PALETTE[(c.seed+3)%6])
    put(m,R0+24,colors[0]);put(m,R0+28,PALETTE[(c.seed+1)%6]);put(m,R1+24,colors[1]);put(m,R1+28,colors[2])
    for p in(R0,R1):m[p+20]=0;m[p+21]=96
    put(m,N0,N1);put(m,N0+4,R0);put(m,N1,0);put(m,N1+4,R1)
    put(m,s['D_800DCD80'],0 if c.scenario==0 else N0);put(m,s['D_800DCD84'],0 if c.scenario==0 else N1)
    if c.scenario==2:m[R0+20]=1
    if c.scenario==3:m[R0+21]=0;put(m,R0+24,0x80010203)
    if c.scenario==7:m[R0+20]=m[R1+20]=1
    for i,v in enumerate((0,127,255)):m[s['D_800DCD20']+i]=v
    m[s['D_800DCD3C']]=(0,1,128,255)[c.seed%4];m[s['D_800DCD3D']]=(0,1,128,255)[(c.seed+1)%4]
    for i,v in enumerate((c.output,c.shade,c.options,c.output)):put(m,h+16+4*i,v)
    return m
def effects(m,c,h,s,stage,written=None):
    bits=(c.mutation0,c.mutation1)[stage]
    if bits&1:
        put(m,R0+24,PALETTE[(c.seed+stage+1)%6],written=written);put(m,R1+28,PALETTE[(c.seed+stage+3)%6],written=written)
        for i in range(3):
            byte(m,s['D_800DCD20']+i,0x31+i*37+stage*19,written);byte(m,s['D_800DCD24']+i,0xF1-i*41,written);byte(m,s['D_800DCD28']+i,0x80+i*59,written)
        byte(m,s['D_800DCD3C'],255 if stage else 1,written);byte(m,s['D_800DCD3D'],0 if stage else 128,written)
        p=get(m,h+16);byte(m,p,m[p]^(0x55+stage),written);byte(m,p+2,m[p+2]^(0xAA-stage),written)
    if bits&2:
        for i,v in enumerate((0x12345678,0xFEDCBA98,0x80000000,0xAA550081)):put(m,h+4*i,v,written=written)
        put(m,s['D_800DCD80'],N1,written=written);put(m,s['D_800DCD84'],N0,written=written)
    if bits&4:put(m,h+16,ALT2 if stage else ALT,written=written)
    if bits&8:put(m,h+20,get(m,h+20)^0x60,written=written);put(m,h+24,get(m,h+24)^0x10,written=written)
def predicate(m,c,h,s,stage,record,written=None):
    effects(m,c,h,s,stage,written)
    if c.scenario==5 and record==R0:put(m,N0+4,R1,written=written)
    return int(c.scenario==6 or c.scenario==4 and record==R0)
def reference(initial,c,s=None,full_query=False):
    s=s or symbols();h=STACK+c.phase;m=dict(initial);written=set();calls=[]
    for i,v in enumerate((*c.coords,c.mask)):put(m,h+4*i,v,written=written)
    def lookup(args,stage):
        calls.append((s['func_1515EB84'],tuple(map(u32,args))))
        if not full_query:
            effects(m,c,h,s,stage,written);return(c.answer0,c.answer1)[stage]
        node=args[4]
        while node:
            record=get(m,node+4);packed=get(m,record+24)
            if m[record+20]==0 and(args[3]==0 or(packed>>24)&args[3])and(m[record+21]>>2==24 or packed>>31==0):
                actor=h-96-(32 if stage else 0)-0x360+0x34
                calls.append((s['func_150A1DA0'],(actor,record,0)))
                if not predicate(m,c,h,s,stage,record,written):return get(m,node+4)
            node=get(m,node)
        return 0
    record=lookup((*c.coords,c.mask,get(m,s['D_800DCD80'])),0);output=get(m,h+16)
    if record:
        for i in range(3):byte(m,output+i,get(m,record+24)>>(8*i),written)
    else:
        scale=256-(((get(m,h+20)>>5)&3)<<6);source=s['D_800DCD20'];end=s['D_800DCD23']
        while True:
            byte(m,output,m[source]*scale>>8,written);output+=1;source+=1
            if source==end:break
    coords=tuple(get(m,h+4*i)for i in range(3));options=get(m,h+24)
    if options&16:
        p,a,b,extra0,extra1=h-96+76,h-96+72,h-96+80,h-96+71,h-96+70
        mask=get(m,h+12);calls.append((s['func_1515E43C'],(*coords,mask,p,a,extra0,extra1)))
        record=lookup((*coords,0,get(m,s['D_800DCD84'])),1)
        if record:
            for out,off in((p,24),(a,28)):
                for i in range(3):byte(m,out+i,get(m,record+off)>>(8*i),written)
            byte(m,extra0,get(m,record+28)>>24,written);byte(m,extra1,get(m,record+24)>>24,written)
        else:
            for out,name in((p,'D_800DCD24'),(a,'D_800DCD28')):
                for i in range(3):byte(m,out+i,m[s[name]+i],written)
            byte(m,extra0,m[s['D_800DCD3C']],written);byte(m,extra1,m[s['D_800DCD3D']],written)
        output=get(m,h+16)
        for i in range(3):
            old=m[output];factor=(old+((255-old)*m[extra0]>>8))&255
            byte(m,b+i,m[p+i]*factor>>8,written)
            old=m[output];factor=(old+((255-old)*m[extra1]>>8))&255
            byte(m,output,m[a+i]*factor>>8,written)
            value=(m[b+i]*7>>3)+m[output];byte(m,output,min(value,255),written);output+=1
    return m,calls,written

class Oracle(FactoryOracle):
    def __init__(self,words,memory,c=Case(),s=None,entry=ENTRY,connected=None,arguments=None,full_query=False):
        self.s=s or symbols();self.home=STACK+c.phase;self.query_stage=-1;self.query_inputs=[];self.snapshots=[];self.full_query=full_query
        super().__init__(words,memory,c,entry=entry,s=self.s,connected=connected,arguments=(*c.coords,c.mask,c.output,c.shade,c.options)if arguments is None else arguments)
        self.hi,self.lo,self.condition=0x89ABCDEF,0x76543210,False
    def record_call(self,t):
        if t==self.s['func_1515EB84']:
            self.query_stage+=1;assert self.query_stage<2
            args=tuple(map(u32,self.arguments(5)));self.query_inputs.append(args)
        elif t==self.s['func_1515E43C']:args=tuple(map(u32,self.arguments(8)))
        elif t==ENTRY:args=tuple(map(u32,self.arguments(7)));self.home=self.r[29]
        else:
            assert t==self.s['func_150A1DA0'],hex(t);args=tuple(map(u32,self.arguments(3)));p=args[0]
            values=tuple(get(self.memory,p+i)for i in(20,24,28,44,48,52,384))
            floats=tuple(struct.unpack('>I',struct.pack('>f',float(signed(v))))[0]for v in self.query_inputs[self.query_stage][:3])
            assert values==(*floats,*floats,floats[1]),(values,floats)
            self.snapshots.append(values)
        self.calls.append((t,args));self.events.append(('CALL',t,args))
    def hook(self,t):
        c=self.case;s=self.s;stage=self.query_stage
        if t==s['func_1515EB84']:
            effects(self.memory,c,self.home,s,stage);answer=(c.answer0,c.answer1)[stage]
        else:
            assert t==s['func_150A1DA0'];record=self.calls[-1][1][1];answer=predicate(self.memory,c,self.home,s,stage,record)
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=u32(answer)

def load():
    s={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    images=[]
    for path in(r.O/'replay-original-target.o',r.O/'selected-owner.o',(target_packet.ROOT/target_packet.MANIFEST['object']if target_packet.installed()else r.O/'selected-generated-owner.o')):
        data,refs=r.payload(path,r.FN);images.append(tuple(r.bound_blob(data,refs,s)))
    assert struct.pack('>113I',*images[0])==(r.O/'original-func_1515E278.bin').read_bytes()and images[0]==images[2]
    color=struct.unpack('>66I',(r.O/'original-func_1515E43C.bin').read_bytes());query=struct.unpack('>61I',(r.O/'original-func_1515EB84.bin').read_bytes())
    return images,dict(zip(range(COLOR,COLOR+264,4),color)),dict(zip(range(QUERY,QUERY+244,4),query))
def compare(c,images,color,query=None,initial=None):
    initial=fixture(c)if initial is None else initial;connected=dict(color)
    if query:connected.update(query)
    expected,calls,written=reference(initial,c,full_query=bool(query));models=[]
    for body in images:
        m=Oracle(body,initial,c,connected=connected,full_query=bool(query)).run()
        assert m.calls==calls,('Calls',c,m.calls,calls)
        assert public(m.memory)==public(expected),('Public memory',c)
        assert all(m.memory[p]==expected[p]for p in written),('Semantic object bytes',c,[(hex(p),m.memory.get(p),expected[p])for p in written if m.memory.get(p)!=expected[p]][:6])
        models.append(m)
    original,raw,canonical=models
    assert complete(original)==complete(canonical),('Canonical full state',c)
    assert original.memory==raw.memory and original.calls==raw.calls and original.f==raw.f and(original.hi,original.lo,original.condition)==(raw.hi,raw.lo,raw.condition),('Raw semantic/private state',c)
    assert all(a==b for i,(a,b)in enumerate(zip(original.r,raw.r))if i not in(6,7,9)),('Raw non-temporary register',c)
    return original
def cases():
    for seed,shade,enable in itertools.product(range(32),range(4),(0,16)):
        yield Case(mask=(0,1,0x80,0xFFFFFFFF)[seed%4],shade=0xDEAD001F|(shade<<5),options=0x80000000|enable,answer0=(0,R0,R1)[seed%3],answer1=(0,R0,R1)[seed//3%3],mutation0=seed%16,mutation1=(seed*7)%16,seed=seed,phase=(seed&1)*8)
    for p,answer,phase in itertools.product((R0+24,R0+25,R0+26,R0+28,R1+24,R1+28,0x800DCD20,0x800DCD21,0x800DCD22,0x800DCD24,0x800DCD28),(0,R0,R1),(0,8)):
        yield Case(output=p,answer0=answer,answer1=R1,seed=(p+answer)&31,phase=phase)
    for phase,off,answer in itertools.product((0,8),(0,4,8,12,20,24,-26,-25,-24,-23,-20,-19,-16,-15),(0,R0)):
        yield Case(output=STACK+phase+off,answer0=answer,answer1=R1,seed=off&31,phase=phase,colors=(0x00100500,0x00FFFFFF,0x00FFFFFF))
    yield Case(colors=(0xFFFFFFFF,0x00FFFFFF,0x00FFFFFF))

def main():
    target_packet.prepare()
    images,color,query=load();visits=set();count=connected_count=caller_count=0
    for c in cases():m=compare(c,images,color);visits.update(m.visits);count+=1
    assert set(range(ENTRY,ENTRY+452,4))<=visits
    for scenario,mask,phase,mutation in itertools.product(range(8),(0,1,0x80,0xFFFFFFFF),(0,8),(0,1)):
        c=Case(mask=mask,scenario=scenario,seed=scenario,phase=phase,mutation0=mutation,mutation1=mutation)
        compare(c,images,color,query);connected_count+=1
    for which,enable,phase,answer in itertools.product((0,1),(0,16),(0,8),(0,R0)):
        h=STACK+phase;output=h+0x118 if which==0 else OUT;c=Case(output=output,options=enable,phase=phase,answer0=answer,seed=which)
        initial=fixture(c);models=[]
        if which==0:
            start,end=0x1515D940,0x1515D968;begin=0x1515D914;blob=(r.O/'original-caller-func_1515D914.bin').read_bytes()
            for off,value in zip((0x140,0x144,0x148,0x160,0x14C),(*c.coords,c.mask,c.shade)):put(initial,h+off,value)
        else:
            start,end=0x1515E8C0,0x1515E8E8;begin=0x1515E888;blob=(r.O/'original-caller-func_1515E888.bin').read_bytes()
            for off,value in zip((0x80,0x88,0x8C),(c.mask,c.shade,c.options)):put(initial,h+off,value)
        caller=struct.unpack('>'+str((end-start)//4)+'I',blob[start-begin:end-begin])
        for body in(images[0],images[2]):
            code=dict(color);code.update(query);code.update(zip(range(ENTRY,ENTRY+452,4),body));code[end]=0
            m=Oracle(caller,initial,c,entry=start,connected=code,arguments=(*c.coords,c.mask),full_query=True)
            if which==0:m.r[18]=enable
            else:m.r[16],m.r[17],m.r[18],m.r[19]=*c.coords,c.output
            m.code=WindowCode(m.code,m);m.code.ends=(end,)
            try:m.run()
            except WindowBoundary:pass
            else:raise AssertionError('Caller window did not reach its boundary')
            assert m.calls[0]==(ENTRY,tuple(map(u32,(*c.coords,c.mask,c.output,c.shade,c.options))))
            models.append(m)
        assert complete(models[0])==complete(models[1]);caller_count+=1
    controls=[]
    for label,index,value,c in [
        ('wrong-scale',27,0x240F00FF,Case(answer0=0,options=0,shade=0)),
        ('wrong-first-mask',11,0x00003825,Case(mask=0x80,options=0)),
        ('wrong-primary-alpha',84,0x93B80047,Case()),
        ('wrong-seven-eighths',65,0x240A0006,Case(colors=(0xFFFFFFFF,0x00008040,0x00000000))),
        ('wrong-clamp',105,0x240700FE,Case(colors=(0xFFFFFFFF,0x00FFFFFF,0x00FFFFFF))),
        ('stale-output-home',60,0x8FA4007C,Case(mutation1=4)),
    ]:
        bad=list(images[0]);bad[index]=value
        try:compare(c,(tuple(bad),tuple(bad),tuple(bad)),color)
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective guest control',label))
    q=dict(function=r.FN,direct_cases=count,direct_executions=count*3,connected_lookup_cases=connected_count,connected_lookup_executions=connected_count*3,original_caller_windows=2,caller_cases=caller_count,caller_executions=caller_count*2,executions=count*3+connected_count*3+caller_count*2,all113_target_words_reached=True,real_color_helper_words=66,real_lookup_words=61,lookup_predicate_is_bounded_provider=True,seven_query_float_fields_checked=True,all7_root_and8_color_arguments_checked=True,full_canonical_state_memory_GPR_FPR_HILO_equal=True,raw_public_private_memory_calls_FPR_HILO_equal=True,raw_difference_only_dead_o32_registers=[6,7,9],incoming_home_mutations_and_private_color_aliases=True,effective_instruction_controls=controls,source_installed=target_packet.installed(),matching_credit=0,scope='Guest ISA and bounded providers; no FCSR, fault-prefix, full-parent or gameplay acceptance')
    (r.O/'replay-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
