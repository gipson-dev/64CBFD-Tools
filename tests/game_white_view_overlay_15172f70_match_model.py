"""Independent ordered overlay words and bounded software FCSR conversion paths."""
from tools.experiments.game_white_view_overlay_15172f70_match import *
from dataclasses import dataclass
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=0x15172F70;OUTPUT=0x50020;VIEW=0x70000;POINTER=0x800BE628;ALPHA=0x800DD2D0
U=lambda v:v&0xFFFFFFFF
VALUES=(0,0x80000000,1,0x80000001,0x3E800000,0xBF000000,0x3F7FFFFF,0x3F800000,0x3FC00000,0x437FFFFF,0x43800000,0x447FFFFF,0x44800000,0x4EFFFFFF,0x4F000000,0x4F000001,0x4F7FFFFF,0x4F800000,0xBF800000,0xCF000000,0x7F800000,0xFF800000,0x7FC12345,0xFFC12345)
@dataclass(frozen=True)
class Case:
    alpha:int=255
    values:tuple=(bits(0.),bits(216.),bits(0.),bits(292.))
    view:int=VIEW
    output:int=OUTPUT
    phase:int=0
    fcsr:int=0
    seed:int=0
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-256,256)}
    for p,n in((c.output-16,128),(VIEW-16,96),(POINTER-16,36),(ALPHA-16,33)):
        m.update({p+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for at,v in zip((0x24,0x28,0x2C,0x30),c.values):put(m,VIEW+at,v)
    put(m,POINTER,c.view);m[ALPHA]=c.alpha;return m
def wire(m,c):return bytes(m[c.output-16+i]for i in range(128))+bytes(m[VIEW-16+i]for i in range(96))+bytes(m[POINTER-16+i]for i in range(36))+bytes(m[ALPHA-16+i]for i in range(33))
def converted(raw):
    value=floating(raw)
    if not math.isfinite(value):return 0xFFFFFFFF
    n=math.trunc(value);return U(n)if 0<=n<2**32 else 0xFFFFFFFF
def reference(initial,c):
    m=dict(initial);trace=[];cursor=c.output;alpha=m[ALPHA];trace.append(('R',ALPHA,1,alpha))
    def load(p):v=read(m,p);trace.append(('R',p,4,v));return v
    def store(p,value):value=U(value);put(m,p,value);trace.append(('W',p,4,value))
    if alpha:
        for a,b in((0xD9E0FFFE,0),(0xD9FFFFFF,0x00200004),(0xE7000000,0),(0xE3000A01,0),(0xFA000000,0xFFFFFF00|alpha),(0xE200001C,0x00504340),(0xE3000C00,0),(0xE3000F00,0),(0xFCFFFFFF,0xFFFDF6FB)):
            store(cursor,a);store(cursor+4,b);cursor+=8
        p=load(POINTER);bottom=converted(load(p+0x28));right=converted(load(p+0x30));store(cursor,0xF6000000|((bottom&1023)<<2)|((right&1023)<<14))
        p=load(POINTER);top=converted(load(p+0x24));left=converted(load(p+0x2C));store(cursor+4,((top&1023)<<2)|((left&1023)<<14));cursor+=8
    return m,U(cursor),trace
class Oracle(FactoryOracle):
    def __init__(self,words,c,initial=None):
        super().__init__(words,fixture(c)if initial is None else initial,c,entry=ENTRY,s={},arguments=(c.output,),connected={});self.before=self.r[:];self.before_f=self.f[:];self.fcsr=self.initial_fcsr=c.fcsr
    def execute(self,w):
        op,rs,fn=w>>26,w>>21&31,w&63
        if op==17 and(rs in(2,6)or(rs==16 and fn==36)):AreaOracle.execute(self,w)
        else:super().execute(w)
    def record_call(self,t):raise AssertionError(('Leaf unexpectedly calls',hex(t)))
    def hook(self,t):raise AssertionError(('Leaf unexpectedly calls opaque helper',hex(t)))
def state(m):return(m.r,m.f,m.memory,m.trace,m.calls,m.events,m.hi,m.lo,m.condition,m.fcsr,m.current_pc,m.delay_of)
def compare(words,c,initial=None):
    initial=fixture(c)if initial is None else initial;want,end,events=reference(initial,c);m=Oracle(words,c,initial);m.run()
    assert m.r[2]==end and m.memory==want and m.trace==events,(c,'output/return/ordered trace')
    assert not m.calls and all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:]and m.fcsr==c.fcsr,(c,'ABI/FCSR')
    return m
def cases():
    rows=[]
    def add(**kw):
        n=len(rows);rows.append(Case(seed=n,phase=8 if n&1 else 0,fcsr=(0,3,0xA5A50003)[n%3],**kw))
    for alpha in range(256):
        for pattern in range(4):add(alpha=alpha,values=tuple(VALUES[(alpha+pattern*7+j*5)%len(VALUES)]for j in range(4)))
    for alpha in range(256):add(alpha=alpha,values=(bits(0.),bits(216.),bits(0.),bits(292.+alpha*0.5)))
    for field,v,alpha in itertools.product(range(4),VALUES,(1,127,255)):
        vals=[bits(0.),bits(216.),bits(0.),bits(292.)];vals[field]=v;add(alpha=alpha,values=tuple(vals))
    for alpha in(0,):
        for vals in((0x7FC12345,)*4,(0x7F800000,)*4,(0xFFFFFFFF,)*4):add(alpha=alpha,view=0,values=vals)
    return rows
def main():
    dest=O/'model-v8.json';assert not dest.exists();truth=struct.unpack('>219I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v7-owner.o',FN),SYMBOLS));assert truth==raw
    rows=cases();visited=set();native=0
    for c in rows:
        a=compare(truth,c);b=compare(raw,c);assert state(a)==state(b);visited.update(a.visits)
        if not c.alpha or all(math.isfinite(floating(v))and 0<=floating(v)<2**32 for v in c.values):native+=1
    missing=set(range(ENTRY,ENTRY+219*4,4))-visited
    # Report actual gaps first; validate their structural dead-code status below.
    for pc in missing:
        i=(pc-ENTRY)//4;assert i>=2;prev=truth[i-2];assert prev>>26==4 and prev>>21&31==prev>>16&31==0,('Unexpected unvisited word',i,hex(prev))
    controls=[]
    for name,i,change,c in(
        ('geometry-state',2,lambda w:w^1,Case()),
        ('rectangle-bottom-field',70,lambda w:(w&~65535)|0x30,Case(values=(bits(3.),bits(7.),bits(11.),bits(13.)))),
        ('rectangle-coordinate-width',104,lambda w:(w&~65535)|0x1FF,Case(values=(bits(3.),bits(1023.),bits(11.),bits(13.)))),
        ('alpha-gate',4,lambda w:w^(1<<26),Case(alpha=0))):
        good=compare(truth,c);assert ENTRY+4*i in good.visits;bad=list(truth);bad[i]=change(bad[i]);rejected=False
        try:compare(tuple(bad),c)
        except(AssertionError,KeyError):rejected=True
        assert rejected,('Ineffective control',name);controls.append(dict(name=name,index=i,actually_visited=True))
    row=dict(passed=True,cases=len(rows),runs=2*len(rows),wire_bytes=293,defined_native_domain_cases=native,all256_alpha_bytes=True,four_unsigned_float_conversion_paths=True,bounded_nontrapping_FCSR_software_model=True,FCSR_restored=True,raw_original_all_registers_RAM_FP_and_trace_literal_equal=True,all_public_words_and_return_independent_reference_equal=True,original_instructions_visited=len(visited),unreachable_duplicate_conversion_indices=sorted((p-ENTRY)//4 for p in missing),effective_controls=controls,zero_alpha_null_view_no_dereference=True,finite_nonnegative_less_than_2pow32_native_conversion_domain=True,hardware_FCSR_or_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
