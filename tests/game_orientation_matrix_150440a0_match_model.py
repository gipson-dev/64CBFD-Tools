"""Independent ordered float32 matrix model and the literal original sqrt leaf."""
from tools.experiments.game_orientation_matrix_150440a0_match import *
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
ENTRY=0x150440A0;SQRT=0x10026530;OUTPUT=0x60000
U=lambda v:v&0xFFFFFFFF

@dataclass(frozen=True)
class Case:
    values:tuple=tuple(map(bits,(3.25,-7.5,11.25,17.5,9.0,-23.0,.25,1.,-.125)))
    seed:int=0
    phase:int=0

def matrix_address(c):return getattr(c,'address',OUTPUT)
def wire(m,c):return bytes(m[matrix_address(c)-16+i]for i in range(96))
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-512,1024)}
    p=matrix_address(c)
    m.update({p-16+i:(i*29+c.seed*11+0x5A)&255 for i in range(96)})
    return m

def add(a,b):return bits(floating(a)+floating(b))
def sub(a,b):return bits(floating(a)-floating(b))
def mul(a,b):return bits(floating(a)*floating(b))
def reference(initial,c):
    m=dict(initial);calls=[];observations=[]
    def normalize(vector,sign):
        length2=add(add(mul(vector[0],vector[0]),mul(vector[1],vector[1])),mul(vector[2],vector[2]));length=floating(length2)
        assert math.isfinite(length)and length>0,('Outside bounded nondegenerate native domain',c)
        calls.append((SQRT,(length2,)));observations.append((length2,wire(m,c)))
        divisor=bits(math.sqrt(length));inverse=bits(float(sign)/floating(divisor));return tuple(mul(v,inverse)for v in vector)
    def cross(a,b):return(sub(mul(a[1],b[2]),mul(a[2],b[1])),sub(mul(a[2],b[0]),mul(a[0],b[2])),sub(mul(a[0],b[1]),mul(a[1],b[0])))
    eye,target,up=c.values[:3],c.values[3:6],c.values[6:9]
    backward=normalize(tuple(sub(a,b)for a,b in zip(target,eye)),-1)
    right=normalize(cross(up,backward),1);corrected_up=normalize(cross(backward,right),1)
    values=(*right,0,*corrected_up,0,*backward,0,*eye,bits(1.0))
    for i,v in enumerate(values):put(m,matrix_address(c)+4*i,v)
    return m,calls,observations

@lru_cache(maxsize=1)
def helper_code():
    pin=json.loads((O/'interface-v5.json').read_bytes())['complete_sqrt_helper'];p=O/'original-helper-sqrtf.bin';assert sha(p)==pin['SHA256'];words=struct.unpack('>4I',p.read_bytes());return dict(zip(range(SQRT,SQRT+16,4),words))

class Oracle(FactoryOracle):
    def __init__(self,words,c,initial=None):
        super().__init__(words,fixture(c)if initial is None else initial,c,entry=ENTRY,s={},arguments=(matrix_address(c),*c.values),connected=helper_code())
        self.r[2]=U(0xD0123400+c.seed);self.f[1]=U(0x7FA50000+c.seed);self.before=self.r[:];self.before_f=self.f[:];self.observations=[]
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==4:
            self.f[w>>6&31]=bits(math.sqrt(floating(self.f[w>>11&31])));return
        return super().execute(w)
    def record_call(self,t):
        assert t==SQRT,hex(t);a=(self.f[12],);self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append((a[0],wire(self.memory,self.case)))
    def hook(self,t):raise AssertionError(('Unexpected opaque helper',hex(t)))

def compare(words,c,initial=None):
    initial=fixture(c)if initial is None else initial;want,calls,observations=reference(initial,c);m=Oracle(words,c,initial);m.run()
    assert wire(m.memory,c)==wire(want,c),(c,'matrix/canaries',[(i,a,b)for i,(a,b)in enumerate(zip(wire(m.memory,c),wire(want,c)))if a!=b][:8])
    assert m.calls==calls,(c,'three sqrt arguments',m.calls,calls)
    assert m.observations==observations,(c,'every pre-write callback matrix snapshot')
    assert all(m.r[i]==m.before[i]for i in(2,*range(16,24),28,29,30,31))and m.f[1]==m.before_f[1]and m.f[20:]==m.before_f[20:],(c,'saved ABI/incidental GP2 and FP1')
    assert all(m.memory[a]==v for a,v in initial.items()if not STACK-512<=a<STACK+1024 and not matrix_address(c)<=a<matrix_address(c)+64)
    return m

def cases():
    rows=[]
    # Every sign choice on the seven zero input coordinates for each valid
    # orthogonal axis pair, including both direction signs. No degenerate norm.
    for axis,sign,upaxis,upsign,zero_mask in itertools.product(range(3),(-1,1),range(3),(-1,1),range(128)):
        if axis==upaxis:continue
        values=[0]*9;values[3+axis]=bits(float(sign));values[6+upaxis]=bits(float(upsign));zeros=[i for i in range(9)if i not in(3+axis,6+upaxis)]
        for bit,i in enumerate(zeros):values[i]=0x80000000 if zero_mask>>bit&1 else 0
        n=len(rows);rows.append(Case(tuple(values),n,8 if n&1 else 0))
    state=0xD00D1234
    while len(rows)<3328:
        values=[]
        for i in range(9):state=U(state*1664525+1013904223);values.append(bits(((state>>8)%8193-4096)/16.0))
        c=Case(tuple(values),len(rows),8 if len(rows)&1 else 0)
        try:reference(fixture(c),c)
        except AssertionError:continue
        rows.append(c)
    for exponent in(-30,-12,-1,0,1,12,30):
        scale=2.0**exponent;v=tuple(map(bits,(0.,-0.,0.,scale,2*scale,-3*scale,0.,1.,.25)));n=len(rows);rows.append(Case(v,n,8 if n&1 else 0))
    return rows

def main():
    dest=O/'model-v8.json';assert not dest.exists();assert json.loads((O/'selected-source-v7.json').read_bytes())['passed']
    truth=struct.unpack('>135I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v7-owner.o',FN),SYMBOLS));assert raw==truth;visited=set();rows=cases()
    for j,c in enumerate(rows):
        for label,words in(('original',truth),('raw',raw)):
            m=compare(words,c)
            if label=='original':visited.update(m.visits)
        if j%500==0:print('MATRIX_CASES',j,flush=True)
    row=dict(passed=True,cases=len(rows),runs=2*len(rows),all3072_nondegenerate_axis_signed_zero_patterns=True,generic_finite_cases=256,scale_extreme_cases=7,wire_bytes=96,all_matrix_bytes_canaries_three_sqrt_arguments_call_snapshots_saved_ABI_equal=True,actual_original_sqrt_leaf_connected=True,opaque_helpers=0,raw135_words_directly_equal_original=True,frame=72,original_words_visited=sum(ENTRY<=p<ENTRY+540 for p in visited),incidental_GPR2_and_FPR1_preserved=True,ordinary_domain_finite_nondegenerate_norms=True,FCSR_hardware_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
