"""Independent twelve-transform/two-line contracts and real private object homes."""
from tools.experiments.game_actor_edge_effect_150bd740_match import *
from dataclasses import dataclass
from functools import lru_cache
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_view_fov_transfer import fp
ENTRY=0x150bd740;TRANS=0x15143134;RAND=0x150ada68;LINE=0x1514c470
ACTOR=0x30000;MATRICES=(0x50000,0x50100);INPUTS=(0x8009ff40,0x8009ff70,0x8009ffa0)
U=lambda x:x&0xffffffff
@dataclass(frozen=True)
class Case:
    present:int=1
    matrix:int=1
    flags:int=255
    mode:int=1
    sample:int=0
    pattern:int=0
    mutate:int=0
    phase:int=0

def cases():
    import itertools
    for pattern,sample,flags,mode,mutate,phase in itertools.product(range(3),range(5),(0,1,255),(0,1,0x87654321),(0,1),(0,8)):
        yield Case(flags=flags,mode=mode,sample=sample,pattern=pattern,mutate=mutate,phase=phase)
    for present,matrix,flags,mode in itertools.product((0,1),(0,1),(0,255),(0,0xffffffff)):
        if not present or not matrix:yield Case(present=present,matrix=matrix,flags=flags,mode=mode,phase=8)

@lru_cache(maxsize=1)
def retail_inputs():
    return tuple((O/'inventory-v7'/(name+'.bin')).read_bytes()for name in ('D_8009FF40','D_8009FF70','D_8009FFA0'))
def fixture(c):
    home=STACK+c.phase;m={home+i:(i*17+c.pattern*31+165)&255 for i in range(-1536,256)}
    for base,size in ((ACTOR,0x400),(MATRICES[0],0x180)):
        m.update({base+i:(i*13+c.pattern*29+90)&255 for i in range(size)})
    for group,(base,blob)in enumerate(zip(INPUTS,retail_inputs())):
        m.update({base+i:v for i,v in enumerate(blob)})
        if c.pattern:
            for i in range(12):put(m,base+4*i,bits((i-5)*(group+1)*(0.125 if c.pattern==1 else -8.0)))
    put(m,ACTOR+0x1d4,MATRICES[0]if c.matrix else 0)
    return m
def homes(c,raw=False):
    h=STACK+c.phase
    return dict(first=h-48,second=h-96,third=h-144,firstDirection=h-(168 if raw else 172),secondDirection=h-(156 if raw else 160))
def public(m,c):
    h=STACK+c.phase
    return {a:b for a,b in m.items()if not h-1536<=a<h+256}
def transformed(values,matrix):
    second=matrix==MATRICES[1]
    return (fp(values[0],bits(3.25 if not second else -1.5),'add'),fp(values[1],bits(0.5 if not second else -2.0),'mul'),fp(values[2],bits(-4.0 if not second else 7.5),'sub'))
