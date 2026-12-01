"""Actual dispatcher, distance, geometry, RNG, factory and copy instructions.

Only the four trigonometric entrypoints remain explicit bounded providers.
Dead child-frame return-link spills differ for the raw stream; every public
byte, request/payload observation and complete guarded state must agree.
"""
from dataclasses import replace
import itertools,json,math,struct
from tools.experiments import game_radial_oscillation_emitter_15159c08_compile as r
from tools.experiments import game_radial_oscillation_emitter_15159c08_packet as target_packet
from tools.tests import game_radial_oscillation_emitter_15159c08_guest as g
from tools.tests.test_game_random_selector_outputs_match import SEEDS,next_seed
CALLER=0x15149264;CAMERA=0x15144B34;TABLE=0x8008A4E8;ACTORS=0x800DBFF0;CAM_BASE=0x90000
WRAPPER=0x15130374;CORE=0x15130280;ALLOC=0x15167A68;SEED=0x800885B0;SCALE=0x8009F740
MCOS=0x150AD780;MSIN=0x150AD78C
def helpers():
    result={}
    for fn,va,n in(('func_151454BC',g.GATE,35),('func_15144B34',CAMERA,13),('func_150A8050',g.MATRIX,84),('func_150A7960',g.POINT,40),('func_150ADA20',g.RNG,18),('func_150ADA68',g.RF,25),('func_151303BC',g.FACTORY,12),('func_15130374',WRAPPER,18),('func_15130280',CORE,61),('memcpy',g.COPY,11)):
        blob=(r.O/('original-'+fn+'.bin')).read_bytes();assert len(blob)==4*n;result.update(zip(range(va,va+4*n,4),struct.unpack('>'+str(n)+'I',blob)))
    return result
