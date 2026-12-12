"""Concrete signed-vertex, layout and public-alias checks against original words."""
from tools.experiments.game_plane_slope_solver_1510e388_match import *
from dataclasses import dataclass
from functools import lru_cache
from collections import Counter
import itertools,random
from tools.tests.test_game_planar_direction_match import PlanarOracle,Case as ParentCase,plane_components,divide
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x1510E388;POINTERS=0x120000;PACKED=0x130000;OUTPUT=0x140000
REGIONS=((POINTERS,128),(PACKED,64),(OUTPUT,64))
assert all(p+n<=STACK-512 or p>=STACK+256 for p,n in REGIONS),hex(STACK)
@dataclass(frozen=True)
class Case:
    vertices:tuple
    style:int=1
    alias:int=0
    phase:int=0
    layout:int=0
def geometry():
    base=[((0,0,0),(1,0,0),(0,0,1)),((0,0,0),(1,3,0),(0,4,1)),((0,0,0),(0,1,1),(1,4,0)),((0,0,0),(0,1,0),(0,0,0)),((-3,-2,1),(2,7,9),(10,-6,-4)),((32767,-32768,0),(-32768,32767,1),(0,0,-2)),((1,2,3),(1,2,3),(1,2,3)),((-32768,-32768,-32768),(32767,32767,32767),(0,1,0)),((-32768,0,-32768),(32767,1,32766),(32766,-1,32765)),((0,0,0),(32767,32767,32766),(32766,32766,32765))]
    for v in base:
        yield from itertools.permutations(v)
    rng=random.Random(0x1510E388)
    for i in range(256):
        values=[rng.randrange(-32768,32768)for _ in range(9)]
        if i%4==0:values[0]=values[3]=values[6]
        if i%8==0:values[2]=values[5]=values[8]
        yield tuple(tuple(values[3*j:3*j+3])for j in range(3))
def cases():
    for vertices in geometry():
        for style,phase in itertools.product(range(4),(0,8)):yield Case(vertices,style=style,phase=phase)
    for vertices,alias,layout,style,phase in itertools.product(tuple(geometry())[:60],(1,2,3),(0,1,2),(1,2,3),(0,8)):yield Case(vertices,style,alias,phase,layout)
def arguments(c):
    first,second=(OUTPUT,OUTPUT+4)if c.alias==0 else(OUTPUT,OUTPUT)if c.alias==1 else(PACKED+4,OUTPUT+4)if c.alias==2 else(OUTPUT,POINTERS)
    return(POINTERS if c.style in(2,3)else 0,PACKED if c.style in(1,3)else 0,first,second)
def fixture(c):
    memory={STACK+i:(i*17+0xA5)&255 for i in range(-512,256)}
    for p,n in REGIONS:memory.update({p+i:(i*13+0x5A)&255 for i in range(n)})
    for i,vertex in enumerate(c.vertices):
        at=POINTERS+32+16*i if c.layout==0 else PACKED+6*i if c.layout==1 else POINTERS+32
        put(memory,POINTERS+4*i,at)
        for axis,value in enumerate(vertex):put(memory,at+axis*2,value&65535,2);put(memory,PACKED+i*6+axis*2,value&65535,2)
    return memory
def vertices_for(memory,c):
    if not c.style:return None
    points=[PACKED+6*i for i in range(3)]if c.style in(1,3)else[read(memory,POINTERS+4*i)for i in range(3)]
    signed=lambda n:(n^32768)-32768
    return tuple(tuple(signed(read(memory,p+2*j,2))for j in range(3))for p in points)
def reference(initial,c):
    memory=dict(initial);args=arguments(c);vertices=vertices_for(memory,c);sp=STACK+c.phase
    put(memory,sp+8,args[2]);put(memory,sp+12,args[3])
    first,second=(0,0)if vertices is None else plane_components(vertices)
    if vertices is None:put(memory,args[3],second);put(memory,args[2],first)
    else:put(memory,args[3],second);put(memory,args[2],first)
    return memory,first,second
def wire(memory,c):return b''.join(bytes(memory[p+i]for i in range(n))for p,n in REGIONS)+bytes(memory[STACK+c.phase+i]for i in range(8,16))
@lru_cache(None)
def original_words():return struct.unpack('>171I',(O/'original-target.bin').read_bytes())
@lru_cache(None)
def raw_words():return tuple(bound_blob(*payload(O/'candidate-v9-owner.o',FN),SYMBOLS))
class Machine(PlanarOracle):
    def __init__(self,words,memory,c,args=None,entry=ENTRY,connected=None,ends=()):
        super().__init__(words,memory,ParentCase(phase=c.phase),args or arguments(c),entry=entry,connected=connected,ends=ends)
        self.entry_registers=self.r[:];self.entry_FPRs=self.f[:]
def main():
    dest=O/'guest-v14.json';assert not dest.exists()and json.loads((O/'normalization-v13.json').read_bytes())['passed'];count=0;seen=[set(),set()];returns=Counter();examples={}
    for c in cases():
        initial=fixture(c);expected,a,b=reference(initial,c);pair=[]
        for index,words in enumerate((original_words(),raw_words())):
            m=Machine(words,initial,c).run();seen[index]|=m.visits;assert wire(m.memory,c)==wire(expected,c),(index,c,hex(a),hex(b));assert not m.calls
            assert all(m.r[j]==m.entry_registers[j]for j in(*range(16,24),28,29,30,31));assert m.f[20:]==m.entry_FPRs[20:]
            pair.append(m)
        assert pair[0].r[2]==pair[1].r[2]and pair[0].r[2]in(0,1),c
        if not c.style:assert pair[0].r[2]==0
        returns[pair[0].r[2]]+=1;examples.setdefault(pair[0].r[2],c);count+=1
    root=set(range(ENTRY,ENTRY+684,4));row=dict(passed=True,cases=count,executions=count*2,original_and_raw_public_wire_equal=True,public_wire_bytes=264,oracle_STACK=hex(STACK),fixture_regions=REGIONS,geometry_regions_disjoint_from_private_frame_and_incoming_homes=True,independent_previous_plane_component_reference=True,signed_halfword_extremes_and_near_collinear_values=True,packed_indirect_both_and_NULL=True,packed_precedence=True,overlapping_outputs_inputs_and_pointer_table=True,noncontiguous_repeated_and_packed_indirect_pointers=True,SP_phases=[0,8],original_words_reached=len(seen[0]&root),raw_words_reached=len(seen[1]&root),unreached_original=sorted((p-ENTRY)//4 for p in root-seen[0]),unreached_raw=sorted((p-ENTRY)//4 for p in root-seen[1]),returns=dict(returns),all_saved_GPR_FPR_SP_RA_restored=True,private_frame_and_incoming_home_aliases_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