def mutate_transform(m,c,index):
    if c.mutate:
        put(m,ACTOR+0x1d4,MATRICES[(index+1)&1])
        group=(index+1)%3;point=(index//3+1)%4
        put(m,INPUTS[group]+12*point,bits((index-5)*1.25))
def sample(c,index):
    values=(0,0x80000000,0x3f000000,0x3f7fffff,0x3f800000)
    return values[(c.sample+index)%len(values)]
def mutate_random(m,c,outputs,index):
    if c.mutate and index==0:
        for at,axis,value in ((outputs[9],0,13.0),(outputs[10],1,-17.0),(outputs[11],2,19.0)):
            put(m,at+4*axis,bits(value))
def mutate_line(m,c,outputs,index):
    if c.mutate and index==0:
        put(m,outputs[0]+8,bits(-23.0));put(m,outputs[10],bits(29.0));put(m,outputs[11]+4,bits(31.0))

def reference(initial,c,raw=False):
    m=dict(initial);h=homes(c,raw);calls=[];points=[];lines=[];outputs=[]
    if not c.present or not c.matrix:return dict(memory=public(m,c),calls=calls,points=points,lines=lines,objects={})
    destinations=(h['first'],h['second'],h['third'])
    for i in range(4):
        for group in range(3):
            source=INPUTS[group]+12*i;out=destinations[group]+12*i;matrix=read(m,ACTOR+0x1d4)
            point=tuple(read(m,source+4*j)for j in range(3));points.append(point);outputs.append(out)
            calls.append((TRANS,(source,out,matrix)))
            for j,v in enumerate(transformed(point,matrix)):put(m,out+4*j,v)
            mutate_transform(m,c,len(outputs)-1)
    for index in range(2):
        direction=h['firstDirection'if index==0 else'secondDirection'];point=2+index
        for axis in range(3):put(m,direction+4*axis,fp(read(m,h['third']+12*point+4*axis),read(m,h['second']+12*point+4*axis),'sub'))
        calls.append((RAND,()))
        mutate_random(m,c,outputs,index)
        start,end=(2,3)if index==0 else(3,0)
        leading=tuple(read(m,h['first']+12*point+4*axis)for point in(start,end)for axis in range(3))
        count=fp(fp(sample(c,index),bits(6.0),'mul'),bits(14.0),'add')
        args=(*leading,count,13,0,0,direction,c.flags&255)
        calls.append((LINE,args));lines.append(tuple(read(m,direction+4*i)for i in range(3)))
        mutate_line(m,c,outputs,index)
    objects={name:bytes(m[address+i]for i in range(48 if name in('first','second','third') else 12))for name,address in h.items()}
    return dict(memory=public(m,c),calls=calls,points=points,lines=lines,objects=objects)

class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False):
        self.c,self.raw=c,raw;self.points=[];self.lines=[];self.outputs=[];self.random_count=0
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=(ACTOR if c.present else 0,c.flags,c.mode))
        self.initial=dict(self.memory);self.before_f=self.f[:]
    def record_call(self,target):
        if target==TRANS:
            args=tuple(self.arguments(3));self.points.append(tuple(read(self.memory,args[0]+4*j)for j in range(3)));self.outputs.append(args[1])
        elif target==RAND:args=();self.random_count+=1
        else:
            assert target==LINE,('unbounded service',hex(target))
            args=(self.f[12],self.f[14],self.r[6],self.r[7],*(read(self.memory,self.r[29]+4*i)for i in range(4,12)))
            self.lines.append(tuple(read(self.memory,args[10]+4*i)for i in range(3)))
        self.calls.append((target,tuple(map(U,args))));self.events.append(('CALL',target,tuple(map(U,args))))
    def hook(self,target):
        args=self.calls[-1][1]
        if target==TRANS:
            for j,value in enumerate(transformed(self.points[-1],args[2])):put(self.memory,args[1]+4*j,value)
            mutate_transform(self.memory,self.c,len(self.outputs)-1)
        elif target==RAND:mutate_random(self.memory,self.c,self.outputs,self.random_count-1)
        else:mutate_line(self.memory,self.c,self.outputs,len(self.lines)-1)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        if target==RAND:self.f[0]=sample(self.c,self.random_count-1)
    def verify(self):
        wanted=reference(self.initial,self.c,self.raw)
        assert self.calls==wanted['calls'],(self.c,'calls',self.calls,wanted['calls'])
        assert self.points==wanted['points']and self.lines==wanted['lines'],(self.c,'service values')
        assert public(self.memory,self.c)==wanted['memory'],(self.c,'public memory')
        for name,value in wanted['objects'].items():
            address=homes(self.c,self.raw)[name];assert bytes(self.memory[address+i]for i in range(len(value)))==value,(self.c,name)
        assert all(self.r[r]==self.before[r]for r in(*range(16,24),28,29,30))and self.f[20:]==self.before_f[20:]
        return self
@lru_cache(maxsize=1)
def streams():
    truth=struct.unpack('>133I',(O/'original-target.bin').read_bytes())
    raw=tuple(bound_blob(*payload(O/'candidate-v24-owner.o',FN),SYMBOLS))
    final=tuple(bound_blob(*payload(O/'selected-v12-generated.o',FN),SYMBOLS))
    assert truth==final and len(raw)==133
    return truth,raw,final
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.points,m.lines,m.trace)
def main():
    dest=O/'guest-v13.json';assert not dest.exists();count=0;covered=set()
    for c in cases():
        original,raw,final=[Machine(w,c,index==1).run().verify()for index,w in enumerate(streams())]
        assert state(original)==state(final),(c,'complete original/normalized state')
        assert public(original.memory,c)==public(raw.memory,c)and original.points==raw.points and original.lines==raw.lines
        covered.update(original.visits);count+=1
    visited=sum(ENTRY+4*i in covered for i in range(133));assert visited==133
    result=dict(passed=True,cases=count,executions=count*3,retail_words_visited=visited,raw_words=133,
        original_normalized_complete_states_and_access_traces_equal=True,raw_defined_public_state_and_private_object_values_equal=True,
        all12_transform_input_output_and_live_matrix_lanes_observed=True,both_mixed_float12_lane_calls_and_direction_values_observed=True,
        actual_array_homes_equal_raw_and_retail=True,direction_home_mapping_and_all_saved_register_lifetimes_checked=True,
        private_frame_and_raw_physical_RAM_identity_not_claimed=True,three_called_services_bounded_in_this_suite=True,
        caller_actual_helpers_escaped_direction_protocol_native_and_image_gates_still_required=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