class Connected(g.Oracle):
    def __init__(self,words,m,c,code,entry=g.ENTRY):
        self.ni=self.nf=self.allocs=0;self.packets=[];self.payloads=[];self.copies=[]
        g.FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=code,arguments=(g.STATE,))
        self.before_r=self.r[:];self.before_f=self.f[:]
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==7:self.f[w>>6&31]=self.f[w>>11&31]^0x80000000
        else:super().execute(w)
    def record_call(self,t):
        if t in(MSIN,MCOS):self.calls.append((t,(self.f[12],)));return
        if t in(g.ENTRY,CAMERA,WRAPPER,CORE,ALLOC):
            count={g.ENTRY:1,CAMERA:1,WRAPPER:5,CORE:6,ALLOC:6}[t];self.calls.append((t,tuple(v&0xFFFFFFFF for v in self.arguments(count))));return
        if t==g.COPY:
            a=tuple(v&0xFFFFFFFF for v in self.arguments(3));self.calls.append((t,a));self.copies.append(a)
            if a[2]==36:self.payloads.append(g.data(self.memory,a[1],36))
            else:assert a[2]==112
            return
        super().record_call(t)
        if t==g.FACTORY:self.allocs+=1
    def hook(self,t):
        a=self.calls[-1][1]
        if t in(MSIN,MCOS):
            # The handwritten trig leaves preserve every argument home. The
            # rotation kernel retains its matrix pointer in its outgoing +8.
            value=g.bits((math.sin if t==MSIN else math.cos)(g.floating(a[0])))
            for reg in(1,8,9):self.r[reg]=0xA5000000+reg
            for reg in(0,10,12,16,18):self.f[reg]=0xA5000000+reg
            self.f[0]=value;return
        if t in(g.SIN,g.COS,MSIN,MCOS):
            value=g.bits((math.sin if t in(g.SIN,MSIN)else math.cos)(g.floating(a[0])))
            floating=True
        else:
            assert t==ALLOC and a==(0x47,0,204,1,255,1),(hex(t),a)
            value=0 if self.case.failures>>(self.allocs-1)&1 else g.OUTPUT+(self.allocs-1)*256;floating=False
        for i in range(4):self.put(self.r[29]+i*4,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011
        if floating:self.f[0]=value
        else:self.r[2]=value
def run(c,images,caller=False):
    initial=g.fixture(c);home=g.STACK+c.phase;view=c.seed&255
    g.put(initial,SEED,c.seed,8);g.put(initial,SCALE,g.bits(1./65535.));g.put(initial,0x8009F6C0,0x3C8EFA35)
    g.put(initial,ACTORS,CAM_BASE)
    camera=CAM_BASE+view*0x9A0+0x2F8
    for i,v in enumerate((0. if c.gate else 10000.,0.,0.)):g.put(initial,camera+4*i,g.bits(v))
    if caller:
        initial[g.STATE+0xD]=0;initial[g.STATE+0x10]=255;initial[g.STATE+0x11]=25;g.put(initial,g.STATE+0xE,10,2)
        g.put(initial,TABLE+25*4,g.ENTRY)
    states=[];visited=set()
    for label,words in images:
        code=helpers()
        entry=g.ENTRY
        if caller:
            code.update(zip(range(g.ENTRY,g.ENTRY+4*len(words),4),words));words=struct.unpack('>45I',(r.O/'original-func_15149264.bin').read_bytes());entry=CALLER
        m=Connected(words,initial,c,code,entry).run();states.append(m);visited|=m.visits&set(code)
        assert all(m.r[i]==m.before_r[i]for i in(*range(16,24),30))and m.f[20:]==m.before_f[20:]and m.r[29]==home
        start=next(i for i,(t,a)in enumerate(m.calls)if t==g.GATE);assert m.calls[start][1]==(view,g.bits(3000.),g.STATE+0x28)
        if not c.gate:assert not m.allocs and not m.packets and not m.payloads
        expected=c.seed
        for _ in range((1+14*m.allocs)if c.gate else 0):expected=next_seed(expected)
        assert g.get(m.memory,SEED,8)==expected
        assert len([a for t,a in m.calls if t==g.RNG])==5*m.allocs
        assert len([a for t,a in m.calls if t==g.RF])==((1+9*m.allocs)if c.gate else 0)
        assert [a[2]for a in m.copies]==[n for i in range(m.allocs)if not c.failures>>i&1 for n in(112,36)]
    common=lambda m:(g.public(m.memory),m.r,m.f,m.hi,m.lo,m.calls,m.packets,m.payloads)
    assert all(common(m)==common(states[0])for m in states[1:]),c
    assert states[0].memory==states[2].memory==states[3].memory
    return len(visited),sum(a!=b for a,b in zip(sorted(states[0].memory.items()),sorted(states[1].memory.items())))
def main():
    target_packet.prepare()
    images=[('original',g.truth()),('raw',g.load()),('generic',g.load('selected-generic')),('generated',g.load('selected-generated'))]
    executions=0;caller_executions=0;max_visited=0;private=0
    for seed,gate,failures,phase in itertools.product(SEEDS,(0,1),(0,0xFF),(0,8)):
        c=g.Case(accumulator=2.5,seed=seed,gate=gate,failures=failures,phase=phase)
        for caller in(False,True):
            visited,different=run(c,images,caller);max_visited=max(max_visited,visited);private+=different
            if caller:caller_executions+=4
            else:executions+=4
    q=dict(original_helper_executions=executions,original_dispatcher_and_helper_executions=caller_executions,
        connected_helper_words=len(helpers()),largest_single_run_helper_coverage=max_visited,
        original_distance_camera_geometry_RNG_factory_copy=True,only_four_trig_entrypoints_bounded=True,
        original_dispatcher_words=45,registered_table='D_8008A4E8[25]',mixed_raw_dead_private_bytes_observed=private,
        all_public_state_and_requests_payloads_and_saved_registers_equal=True,guarded_complete_guest_memory_equal=True,
        source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-connected-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
