"""Independent byte/float32 model for the complete menu animation callback."""
from tools.experiments.game_menu_frame_opacity_150b6e3c_match import *
from dataclasses import dataclass,replace
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
ENTRY=0x150B6E3C;RECORD=0x60000;TICKS=0x800BE9E4;IMAGE=0x80091918
U=lambda v:v&0xFFFFFFFF
S=lambda v:((v&0xFFFFFFFF)^0x80000000)-0x80000000
H=lambda v:((v&65535)^32768)-32768
sub=lambda a,b:bits(floating(a)-floating(b))

@dataclass(frozen=True)
class Case:
    mode:int=0
    gate:int=0
    cursor:int=0
    target:int=170
    y:int=bits(200.)
    ticks:int=1
    limit:int=8
    opacity:int=255
    seed:int=0
    phase:int=0
    address:int=RECORD

def wire(m,c):return bytes(m[c.address-16+i]for i in range(272))+bytes(m[TICKS+i]for i in range(4))

def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-512,1024)}
    m.update({c.address-16+i:(i*29+c.seed*11+0x5A)&255 for i in range(272)})
    for at,v,n in((0x10,0x50000,4),(0x18,c.gate,4),(0x1C,c.target,4),(0x20,c.mode,4),(0x26,c.cursor,2),(0x30,c.y,4)):
        put(m,c.address+at,U(v),n)
    m[c.address+0x40]=5;m[c.address+0x41]=c.limit;m[c.address+0x45]=c.opacity
    put(m,TICKS,U(c.ticks));return m

def reference(initial,c):
    m=dict(initial);p=c.address
    def g(at):return read(m,p+at)
    def y():return g(0x30)
    def alpha(multiplier):
        d=sub(y(),bits(170.))
        if floating(y())<170.:d^=0x80000000
        v=floating(d);assert math.isfinite(v)and 0<=v<2147483648.,('Outside finite signed-truncation domain',c,v)
        amount=math.trunc(v);opacity=S(255-U(amount*multiplier));m[p+0x45]=max(opacity,0)&255
    ticks=S(read(m,TICKS));assert -2147483648<=ticks*3<=2147483647,('Outside signed product domain',c)
    mode=S(g(0x20));gate=S(g(0x18));cursor=H(read(m,p+0x26,2))
    if mode!=0 and gate==cursor:
        target=S(g(0x1C));target_bits=bits(float(target));d=sub(y(),target_bits)
        if floating(y())<floating(target_bits):d^=0x80000000
        if not floating(bits(float(ticks*3)))<floating(d):
            put(m,p+0x30,target_bits)
            if target==170:
                opacity=S(m[p+0x45]+U(ticks<<3))
                if opacity>=256:
                    opacity=0;nextmode=S(g(0x20)+1);put(m,p+0x20,U(nextmode))
                    if nextmode==3:
                        put(m,p+0x10,IMAGE);m[p+0x40]=8;m[p+0x45]=255
                        put(m,p+0x3C,128,2);put(m,p+0x3E,16,2);put(m,p+0x26,0,2);put(m,p+0x18,0)
                        return m
                m[p+0x45]=opacity&255;return m
            alpha(9);return m
    put(m,p+0x30,sub(y(),bits(float(ticks*3))))
    if floating(y())<=140.:
        cursor=H(cursor+256);put(m,p+0x26,cursor&65535,2)
        if cursor>=m[p+0x41]<<8:put(m,p+0x26,0,2)
        put(m,p+0x30,sub(bits(200.),sub(bits(140.),y())))
    alpha(8);return m

class Oracle(FactoryOracle):
    def __init__(self,words,c,initial=None):
        super().__init__(words,fixture(c)if initial is None else initial,c,entry=ENTRY,s={},arguments=(c.address,U(c.seed+0x23456700),U(c.seed*17+0x89000000),U(c.seed*31+0xAB000000)),connected={})
        self.before=self.r[:];self.before_f=self.f[:]
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==7:
            self.f[w>>6&31]=self.f[w>>11&31]^0x80000000;return
        return super().execute(w)
    def record_call(self,t):raise AssertionError(('Leaf unexpectedly calls',hex(t)))
    def hook(self,t):raise AssertionError(('Leaf unexpectedly calls opaque helper',hex(t)))

def compare(words,c,initial=None):
    initial=fixture(c)if initial is None else initial;want=reference(initial,c);m=Oracle(words,c,initial);m.run()
    assert wire(m.memory,c)==wire(want,c),(c,[(i,a,b)for i,(a,b)in enumerate(zip(wire(m.memory,c),wire(want,c)))if a!=b][:12])
    assert not m.calls and m.r[4]==c.address
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:]
    assert all(m.memory[a]==v for a,v in initial.items()if not c.address<=a<c.address+0xF0),(c,'outside record changed')
    return m

def cases():
    rows=[]
    def add(**kw):
        n=len(rows);rows.append(Case(seed=n,phase=8 if n&1 else 0,**kw))
    for mode,ticks,opacity in itertools.product((1,2,3),(0,1,2,3,7),range(256)):
        add(mode=mode,ticks=ticks,opacity=opacity,y=bits(170.))
    for cursor,limit,ticks in itertools.product((-32768,-1,0,0x7E00,0x7F00,0x7FFF),range(256),(-1,0,1,3)):
        add(cursor=cursor,limit=limit,ticks=ticks,y=bits(140.+ticks*3))
    for mode,target,ticks,offset in itertools.product((0,1,2),(-1000,0,139,140,169,170,171,1000),(-16,-1,0,1,2,3,7),(-.25,0.,.25)):
        add(mode=mode,target=target,ticks=ticks,y=bits(float(target)+offset),cursor=-256,gate=-256)
    state=0xD00D1234
    for i in range(512):
        state=U(state*1664525+1013904223);cursor=H(state)
        add(mode=(0,1,2,3,0x7FFFFFFF,-1)[i%6],gate=cursor+(i&1),cursor=cursor,target=(state%2001)-1000,y=bits(((state>>8)%40001-20000)/8.),ticks=(-4096,-16,-1,0,1,2,3,7,4096)[i%9],limit=state&255,opacity=state>>16&255)
    for target,mode,ticks,y in itertools.product((0,170),(-2147483648,-1,0,1,2,3,2147483647),(-65536,0,65536),(-0.,0.,139.99998474121094,140.,140.00001525878906,169.99998474121094,170.,170.00001525878906,200.)):
        add(target=target,mode=mode,ticks=ticks,y=bits(y),opacity=255)
    return rows

def static_reachable(words):
    code=dict(zip(range(ENTRY,ENTRY+4*len(words),4),words));seen=set();pending=[ENTRY]
    while pending:
        pc=pending.pop()
        if pc in seen:continue
        assert pc in code,hex(pc);seen.add(pc);w=code[pc];op=w>>26;rs=w>>21&31;rt=w>>16&31
        if op==0 and w&63==8:seen.add(pc+4);continue
        branch=op in(1,4,5,6,7,20,21,22,23)or(op==17 and rs==8)
        if op==2 or branch:
            seen.add(pc+4);target=(((pc+4)&0xF0000000)|((w&0x3FFFFFF)<<2))if op==2 else pc+4+4*(((w&65535)^32768)-32768)
            pending.append(target)
            unconditional=op==2 or op==4 and rs==rt or op==1 and rs==0 and rt==1
            if not unconditional:pending.append(pc+8)
        else:pending.append(pc+4)
    return seen

def main():
    dest=O/'model-v17.json';assert not dest.exists()
    probe=Oracle((0x46000087,),Case());probe.f[0]=bits(1.);probe.execute(0x46000087);assert probe.f[2]==bits(-1.)
    probe.f[0]=0x80000000;probe.execute(0x46000087);assert probe.f[2]==0
    truth=struct.unpack('>152I',(O/'original-target.bin').read_bytes());raw=bound_blob(*payload(O/'candidate-v35-owner.o',FN),SYMBOLS);assert len(raw)==152
    visited=set();rows=cases()
    for j,c in enumerate(rows):
        for label,words in(('original',truth),('raw',raw)):
            m=compare(words,c)
            if label=='original':visited.update(m.visits)
        if j%2000==0:print('MENU_CASES',j,flush=True)
    reachable=static_reachable(truth);assert visited==reachable,('Uncovered reachable retail indices',sorted((p-ENTRY)//4 for p in reachable-visited))
    row=dict(passed=True,cases=len(rows),runs=2*len(rows),wire_bytes=276,all256_opacity_and_frame_limit_bytes=True,signed_frame_cursor_wrap_boundaries=True,mode_wrap_boundaries=True,strict_float32_order_and_signed_truncation=True,three_signed_tick_product_representable_domain=True,finite_signed_word_convertible_float_domain=True,all_record_bytes_canaries_ticks_stack_and_saved_ABI_equal=True,original_instructions_visited=len(visited),statically_reachable_instructions=len(reachable),unreachable_duplicate_subtraction_indices=[i for i in range(152)if ENTRY+4*i not in reachable],opaque_helpers=0,raw_words=152,raw_frame=0,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
